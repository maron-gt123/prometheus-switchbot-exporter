# ============================================================
# SwitchBot Thermometer Exporter
#
# Retrieves thermometer and hygrometer data from the SwitchBot API
# and exposes it as Prometheus metrics.
#
# Exposed endpoint:
#   http://<IP_ADDRESS>:9105/metrics
#
# Configuration file:
#   config/config.yml
# ============================================================


# ------------------------------------------------------------
# Standard library
# ------------------------------------------------------------

import base64
import hashlib
import hmac
import logging
import os
import threading
import time
import uuid


# ------------------------------------------------------------
# External libraries
# ------------------------------------------------------------

import requests
import yaml

from prometheus_client import Gauge, start_http_server
# Gauge:
#   Class used to register numeric metrics with Prometheus
#
# start_http_server:
#   Starts the HTTP server accessed by Prometheus


# ============================================================
# SwitchBot API configuration
# ============================================================

# Base URL for the SwitchBot Open API v1.1
API_BASE_URL = "https://api.switch-bot.com/v1.1"


# ============================================================
# Prometheus metric definitions
# ============================================================
#
# Gauge:
#   A metric type for values that can increase or decrease,
#   such as temperature, humidity, and battery level.
#
# Labels:
#   device    : Device name returned by the SwitchBot API
#   device_id : SwitchBot device ID
#
# Multiple devices can be managed by the same exporter.
# ============================================================


# 温度（摂氏）
TEMPERATURE = Gauge(
    "switchbot_temperature_celsius",
    "SwitchBot device temperature in Celsius",
    ["device", "device_id"]
)

# 湿度（%）
HUMIDITY = Gauge(
    "switchbot_humidity_percent",
    "SwitchBot device humidity percentage",
    ["device", "device_id"]
)

# バッテリー残量（%）
BATTERY = Gauge(
    "switchbot_battery_percent",
    "SwitchBot device battery level",
    ["device", "device_id"]
)

# デバイスのデータ取得状態
# 1 = API取得成功
# 0 = API取得失敗
DEVICE_UP = Gauge(
    "switchbot_device_up",
    "SwitchBot device API availability (1=success, 0=failure)",
    ["device", "device_id"]
)

# 最終取得成功時刻（UNIXタイムスタンプ）
LAST_SCRAPE = Gauge(
    "switchbot_last_scrape_timestamp_seconds",
    "Timestamp of last successful device collection",
    ["device", "device_id"]
)


# ============================================================
# Loads the configuration file
# ============================================================

def load_config():

    # 環境変数CONFIG_FILEが設定されていればそのパスを使用。
    # 未設定の場合はconfig/config.ymlを使用する。
    config_path = os.getenv(
        "CONFIG_FILE",
        "config/config.yml"
    )

    # YAMLファイルを読み込んでPythonの辞書形式に変換する
    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


# ============================================================
# Logging configuration
# ============================================================

def setup_logging(level):

    # ログレベルと出力フォーマットを設定する。
    #
    # DEBUG    : 詳細なデバッグ情報
    # INFO     : 通常の動作情報
    # WARNING  : 警告
    # ERROR    : エラー
    # CRITICAL : 致命的なエラー

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s"
    )


# ============================================================
# SwitchBot API client
# ============================================================
#
# Handles API authentication and HTTP communication.
#
# The SwitchBot Open API v1.1 requires
# HMAC-SHA256 authentication using a Token and Secret.
# ============================================================

class SwitchBotClient:

    def __init__(self, token, secret):

        # config.ymlから取得した認証情報を保持する
        self.token = token
        self.secret = secret

        # HTTPセッションを作成する
        # 複数回のAPIアクセスで接続を再利用する
        self.session = requests.Session()

    # --------------------------------------------------------
    # Generate API authentication headers
    # --------------------------------------------------------

    def create_headers(self):

        # 現在時刻をミリ秒単位で取得
        timestamp = str(int(time.time() * 1000))

        # リクエストごとに一意のNonceを生成
        nonce = str(uuid.uuid4())

        # 署名生成用メッセージ
        # Token + Timestamp + Nonce の順番で結合する
        message = f"{self.token}{timestamp}{nonce}"

        # Secretを鍵としてHMAC-SHA256署名を生成
        signature = hmac.new(
            self.secret.encode("utf-8"),
            message.encode("utf-8"),
            hashlib.sha256
        ).digest()

        # 生成した署名をBase64形式に変換
        sign = base64.b64encode(signature).decode("utf-8")

        # SwitchBot APIに渡す認証ヘッダー
        return {
            "Authorization": self.token,
            "sign": sign,
            "t": timestamp,
            "nonce": nonce,
            "Content-Type": "application/json"
        }

    # --------------------------------------------------------
    # Retrieve device status
    # --------------------------------------------------------

    def get_device_status(self, device_id):

        # 指定したデバイスIDの状態取得API
        url = f"{API_BASE_URL}/devices/{device_id}/status"

        # GETリクエストを送信
        response = self.session.get(
            url,
            headers=self.create_headers(),
            timeout=15
        )

        # HTTPエラー確認
        response.raise_for_status()

        # JSONレスポンスをPython辞書に変換
        result = response.json()

        # SwitchBot APIの正常応答コードは100
        if result.get("statusCode") != 100:
            raise RuntimeError(
                f"SwitchBot API error: {result.get('message')}"
            )

        # デバイスの状態情報を返す
        return result["body"]

    def get_device_list(self):

        # SwitchBot APIから登録済みデバイス一覧を取得
        url = f"{API_BASE_URL}/devices"

        response = self.session.get(
            url,
            headers=self.create_headers(),
            timeout=15
        )

        response.raise_for_status()

        result = response.json()

        if result.get("statusCode") != 100:
            raise RuntimeError(
                f"SwitchBot API error: {result.get('message')}"
            )

        # 物理デバイス一覧を返す
        return result.get("body", {}).get("deviceList", [])

