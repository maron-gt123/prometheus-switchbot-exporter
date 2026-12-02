# Prometheus SwitchBot Exporter

A collection of Prometheus exporters that retrieve device information from SwitchBot devices using the SwitchBot Open API v1.1 and expose it in Prometheus format.

This project aims to collect device metrics, such as temperature, humidity, and power consumption, with Prometheus and visualize them using Grafana.

## Overview

This project develops and manages individual Prometheus exporters and related tools for various SwitchBot devices.

### Features

- Supports SwitchBot Open API v1.1
- Exporters implemented in Python
- Device discovery tools implemented in Python and PowerShell
- Supports monitoring multiple devices
- YAML-based configuration using `config.yml`
- Uses device information retrieved from the SwitchBot API
- Exposes metrics in Prometheus format
- Containerized deployment using Docker images
- Supports Kubernetes deployment
- Manages Kubernetes manifests with Kustomize
- Supports Prometheus Operator and ServiceMonitor
- Each exporter can be managed and extended independently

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
| `.github/workflows/` | Builds and publishes Docker images using GitHub Actions |
| `device_discovery/Python/` | Device discovery tool implemented in Python |
| `device_discovery/powershell/` | Device discovery tool implemented in PowerShell |
| `exporters/thermometer/` | Thermometer exporter |
| `exporters/smart-plug/` | Smart Plug exporter |
| `k8s_manifests/thermometer/` | Kubernetes manifests for the Thermometer exporter |
| `k8s_manifests/smart-plug/` | Kubernetes manifests for the Smart Plug exporter |

Each exporter has an independent configuration and can be built and deployed as a separate Docker image.

## Requirements

### Device Discovery

- SwitchBot account
- SwitchBot Open API v1.1 Token and Secret
- Python 3.10+ (for the Python version)
- Windows PowerShell 5.1 or PowerShell 7 (for the PowerShell version)

### Exporters

- Python 3.10+
- SwitchBot account
- SwitchBot Open API v1.1 Token and Secret

### Monitoring

- Prometheus
- Grafana (for metric visualization)

Docker and Kubernetes can be used depending on the deployment environment.

## SwitchBot API Configuration

This project uses SwitchBot Open API v1.1.

An API Token and Secret obtained from the SwitchBot app are required to access the API.

Official documentation:

https://github.com/OpenWonderLabs/SwitchBotAPI

### Authentication

Exporters and Device Discovery tools use the Token and Secret for API authentication.

Authentication credentials and target device IDs are managed through `config.yml`.

**Do not commit configuration files containing authentication credentials to your Git repository.**

## Device Discovery

The `device_discovery/` directory contains tools for retrieving information about devices registered to your SwitchBot account.

Two implementations are provided: Python and PowerShell.

### Features

- Supports SwitchBot Open API v1.1
- Retrieves a list of registered devices
- Retrieves device names
- Retrieves device IDs
- Retrieves device types
- Helps identify device information required for exporter configuration

### Retrieved Information

| Item | Description |
|---|---|
| `deviceName` | Device name |
| `deviceId` | Device ID |
| `deviceType` | Device type |

### Python

Script:

`device_discovery/Python/list_devices.py`

Configuration file:

`device_discovery/Python/config/config.yml`

Example:

```bash
cd device_discovery/Python

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

python list_devices.py
```

On Windows, adjust the virtual environment activation command according to your environment.

### PowerShell

Script:

`device_discovery/powershell/list_devices.ps1`

Configuration file:

`device_discovery/powershell/config/config.yml`

Compatible with PowerShell 5.1 and PowerShell 7.

```powershell
cd device_discovery/powershell

.\list_devices.ps1
```

No external PowerShell modules are required.

The retrieved device IDs can be added to each exporter's configuration file to specify which devices to monitor.

## Exporters

This project provides separate exporters for different types of SwitchBot devices.

### Thermometer Exporter

The Thermometer exporter retrieves information from supported SwitchBot thermometers and exposes it in Prometheus format.

#### Features

- Supports monitoring multiple devices
- Retrieves temperature readings
- Retrieves humidity readings
- Retrieves battery levels
- Provides device-level metrics
- Handles SwitchBot API authentication

Device names are obtained from the `deviceName` field returned by the SwitchBot API.

#### Configuration

Configuration file:

`exporters/thermometer/config/config.yml`

Configure the API Token, Secret, and target device IDs.

#### Metrics

