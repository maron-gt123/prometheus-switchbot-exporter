# Prometheus SwitchBot Exporter

SwitchBot Open API v1.1 を利用して、SwitchBot デバイスの情報を取得し、Prometheus 形式のメトリクスとして公開する Exporter 集合リポジトリです。

温湿度・電力などのデバイス情報を Prometheus で収集し、Grafana で可視化することを目的としています。

## Overview

本プロジェクトでは、SwitchBot の各種デバイスに対応する Prometheus Exporter と関連ツールを個別に開発・管理します。

### Features

- SwitchBot Open API v1.1 に対応
- Python による Exporter 実装
- Python / PowerShell によるデバイス情報取得ツール
- 複数デバイスの監視に対応
- YAML (`config.yml`) による設定管理
- SwitchBot API から取得したデバイス情報を利用
- Prometheus 形式でメトリクスを公開
- Docker Image によるコンテナ化
- Kubernetes へのデプロイに対応
- Kustomize による Kubernetes マニフェスト管理
- Prometheus Operator / ServiceMonitor に対応
- Exporter ごとに独立した管理・拡張が可能

## Repository Structure

```text
prometheus-switchbot-exporter/
│
├── .github/
│   └── workflows/
│       ├── docker-thermometer.yml
│       └── docker-smart-plug.yml
│
├── device_discovery/
│   ├── Python/
│   │   ├── config/
│   │   │   └── config.yml
│   │   └── list_devices.py
│   │
│   ├── powershell/
│   │   ├── config/
│   │   │   └── config.yml
│   │   └── list_devices.ps1
│   │
│   ├── README_JP.md
│   └── README.md
│
├── exporters/
│   ├── thermometer/
│   │   ├── config/
│   │   │   └── config.yml
│   │   ├── src/
│   │   │   └── sw-thermometer-exporter.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   │
│   └── smart-plug/
│       ├── config/
│       │   └── config.yml
│       ├── src/
│       │   └── sw-smart-plug-exporter.py
│       ├── Dockerfile
│       └── requirements.txt
│
├── k8s_manifests/
│   ├── thermometer/
│   │   ├── kustomization.yaml
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   └── servicemonitor.yaml
│   │
│   └── smart-plug/
│       ├── kustomization.yaml
│       ├── deployment.yaml
│       ├── service.yaml
│       └── servicemonitor.yaml
│
├── README_JP.md
└── README.md
```

### Directory Description

| Directory | Description |
|---|---|
| `.github/workflows/` | GitHub Actions による Docker Image のビルド・公開 |
| `device_discovery/Python/` | Python によるデバイス情報取得ツール |
| `device_discovery/powershell/` | PowerShell によるデバイス情報取得ツール |
| `exporters/thermometer/` | 温湿度計 Exporter |
| `exporters/smart-plug/` | Smart Plug Exporter |
| `k8s_manifests/thermometer/` | Thermometer Exporter の Kubernetes マニフェスト |
| `k8s_manifests/smart-plug/` | Smart Plug Exporter の Kubernetes マニフェスト |

各 Exporter は独立した構成とし、それぞれ個別の Docker Image としてビルド・デプロイできるようにします。

## Requirements

### Device Discovery

- SwitchBot アカウント
- SwitchBot Open API v1.1 の Token / Secret
- Python 3.10+（Python 版を利用する場合）
- Windows PowerShell 5.1 または PowerShell 7（PowerShell 版を利用する場合）

### Exporters

- Python 3.10+
- SwitchBot アカウント
- SwitchBot Open API v1.1 の Token / Secret

### Monitoring

- Prometheus
- Grafana（メトリクス可視化）

Docker および Kubernetes はデプロイ環境に応じて使用します。

## SwitchBot API Configuration

SwitchBot Open API v1.1 を利用します。

API の利用には SwitchBot アプリから取得した Token と Secret が必要です。

公式ドキュメント：

https://github.com/OpenWonderLabs/SwitchBotAPI

### Authentication

Exporter および Device Discovery は Token / Secret を使用して API 認証を行います。

認証情報および監視対象デバイスは `config.yml` で管理します。

認証情報を含む設定ファイルは Git リポジトリにコミットしないでください。

## Device Discovery

