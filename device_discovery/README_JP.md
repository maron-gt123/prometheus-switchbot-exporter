## Device Discovery

SwitchBot Open API v1.1を利用して、アカウントに登録されているデバイス情報を取得・表示できます。

本リポジトリでは、用途に応じてPython版とPowerShell版の2種類を用意しています。

### Python版

既存のExporter環境と連携して利用する場合はこちらを使用してください。

**ファイル**
- `device_discovery/list_devices.py`

**特徴**
- Exporterと同じPython環境を利用
- Exporterの認証処理（`SwitchBotClient`）を再利用
- Exporterと共通の `config/config.yml` を使用
- 追加のToken / Secret設定は不要
- PythonおよびExporterの依存環境が必要

**実行方法**

```bash
python device_discovery/list_devices.py
```

### PowerShell版

Exporterの実行環境を用意せず、Windows上でデバイス一覧を確認したい場合はこちらを使用してください。

**ファイル**
- `device_discovery/list_devices.ps1`

**特徴**
- Windows PowerShell 5.1 / PowerShell 7に対応
- Pythonや外部モジュールは不要
- PowerShell標準機能でSwitchBot APIと直接通信
- 専用の `config/config.json` からToken / Secretを読み込む
- Exporterのインストールや実行環境に依存しない

**設定ファイル**

スクリプトと同じディレクトリに `config` ディレクトリを作成し、`config.json` を配置してください。

```json
{
    "switchbot": {
        "token": "YOUR_SWITCHBOT_TOKEN",
        "secret": "YOUR_SWITCHBOT_SECRET"
    }
}
```

**実行方法**

```powershell
.\device_discovery\list_devices.ps1
```

### Python版とPowerShell版の使い分け

| 比較項目 | Python版 | PowerShell版 |
|---|---|---|
| 主な用途 | Exporter環境での利用 | Windows単体での利用 |
| 実行環境 | Python | PowerShell |
| 外部依存 | Python / requests / Exporterのコード | なし |
| 認証処理 | Exporterの処理を再利用 | スクリプト内で実装 |
| 設定ファイル | `config/config.yml` | `config/config.json` |
| Exporterとの連携 | あり | なし |

**どちらを使用すればよいか**

- Exporterの環境がすでにある場合：Python版
- Windows端末から手軽にデバイス一覧を確認したい場合：PowerShell版

両方ともSwitchBot APIから取得する情報は基本的に同じです。用途に合わせて選択してください。

### Security

PowerShell版の `config/config.json` にはSwitchBotのToken / Secretが平文で保存されます。

認証情報の取り扱いには十分注意してください。