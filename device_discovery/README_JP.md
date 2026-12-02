## Device Discovery

SwitchBot Open API v1.1 を利用して、SwitchBot アカウントに登録されているデバイス情報を取得・表示するツールです。

本リポジトリでは、利用環境や用途に応じて Python 版と PowerShell 版の2種類を用意しています。

### Python版

既存の Exporter 環境と連携して利用する場合はこちらを使用してください。

**ファイル**
- `device_discovery/list_devices.py`

**特徴**
- Exporter と同じ Python 環境を利用
- Exporter の認証処理（`SwitchBotClient`）を再利用
- Exporter と共通の `config/config.yml` を使用
- 追加の Token / Secret 設定は不要
- Python および Exporter の依存ライブラリが必要

**実行方法**

リポジトリのルートディレクトリから実行します。

```bash
python device_discovery/list_devices.py
```

### PowerShell版

Exporter の実行環境を用意せず、Windows 上でデバイス一覧を確認したい場合はこちらを使用してください。

**ファイル**
- `device_discovery/list_devices.ps1`

**特徴**
- Windows PowerShell 5.1 / PowerShell 7 に対応
- Python や外部モジュールは不要
- PowerShell 標準機能を使用して SwitchBot API と直接通信
- 専用の `config/config.json` から Token / Secret を読み込み
- Exporter のインストールや実行環境に依存しない

**設定ファイル**

スクリプトと同じディレクトリに `config` ディレクトリを作成し、その中に `config.json` を配置してください。

```text
device_discovery/
├── config/
│   └── config.json
└── list_devices.ps1
```

`config.json` の設定例：

```json
{
    "switchbot": {
        "token": "YOUR_SWITCHBOT_TOKEN",
        "secret": "YOUR_SWITCHBOT_SECRET"
    }
}
```

**実行方法**

リポジトリのルートディレクトリから実行します。

```powershell
.\device_discovery\list_devices.ps1
```

### Python版とPowerShell版の使い分け

| 比較項目 | Python版 | PowerShell版 |
|---|---|---|
| 主な用途 | Exporter 環境での利用 | Windows 単体での利用 |
| 実行環境 | Python | PowerShell |
| 外部依存 | Python / requests / Exporter のコード | なし |
| 認証処理 | Exporter の処理を再利用 | スクリプト内で実装 |
| 設定ファイル | Exporter 共通の `config/config.yml` | 専用の `config/config.json` |
| Exporter との連携 | あり | なし |

**どちらを使用すればよいか**

- **Python版：** Exporter の実行環境がすでにある場合
- **PowerShell版：** Windows 端末から手軽にデバイス一覧を確認したい場合

どちらのバージョンも SwitchBot API から基本的に同じデバイス情報を取得します。利用環境や用途に合わせて選択してください。

### Security

PowerShell 版では、SwitchBot の Token / Secret を `config/config.json` に平文で保存します。

認証情報を安全に取り扱うため、以下の点に注意してください。

- `config.json` を Git リポジトリにコミットしないでください。
- 設定ファイルへのアクセス権限を適切に制限してください。
- 認証情報を含むファイルを第三者と共有しないでください。