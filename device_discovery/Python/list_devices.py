#!/usr/bin/env python3

# ============================================================
# SwitchBot Device List
#
# SwitchBot Open API v1.1から登録済みデバイスを取得し、
# デバイス名・デバイスID・デバイス種別を一覧表示する。
#
# 設定ファイルはExporterと共通のconfig/config.ymlを使用。
# ============================================================

import sys
import requests

# 同じsrcディレクトリにあるExporterの認証処理と
# 設定ファイル読み込み処理を再利用する
from exporter import SwitchBotClient, load_config


# SwitchBot API v1.1
API_URL = "https://api.switch-bot.com/v1.1/devices"


def get_devices(client):
    """
    SwitchBot APIからデバイス一覧を取得する。

    deviceList:
        SwitchBot物理デバイス

    infraredRemoteList:
        赤外線リモコンデバイス
    """

    response = client.session.get(
        API_URL,
        headers=client.create_headers(),
        timeout=15
    )

    # HTTPエラー確認（401など）
    response.raise_for_status()

    result = response.json()

    # SwitchBot APIの応答コード確認
    if result.get("statusCode") != 100:
        raise RuntimeError(
            f"SwitchBot API error: {result.get('message')}"
        )

    body = result.get("body", {})

    return (
        body.get("deviceList", []),
        body.get("infraredRemoteList", [])
    )


def print_device_list(title, devices, device_type_key):
    """
    デバイス一覧を表示する。

    title:
        一覧のタイトル

    devices:
        デバイス情報のリスト

    device_type_key:
        デバイス種別のキー名
    """

    print()
    print("=" * 90)
    print(title)
    print("=" * 90)

    if not devices:
        print("登録デバイスなし")
        return

    print(
        f"{'No.':<5}"
        f"{'Device Name':<30}"
        f"{'Device ID':<25}"
        f"{'Device Type':<20}"
        f"{'Cloud Service'}"
    )

    print("-" * 90)

    for index, device in enumerate(devices, start=1):

        name = device.get("deviceName", "Unknown")
        device_id = device.get("deviceId", "Unknown")
        device_type = device.get(device_type_key, "Unknown")

        # 赤外線リモコンにはCloud Service項目がない
        cloud_service = device.get("enableCloudService", "N/A")

        print(
            f"{index:<5}"
            f"{name:<30}"
            f"{device_id:<25}"
            f"{device_type:<20}"
            f"{cloud_service}"
        )


def main():

    try:
        # 既存のconfig/config.ymlを読み込む
        config = load_config()

        # Exporterと同じToken / Secretを使用
        switchbot = config["switchbot"]

        client = SwitchBotClient(
            switchbot["token"],
            switchbot["secret"]
        )

        print("SwitchBot Device List")
        print("Connecting to SwitchBot API...")

        # デバイス一覧を取得
        device_list, infrared_list = get_devices(client)

        # 物理デバイス一覧
        print_device_list(
            "Physical Devices",
            device_list,
            "deviceType"
        )

        # 赤外線リモコン一覧
        print_device_list(
            "Infrared Remote Devices",
            infrared_list,
            "remoteType"
        )

        # 温湿度計候補を抽出
        meter_devices = [
            device for device in device_list
            if "meter" in device.get("deviceType", "").lower()
        ]

        print()
        print("=" * 90)
        print("Temperature / Humidity Meter Candidates")
        print("=" * 90)

        if meter_devices:
            for device in meter_devices:
                print(
                    f"Name : {device.get('deviceName')}\n"
                    f"ID   : {device.get('deviceId')}\n"
                    f"Type : {device.get('deviceType')}\n"
                )
        else:
            print("温湿度計候補が見つかりませんでした。")

        plug_devices = [
            device for device in device_list
            if "plug" in device.get("deviceType", "").lower()
        ]

        print()
        print("=" * 90)
        print("Plug Candidates")
        print("=" * 90)

        if plug_devices:
            for device in plug_devices:
                print(
                    f"Name : {device.get('deviceName')}\n"
                    f"ID   : {device.get('deviceId')}\n"
                    f"Type : {device.get('deviceType')}\n"
                )
        else:
            print("スマートプラグが見つかりませんでした。.")

        print("Device list retrieval completed.")

    except requests.exceptions.HTTPError as error:
        print(f"HTTP Error: {error}", file=sys.stderr)

        if error.response is not None and error.response.status_code == 401:
            print(
                "認証失敗: config/config.ymlのTokenとSecretを確認してください。",
                file=sys.stderr
            )

        sys.exit(1)

    except requests.exceptions.RequestException as error:
        print(f"Connection Error: {error}", file=sys.stderr)
        sys.exit(1)

    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()