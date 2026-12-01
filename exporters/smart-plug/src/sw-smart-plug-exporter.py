
#!/usr/bin/env python3

# ============================================================
# SwitchBot Smart Plug Exporter
#
# SwitchBot API v1.1からスマートプラグの電力情報を取得し、
# Prometheus形式のメトリクスとして公開する。
#
# 対象:
#   SwitchBot Plug Mini (JP)
#
# 公開エンドポイント:
#   http://<IPアドレス>:9106/metrics
#
# 設定ファイル:
#   config/config.yml
# ============================================================

# ------------------------------------------------------------
# 標準ライブラリ
# ------------------------------------------------------------

import base64
import hashlib
import hmac
import logging
import os
import time
import uuid

# ------------------------------------------------------------
# 外部ライブラリ
# ------------------------------------------------------------

import requests
import yaml

from prometheus_client import Gauge, Info, start_http_server

# ============================================================
# SwitchBot API設定
# ============================================================

API_BASE_URL = "https://api.switch-bot.com/v1.1"

# ============================================================
# Prometheus メトリクス定義
# ============================================================

# 電圧（V）
VOLTAGE = Gauge(
    "switchbot_plug_voltage_volts",
    "SwitchBot Smart Plug voltage in volts",
    ["device", "device_id"]
)

# 消費電力（W）
POWER = Gauge(
    "switchbot_plug_power_watts",
    "SwitchBot Smart Plug power consumption in watts",
    ["device", "device_id"]
)

# 1日の使用時間（分）
ELECTRICITY_OF_DAY = Gauge(
    "switchbot_plug_electricity_of_day_minutes",
    "SwitchBot Smart Plug daily usage duration in minutes",
    ["device", "device_id"]
)

# 電流（A）
CURRENT = Gauge(
    "switchbot_plug_current_amperes",
    "SwitchBot Smart Plug electric current in amperes",
    ["device", "device_id"]
)

# ファームウェア情報
DEVICE_INFO = Info(
    "switchbot_plug",
    "SwitchBot Smart Plug device information",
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
# 設定ファイル読み込み
# ============================================================

def load_config():

    config_path = os.getenv(
        "CONFIG_FILE",
        "config/config.yml"
    )

    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


# ============================================================
# ログ設定
# ============================================================

def setup_logging(level):

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s"
    )


# ============================================================
# SwitchBot APIクライアント
# ============================================================

class SwitchBotClient:

    def __init__(self, token, secret):

        self.token = token
        self.secret = secret
        self.session = requests.Session()

    # --------------------------------------------------------
    # API認証ヘッダー生成
    # --------------------------------------------------------

    def create_headers(self):

        timestamp = str(int(time.time() * 1000))
        nonce = str(uuid.uuid4())

        message = f"{self.token}{timestamp}{nonce}"

        signature = hmac.new(
            self.secret.encode("utf-8"),
            message.encode("utf-8"),
            hashlib.sha256
        ).digest()

        sign = base64.b64encode(signature).decode("utf-8")

        return {
            "Authorization": self.token,
            "sign": sign,
            "t": timestamp,
            "nonce": nonce,
            "Content-Type": "application/json"
        }

    # --------------------------------------------------------
    # デバイス状態取得
    # --------------------------------------------------------

    def get_device_status(self, device_id):

        url = f"{API_BASE_URL}/devices/{device_id}/status"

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

        return result["body"]

    # --------------------------------------------------------
    # デバイス一覧取得
    # --------------------------------------------------------

    def get_device_list(self):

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

        return result.get("body", {}).get("deviceList", [])


# ============================================================
# Prometheus Exporter本体
# ============================================================