`device_discovery/` は SwitchBot アカウントに登録されているデバイス情報を取得するためのツールです。

Python と PowerShell の2種類を用意しています。

### Features

- SwitchBot Open API v1.1 に対応
- 登録済みデバイスの一覧取得
- デバイス名の取得
- デバイス ID の取得
- デバイス種別の取得
- Exporter の設定に必要なデバイス情報の確認

### Retrieved Information

| Item | Description |
|---|---|
| `deviceName` | デバイス名 |
| `deviceId` | デバイス ID |
| `deviceType` | デバイス種別 |

### Python

実行ファイル：

`device_discovery/Python/list_devices.py`

設定ファイル：

`device_discovery/Python/config/config.yml`

実行例：

```bash
cd device_discovery/Python

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python list_devices.py
```

※ Windows では仮想環境の有効化方法を環境に合わせて変更してください。

### PowerShell

実行ファイル：

`device_discovery/powershell/list_devices.ps1`

設定ファイル：

`device_discovery/powershell/config/config.yml`

PowerShell 5.1 / PowerShell 7 で実行できます。

```powershell
cd device_discovery/powershell

.\list_devices.ps1
```

外部 PowerShell モジュールへの依存はありません。

取得したデバイス ID を各 Exporter の設定ファイルに登録することで、監視対象を指定できます。

## Exporters

本プロジェクトでは、デバイスの種類に応じて Exporter を分離しています。

### Thermometer Exporter

SwitchBot 温湿度計などの対応デバイスから情報を取得し、Prometheus 形式で公開します。

#### Features

- 複数デバイスの監視
- 温度情報の取得
- 湿度情報の取得
- バッテリー残量の取得
- デバイス単位でのメトリクス管理
- SwitchBot API の認証処理

デバイス名には SwitchBot API から取得した `deviceName` を使用します。

#### Configuration

設定ファイル：

`exporters/thermometer/config/config.yml`

API Token / Secret と監視対象デバイス ID を設定します。

#### Metrics

| Metric | Description | Type |
|---|---|---|
| `switchbot_temperature_celsius` | 温度（℃） | Gauge |
| `switchbot_humidity_percent` | 湿度（%） | Gauge |
| `switchbot_battery_percent` | バッテリー残量（%） | Gauge |
| `switchbot_device_up` | デバイス取得状態 | Gauge |
| `switchbot_last_scrape_timestamp_seconds` | 最終取得時刻 | Gauge |

各メトリクスにはデバイスを識別するラベルが付与されます。

#### Endpoint

| Item | Value |
|---|---|
| Port | `9105` |
| Metrics Path | `/metrics` |

メトリクス取得例：

```bash
curl -s http://localhost:9105/metrics
```

### Smart Plug Exporter

SwitchBot Smart Plug などの電力計測に対応したデバイスから情報を取得し、Prometheus 形式で公開する Exporter です。

#### Features

- 複数デバイスの監視
- 電圧情報の取得
- 電流情報の取得
- 消費電力情報の取得
- 当日電力量情報の取得
- デバイス情報の取得
- デバイス単位でのメトリクス管理
- SwitchBot API の認証処理
- YAML (`config.yml`) による設定管理

デバイス名には SwitchBot API から取得した `deviceName` を使用します。

#### Configuration

設定ファイル：

`exporters/smart-plug/config/config.yml`

API Token / Secret と監視対象デバイス ID を設定します。

#### Endpoint

| Item | Value |
|---|---|
| Port | `9106` |
| Metrics Path | `/metrics` |

メトリクス取得例：

```bash
curl -s http://localhost:9106/metrics
```

## Docker

各 Exporter は独立した Docker Image としてビルド・デプロイする構成を採用します。

コンテナイメージには認証情報を含めず、外部から設定ファイルをマウントして使用します。

### Image Build

#### Thermometer Exporter

```bash
docker build -t switchbot-thermometer:latest \
  exporters/thermometer/
```

#### Smart Plug Exporter

```bash
docker build -t switchbot-smart-plug:latest \
  exporters/smart-plug/
```

### Configuration

設定ファイルは読み取り専用でマウントすることを推奨します。

#### Thermometer Exporter

```bash
docker run -d \
  --name switchbot-thermometer \
  -p 9105:9105 \
  -v ./config.yml:/app/config/config.yml:ro \
  switchbot-thermometer:latest
```