# ============================================================
# Prometheus exporter implementation
# ============================================================
#
# Manages multiple SwitchBot devices
# and periodically collects data for Prometheus.
# ============================================================

class SwitchBotExporter:

    def __init__(self, config):

        # SwitchBot関連の設定を取得
        switchbot = config["switchbot"]

        # APIクライアントを初期化
        self.client = SwitchBotClient(
            switchbot["token"],
            switchbot["secret"]
        )

        # 監視対象デバイス一覧を取得
        self.devices = switchbot["devices"]
        # SwitchBot APIからデバイス一覧を取得
        device_list = self.client.get_device_list()
        # Device IDをキー、Device Nameを値とする辞書を作成
        self.device_names = {
            device["deviceId"]: device["deviceName"]
            for device in device_list
        }

        # Exporter関連の設定を取得
        exporter = config["exporter"]

        # HTTPサーバーの待ち受けアドレス
        self.host = exporter.get("host", "0.0.0.0")

        # HTTPサーバーのポート番号
        self.port = exporter.get("port", 9105)

        # データ取得間隔（秒）
        self.polling_interval = exporter.get(
            "polling_interval", 60
        )

        # ロガーを取得
        self.logger = logging.getLogger("switchbot-exporter")

    # --------------------------------------------------------
    # Collect data from an individual device
    # --------------------------------------------------------

    def collect_device(self, device):

        # config.ymlからDevice IDを取得
        device_id = device["id"]

        # SwitchBot APIから取得したDevice Nameを使用
        # 一覧に存在しない場合はDevice IDを使用
        device_name = self.device_names.get(
            device_id,
            device_id
        )
        # Prometheusメトリクスに設定するラベル
        # デバイスごとに異なる時系列として管理される
        labels = {
            "device": device_name,
            "device_id": device_id
        }

        try:

            # SwitchBot APIからデバイスの状態を取得
            status = self.client.get_device_status(device_id)

            # 温度と湿度が取得できているか確認
            if "temperature" not in status or "humidity" not in status:
                raise ValueError(
                    "Temperature or humidity data is missing"
                )

            # --------------------------------------------
            # Prometheusメトリクス更新
            # --------------------------------------------

            # 温度を登録
            TEMPERATURE.labels(**labels).set(
                float(status["temperature"])
            )

            # 湿度を登録
            HUMIDITY.labels(**labels).set(
                float(status["humidity"])
            )

            # バッテリー情報が存在する場合のみ登録
            if status.get("battery") is not None:
                BATTERY.labels(**labels).set(
                    float(status["battery"])
                )

            # データ取得成功
            DEVICE_UP.labels(**labels).set(1)

            # 最終取得成功時刻を更新
            LAST_SCRAPE.labels(**labels).set(time.time())

            # 取得した情報をINFOログに出力
            self.logger.info(
                "[%s] Temperature: %s°C, Humidity: %s%%, Battery: %s%%",
                device_name,
                status["temperature"],
                status["humidity"],
                status.get("battery", "N/A")
            )

        except Exception as error:

            # API取得に失敗した場合は状態を0にする
            DEVICE_UP.labels(**labels).set(0)

            # エラー内容をログに出力
            self.logger.error(
                "[%s] Failed to collect data: %s",
                device_name,
                error
            )

    # --------------------------------------------------------
    # Collect data from all devices
    # --------------------------------------------------------

    def collect_all(self):

        # config.ymlに登録されている全デバイスを順番に処理
        for device in self.devices:
            self.collect_device(device)

    # --------------------------------------------------------
    # Start the exporter and run periodic collection
    # --------------------------------------------------------

    def run(self):

        # 起動ログ
        self.logger.info("Starting SwitchBot Exporter")

        # 待ち受けアドレスとポート番号をログ出力
        self.logger.info(
            "Exporter listening on %s:%s",
            self.host,
            self.port
        )

        # Prometheus向けHTTPサーバーを起動
        #
        # /metrics にアクセスすると
        # Prometheus形式のメトリクスが返される
        start_http_server(
            self.port,
            addr=self.host
        )

        # データ取得間隔をログ出力
        self.logger.info(
            "Polling interval: %s seconds",
            self.polling_interval
        )

        # 無限ループで定期的にデータを取得
        while True:

            # 取得処理開始時刻を記録
            start_time = time.monotonic()

            # 全デバイスのデータ取得
            self.collect_all()

            # データ取得にかかった時間を計算
            elapsed = time.monotonic() - start_time

            # 指定した取得間隔になるよう待機時間を計算
            #
            # 例:
            # polling_interval = 60秒
            # 取得処理に5秒かかった場合
            # sleep_time = 55秒
            #
            # 取得処理に60秒以上かかった場合は待機しない
            sleep_time = max(
                0,
                self.polling_interval - elapsed
            )

            # 次回取得まで待機
            time.sleep(sleep_time)


# ============================================================
# Main function
# ============================================================

def main():

    # 設定ファイル読み込み
    config = load_config()

    # config.ymlのlogging.levelを使用してログ設定
    # 未設定の場合はINFO
    setup_logging(
        config.get("logging", {}).get("level", "INFO")
    )

    # Exporterインスタンスを生成
    exporter = SwitchBotExporter(config)

    # Exporter起動
    exporter.run()


# ============================================================
# Python program entry point
# ============================================================
#
# Runs main() only when this file is executed directly.
# Does not run main() when this file is imported by another Python module.

if __name__ == "__main__":
    main()
