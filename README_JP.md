# Prometheus SwitchBot Exporter

SwitchBot Open API v1.1 を利用して、SwitchBot デバイスの情報を取得し、Prometheus 形式のメトリクスとして公開する Exporter 集合リポジトリです。

温湿度・電力などのデバイス情報を Prometheus で収集し、Grafana で可視化することを目的としています。

## Overview

本プロジェクトでは、SwitchBot の各種デバイスに対応する Exporter を個別に開発・管理します。

- SwitchBot Open API v1.1 に対応
- Python による Exporter 実装
- 複数デバイスの監視に対応
- YAML (`config.yml`) による設定管理
- Prometheus 形式でメトリクスを公開
- Docker Image 化を前提とした構成
- Exporter ごとに独立した管理・拡張が可能


## Repository Structure

```text
prometheus-switchbot-exporter/
│
├── device_discovery/
│   ├── config/
│   │   └── config.yml
│   └── list_devices.py
│
├── exporters/
│   └── thermometer/
│       ├── config/
│       │   └── config.yml
│       ├── src/
│       │   └── sw-thermometer-exporter.py
│       └── requirements.txt
│
└── README.md
```

### Directory Description

| Directory | Description |
|---|---|
| `device_discovery/` | SwitchBot デバイス情報の取得 |
| `exporters/thermometer/` | 温湿度計 Exporter |
| `exporters/power/` | 電力系 Exporter（今後追加予定） |

各 Exporter は独立した構成とし、将来的には個別の Docker Image としてビルド・デプロイできるようにします。

## Requirements

- Python 3.10+
- SwitchBot アカウント
- SwitchBot Open API v1.1 の Token / Secret
- Prometheus

## SwitchBot API Configuration

SwitchBot Open API v1.1 を利用します。

API の利用には SwitchBot アプリから取得した Token と Secret が必要です。

公式ドキュメント：

https://github.com/OpenWonderLabs/SwitchBotAPI

## Device Discovery

`device_discovery/` は SwitchBot アカウントに登録されているデバイス情報を取得するためのツールです。

取得対象：

- デバイス名
- デバイス ID
- デバイス種別

実行することで、Exporter の設定に必要なデバイス ID を確認できます。

## Thermometer Exporter

SwitchBot 温湿度計などの対応デバイスから情報を取得し、Prometheus 形式で公開します。

### Features

- 複数デバイスの監視
- 温度情報の取得
- 湿度情報の取得
- バッテリー残量の取得
- デバイス単位でのメトリクス管理
- SwitchBot API の認証処理

デバイス名には SwitchBot API から取得した `deviceName` を使用します。

### Configuration

設定ファイル：

`exporters/thermometer/config/config.yml`

API Token / Secret と監視対象デバイス ID を設定します。

### Metrics

| Metric | Description | Type |
|---|---|---|
| `switchbot_temperature_celsius` | 温度（℃） | Gauge |
| `switchbot_humidity_percent` | 湿度（%） | Gauge |
| `switchbot_battery_percent` | バッテリー残量（%） | Gauge |
| `switchbot_device_up` | デバイス取得状態 | Gauge |
| `switchbot_last_scrape_timestamp_seconds` | 最終取得時刻 | Gauge |

各メトリクスにはデバイスを識別するラベルが付与されます。

### Endpoint

| Item | Value |
|---|---|
| Port | `9105` |
| Metrics Path | `/metrics` |

メトリクス取得例：

```bash
curl http://localhost:9105/metrics
```

## Development

各 Exporter のディレクトリ内で依存ライブラリをインストールして実行します。

### Thermometer Exporter

```bash
cd exporters/thermometer

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python src/sw-thermometer-exporter.py
```

### Check Metrics

```bash
curl -s http://localhost:9105/metrics
```

## Prometheus Configuration

Prometheus の `scrape_configs` に Exporter を登録します。

```yaml
scrape_configs:
  - job_name: 'switchbot-thermometer'
    scrape_interval: 60s
    static_configs:
      - targets:
          - 'switchbot-exporter:9105'
```

## License

License information will be added.