#### Smart Plug Exporter

```bash
docker run -d \
  --name switchbot-smart-plug \
  -p 9106:9106 \
  -v ./config.yml:/app/config/config.yml:ro \
  switchbot-smart-plug:latest
```

※ マウント先は各 Dockerfile の実装に合わせて調整してください。

### Container Security

コンテナは可能な限り最小権限で実行します。

Smart Plug Exporter では以下の設定を採用しています。

- Python slim ベースイメージ
- 非 root ユーザーによる実行（UID 10001）
- 設定ファイルの外部マウント
- 不要な権限の付与を避けた構成

## GitHub Actions

各 Exporter の Docker Image は GitHub Actions でビルドします。

### Workflows

| Workflow | Description |
|---|---|
| `docker-thermometer.yml` | Thermometer Exporter の Docker Image ビルド・公開 |
| `docker-smart-plug.yml` | Smart Plug Exporter の Docker Image ビルド・公開 |

### Build Triggers

- `main` ブランチへの Push
- `main` ブランチを対象とした Pull Request
- 対象 Exporter のソースコード・Dockerfile・依存ライブラリ・Workflow の変更

### Image Publishing

GitHub Actions を利用して Docker Image をビルドし、Docker Hub へ公開します。

Pull Request ではビルド検証を実施し、`main` ブランチへの Push では Docker Image を公開します。

Smart Plug Exporter の公開先：

`marongt123/prometheus-switchbot-smart-plug`

公開タグ：

- `latest`
- `sha-<commit SHA>`

## Kubernetes

Kubernetes へのデプロイに対応します。

各 Exporter のマニフェストは `k8s_manifests/` 以下で管理します。

Kustomize を利用し、Exporter ごとにマニフェストを管理します。

### Manifest Structure

| File | Description |
|---|---|
| `kustomization.yaml` | Kustomize 設定 |
| `deployment.yaml` | Exporter Deployment |
| `service.yaml` | ClusterIP Service |
| `servicemonitor.yaml` | Prometheus Operator 用 ServiceMonitor |

### Deployment

Exporter ごとに Deployment と Service を作成し、独立して管理します。

設定ファイルには Kubernetes Secret を利用し、コンテナ内の `/app/config/config.yml` にマウントする構成を採用します。

### Prometheus Integration

Prometheus Operator を利用する環境では、ServiceMonitor を使用してメトリクスを収集できます。

ServiceMonitor の例：

```yaml
apiVersion: monitoring.coreos.com/v1
kind: ServiceMonitor
metadata:
  name: switchbot-thermometer
  labels:
    release: prometheus
spec:
  namespaceSelector:
    matchNames:
      - monitoring
  selector:
    matchLabels:
      app.kubernetes.io/name: switchbot-thermometer
  endpoints:
    - port: metrics
      path: /metrics
      interval: 60s
```

※ `release` ラベルは Prometheus Operator 側の ServiceMonitor セレクターに合わせて設定してください。

### Deploy

各 Exporter のマニフェストディレクトリで Kustomize を実行します。

#### Thermometer Exporter

```bash
kubectl apply -k k8s_manifests/thermometer/
```

#### Smart Plug Exporter

```bash
kubectl apply -k k8s_manifests/smart-plug/
```

※ 事前に必要な Kubernetes Secret を作成してください。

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

### Smart Plug Exporter

```bash
cd exporters/smart-plug

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python src/sw-smart-plug-exporter.py
```

### Check Metrics

#### Thermometer

```bash
curl -s http://localhost:9105/metrics
```

#### Smart Plug

```bash
curl -s http://localhost:9106/metrics
```

## Prometheus Configuration

Prometheus の `scrape_configs` に Exporter を登録します。

```yaml
scrape_configs:
  - job_name: 'switchbot-thermometer'
    scrape_interval: 60s
    static_configs:
      - targets:
          - 'switchbot-thermometer:9105'

  - job_name: 'switchbot-smart-plug'
    scrape_interval: 60s
    static_configs:
      - targets:
          - 'switchbot-smart-plug:9106'
```

Prometheus Operator を利用する場合は ServiceMonitor による収集も可能です。

## License

License information will be added.
