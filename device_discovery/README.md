## Device Discovery

A tool for retrieving and displaying information about devices registered to your SwitchBot account using SwitchBot Open API v1.1.

This repository provides two versions, Python and PowerShell, to accommodate different environments and use cases.

### Python Version

Use this version when working with an existing Exporter environment.

**File**
- `device_discovery/list_devices.py`

**Features**
- Uses the same Python environment as the Exporter
- Reuses the Exporter's authentication implementation (`SwitchBotClient`)
- Uses the same `config/config.yml` as the Exporter
- No additional Token / Secret configuration is required
- Requires Python and the Exporter's dependencies

**Execution**

Run the script from the repository root directory.

```bash
python device_discovery/list_devices.py
```

### PowerShell Version

Use this version when you want to check your device list on Windows without setting up the Exporter environment.

**File**
- `device_discovery/list_devices.ps1`

**Features**
- Supports Windows PowerShell 5.1 and PowerShell 7
- Does not require Python or external modules
- Communicates directly with the SwitchBot API using built-in PowerShell functionality
- Loads the Token / Secret from a dedicated `config/config.json` file
- Does not depend on the Exporter's installation or runtime environment

**Configuration File**

Create a `config` directory alongside the script and place `config.json` inside it.

```text
device_discovery/
├── config/
│   └── config.json
└── list_devices.ps1
```

Example `config.json`:

```json
{
    "switchbot": {
        "token": "YOUR_SWITCHBOT_TOKEN",
        "secret": "YOUR_SWITCHBOT_SECRET"
    }
}
```

**Execution**

Run the script from the repository root directory.

```powershell
.\device_discovery\list_devices.ps1
```

### Choosing Between Python and PowerShell

| Comparison | Python Version | PowerShell Version |
|---|---|---|
| Primary use case | Use within the Exporter environment | Standalone use on Windows |
| Runtime | Python | PowerShell |
| External dependencies | Python / `requests` / Exporter code | None |
| Authentication | Reuses the Exporter's implementation | Implemented within the script |
| Configuration file | Shared Exporter `config/config.yml` | Dedicated `config/config.json` |
| Integration with Exporter | Yes | No |

**Which Version Should I Use?**

- **Python Version:** Use this if the Exporter environment is already available.
- **PowerShell Version:** Use this if you want to easily retrieve your device list from a Windows machine.

Both versions retrieve essentially the same device information from the SwitchBot API. Choose the version that best fits your environment and requirements.

### Security

The PowerShell version stores the SwitchBot Token / Secret in plain text in `config/config.json`.

Please take the following precautions when handling authentication credentials:

- Do not commit `config.json` to your Git repository.
- Restrict access permissions to the configuration file.
- Do not share files containing authentication credentials with unauthorized users.