class SwitchBotExporter:

    def __init__(self, config):

        # SwitchBot API設定
        switchbot = config["switchbot"]

        self.client = SwitchBotClient(
            switchbot["token"],
            switchbot["secret"]
        )

        # 監視対象デバイス一覧
        self.devices = switchbot["devices"]

        # APIからデバイス名を取得
        device_list = self.client.get_device_list()

        self.device_names = {
            device["deviceId"]: device["deviceName"]
            for device in device_list
        }

        # Exporter設定
        exporter = config["exporter"]

        self.host = exporter.get("host", "0.0.0.0")
        self.port = exporter.get("port", 9106)

        self.polling_interval = exporter.get(
            "polling_interval", 60
        )

        self.logger = logging.getLogger("switchbot-plug-exporter")

    # --------------------------------------------------------
    # 個別デバイスのデータ取得
    # --------------------------------------------------------

    def collect_device(self, device):

        device_id = device["id"]

        device_name = self.device_names.get(
            device_id,
            device_id
        )

        labels = {
            "device": device_name,
            "device_id": device_id
        }

        try:

            # SwitchBot APIから状態取得
            status = self.client.get_device_status(device_id)

            # 必須データ確認
            required_fields = [
                "voltage",
                "weight",
                "electricityOfDay",
                "electricCurrent",
                "version"
            ]

            for field in required_fields:
                if status.get(field) is None:
                    raise ValueError(
                        f"Missing required field: {field}"
                    )

            # ------------------------------------------------
            # APIデータ変換
            # ------------------------------------------------

            voltage = float(status["voltage"])
            power = float(status["weight"])

            electricity_of_day = float(
                status["electricityOfDay"]
            )

            # 提示された既存コードの変換を継承
            current = float(
            status["electricCurrent"]
            ) / 1000

            version = str(status["version"])

            # ------------------------------------------------
            # Prometheusメトリクス更新
            # ------------------------------------------------

            VOLTAGE.labels(**labels).set(voltage)

            POWER.labels(**labels).set(power)

            ELECTRICITY_OF_DAY.labels(**labels).set(
                electricity_of_day
            )

            CURRENT.labels(**labels).set(current)

            DEVICE_INFO.labels(**labels).info({
                "version": version
            })

            # データ取得成功
            DEVICE_UP.labels(**labels).set(1)

            # 最終取得成功時刻
            LAST_SCRAPE.labels(**labels).set(time.time())

            # ------------------------------------------------
            # ログ出力
            # ------------------------------------------------

            self.logger.info(
                "[%s] Voltage: %.2f V, "
                "Power: %.2f W, "
                "Current: %.2f A, "
                "Usage: %.0f min, "
                "Version: %s",
                device_name,
                voltage,
                power,
                current,
                electricity_of_day,
                version
            )

        except Exception as error:

            # API取得失敗
            DEVICE_UP.labels(**labels).set(0)

            self.logger.error(
                "[%s] Failed to collect data: %s",
                device_name,
                error
            )

    # --------------------------------------------------------
    # 全デバイスのデータ取得
    # --------------------------------------------------------

    def collect_all(self):

        for device in self.devices:
            self.collect_device(device)

    # --------------------------------------------------------
    # Exporter起動・定期実行
    # --------------------------------------------------------

    def run(self):

        self.logger.info(
            "Starting SwitchBot Smart Plug Exporter"
        )

        self.logger.info(
            "Exporter listening on %s:%s",
            self.host,
            self.port
        )

        # Prometheus HTTPサーバー起動
        start_http_server(
            self.port,
            addr=self.host
        )

        self.logger.info(
            "Polling interval: %s seconds",
            self.polling_interval
        )

        while True:

            start = time.monotonic()

            # 全デバイス取得
            self.collect_all()

            elapsed = time.monotonic() - start

            sleep_time = max(
                0,
                self.polling_interval - elapsed
            )

            time.sleep(sleep_time)


# ============================================================
# メイン処理
# ============================================================

def main():

    config = load_config()

    setup_logging(
        config.get("logging", {}).get("level", "INFO")
    )

    exporter = SwitchBotExporter(config)

    exporter.run()


# ============================================================
# エントリーポイント
# ============================================================

if __name__ == "__main__":
    main()