| Metric | Description | Type |
|---|---|---|
| `switchbot_temperature_celsius` | Temperature (°C) | Gauge |
| `switchbot_humidity_percent` | Humidity (%) | Gauge |
| `switchbot_battery_percent` | Battery level (%) | Gauge |
| `switchbot_device_up` | Device availability status | Gauge |
| `switchbot_last_scrape_timestamp_seconds` | Timestamp of the last data retrieval | Gauge |

Each metric includes labels for identifying the corresponding device.

#### Endpoint

| Item | Value |
|---|---|
| Port | `9105` |
| Metrics Path | `/metrics` |

Example:

```bash
curl -s http://localhost:9105/metrics
```

### Smart Plug Exporter

The Smart Plug exporter retrieves information from SwitchBot Smart Plug devices and other supported devices with power monitoring capabilities, then exposes the data in Prometheus format.

#### Features

- Supports monitoring multiple devices
- Retrieves voltage readings
- Retrieves current readings
- Retrieves power consumption
- Retrieves daily electricity consumption
- Retrieves device information
- Provides device-level metrics
- Handles SwitchBot API authentication
- YAML-based configuration using `config.yml`

Device names are obtained from the `deviceName` field returned by the SwitchBot API.

#### Configuration

Configuration file:

`exporters/smart-plug/config/config.yml`

Configure the API Token, Secret, and target device IDs.

#### Endpoint

| Item | Value |
|---|---|
| Port | `9106` |
| Metrics Path | `/metrics` |

Example:

```bash
curl -s http://localhost:9106/metrics
```

## Docker

Each exporter is built and deployed as an independent Docker image.

Authentication credentials are not included in the container images. Configuration files are mounted externally at runtime.

### Building Images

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

It is recommended to mount configuration files as read-only.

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

**Note:** Adjust the mount destination to match the implementation in each Dockerfile.

### Container Security

Containers should run with the minimum privileges necessary.

The Smart Plug exporter adopts the following security measures:

- Python slim base image
- Runs as a non-root user (UID 10001)
- External configuration file mounting
- Avoids granting unnecessary privileges

## GitHub Actions

Docker images for each exporter are built using GitHub Actions.

### Workflows

| Workflow | Description |
|---|---|
| `docker-thermometer.yml` | Builds and publishes the Thermometer exporter Docker image |
| `docker-smart-plug.yml` | Builds and publishes the Smart Plug exporter Docker image |

### Build Triggers

- Pushes to the `main` branch
- Pull requests targeting the `main` branch
- Changes to the relevant exporter's source code, Dockerfile, dependencies, or workflow

### Image Publishing

GitHub Actions builds Docker images and publishes them to Docker Hub.

Pull requests trigger build validation only. Docker images are published when changes are pushed to the `main` branch.

Smart Plug exporter image:

`marongt123/prometheus-switchbot-smart-plug`

Published tags:

- `latest`
- `sha-<commit SHA>`

## Kubernetes

This project supports deployment to Kubernetes.

Kubernetes manifests are maintained under the `k8s_manifests/` directory.

Kustomize is used to manage the manifests for each exporter independently.

### Manifest Structure

| File | Description |
|---|---|
| `kustomization.yaml` | Kustomize configuration |
| `deployment.yaml` | Exporter Deployment |
| `service.yaml` | ClusterIP Service |
| `servicemonitor.yaml` | ServiceMonitor for Prometheus Operator |

### Deployment

A separate Deployment and Service are created for each exporter, allowing them to be managed independently.

Kubernetes Secrets are used to store configuration files. The configuration is mounted inside the container at:

`/app/config/config.yml`

### Prometheus Integration

When using Prometheus Operator, ServiceMonitor resources can be used to collect exporter metrics.

Example ServiceMonitor:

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

**Note:** Configure the `release` label to match the ServiceMonitor selector configured in Prometheus Operator.

### Deployment

Apply the manifests using Kustomize.

#### Thermometer Exporter

```bash
kubectl apply -k k8s_manifests/thermometer/
```

#### Smart Plug Exporter

```bash
kubectl apply -k k8s_manifests/smart-plug/
```

**Note:** Create the required Kubernetes Secrets before deployment.

## Development

Install the required dependencies and run each exporter from its respective directory.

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

Add the exporters to Prometheus `scrape_configs`.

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

When using Prometheus Operator, metrics can also be collected through ServiceMonitor resources.

## License

License information will be added.