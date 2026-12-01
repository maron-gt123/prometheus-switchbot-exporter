
# ============================================================
# SwitchBot Device Discovery
#
# SwitchBot Open API v1.1
# 登録済みデバイス一覧を取得・表示する
#
# Requirements:
#   Windows PowerShell 5.1 / PowerShell 7
#   外部モジュール不要
#
# Configuration:
#   config/config.json からToken / Secretを読み込む
# ============================================================

$ErrorActionPreference = "Stop"

$ApiUrl = "https://api.switch-bot.com/v1.1/devices"

# ------------------------------------------------------------
# HMAC-SHA256 Signature
# ------------------------------------------------------------

function New-SwitchBotSignature {
    param(
        [string]$Token,
        [string]$Secret,
        [string]$Timestamp,
        [string]$Nonce
    )

    $Message = $Token + $Timestamp + $Nonce

    $SecretBytes = [System.Text.Encoding]::UTF8.GetBytes($Secret)
    $MessageBytes = [System.Text.Encoding]::UTF8.GetBytes($Message)

    $HMAC = [System.Security.Cryptography.HMACSHA256]::new(
        $SecretBytes
    )

    try {
        $Hash = $HMAC.ComputeHash($MessageBytes)

        return [Convert]::ToBase64String($Hash)
    }
    finally {
        $HMAC.Dispose()

        [Array]::Clear($SecretBytes, 0, $SecretBytes.Length)
        [Array]::Clear($MessageBytes, 0, $MessageBytes.Length)
    }
}

# ------------------------------------------------------------
# SwitchBot API Authentication Headers
# ------------------------------------------------------------

function New-SwitchBotHeaders {
    param(
        [string]$Token,
        [string]$Secret
    )

    $Timestamp = [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds().ToString()
    $Nonce = [Guid]::NewGuid().ToString()

    $Sign = New-SwitchBotSignature `
        -Token $Token `
        -Secret $Secret `
        -Timestamp $Timestamp `
        -Nonce $Nonce

    return @{
        "Authorization" = $Token
        "sign"           = $Sign
        "t"              = $Timestamp
        "nonce"           = $Nonce
        "Content-Type"   = "application/json"
    }
}

# ------------------------------------------------------------
# Get Device List
# ------------------------------------------------------------

function Get-SwitchBotDevices {
    param(
        [string]$Token,
        [string]$Secret
    )

    $Headers = New-SwitchBotHeaders `
        -Token $Token `
        -Secret $Secret

    $Response = Invoke-RestMethod `
        -Uri $ApiUrl `
        -Method GET `
        -Headers $Headers `
        -TimeoutSec 15 `
        -ErrorAction Stop

    if ($Response.statusCode -ne 100) {
        throw "SwitchBot API Error: $($Response.message)"
    }

    return $Response.body
}

# ------------------------------------------------------------
# Display Device List
# ------------------------------------------------------------

function Show-DeviceList {
    param(
        [string]$Title,
        [array]$Devices,
        [string]$DeviceTypeKey
    )

    Write-Host ""
    Write-Host ("=" * 100) -ForegroundColor Cyan
    Write-Host $Title -ForegroundColor Cyan
    Write-Host ("=" * 100) -ForegroundColor Cyan

    if ($Devices.Count -eq 0) {
        Write-Host "No registered devices." -ForegroundColor Yellow
        return
    }

    $Table = @(
        for ($i = 0; $i -lt $Devices.Count; $i++) {
            $Device = $Devices[$i]

            $CloudService = "N/A"

            if ($null -ne $Device.enableCloudService) {
                $CloudService = $Device.enableCloudService
            }

            [PSCustomObject]@{
                No            = $i + 1
                DeviceName    = $Device.deviceName
                DeviceID      = $Device.deviceId
                DeviceType    = $Device.$DeviceTypeKey
                CloudService  = $CloudService
            }
        }
    )

    $Table | Format-Table -AutoSize | Out-Host
}

# ============================================================
# Main
# ============================================================

$Token = $null
$Secret = $null

try {

    Write-Host ""
    Write-Host "============================================" -ForegroundColor Cyan
    Write-Host "       SwitchBot Device Discovery" -ForegroundColor Cyan
    Write-Host "============================================" -ForegroundColor Cyan

    # ------------------------------------------------------------
    # Load Configuration
    # ------------------------------------------------------------

    $ConfigPath = Join-Path $PSScriptRoot "config/config.json"

    if (-not (Test-Path $ConfigPath)) {
        throw "config/config.json not found. Please create it from config/config.example.json."
    }

    try {
        $Config = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 |
            ConvertFrom-Json -ErrorAction Stop
    }
    catch {
        throw "Failed to load config/config.json: $($_.Exception.Message)"
    }

    $Token = $Config.switchbot.token
    $Secret = $Config.switchbot.secret

    if ([string]::IsNullOrWhiteSpace($Token) -or
        [string]::IsNullOrWhiteSpace($Secret)) {
        throw "Token or Secret is missing in config/config.json."
    }

    # --------------------------------------------------------
    # API Request
    # --------------------------------------------------------

    Write-Host ""
    Write-Host "Connecting to SwitchBot API..." -ForegroundColor Yellow

    $Devices = Get-SwitchBotDevices `
        -Token $Token `
        -Secret $Secret

    $DeviceList = @($Devices.deviceList)
    $InfraredList = @($Devices.infraredRemoteList)

    Write-Host "Device list retrieved successfully." -ForegroundColor Green

    # --------------------------------------------------------
    # Physical Devices
    # --------------------------------------------------------

    Show-DeviceList `
        -Title "Physical Devices" `
        -Devices $DeviceList `
        -DeviceTypeKey "deviceType"

    # --------------------------------------------------------
    # Infrared Remote Devices
    # --------------------------------------------------------

    Show-DeviceList `
        -Title "Infrared Remote Devices" `
        -Devices $InfraredList `
        -DeviceTypeKey "remoteType"

    # --------------------------------------------------------
    # Temperature / Humidity Meter Candidates
    # --------------------------------------------------------

    $MeterDevices = @(
        $DeviceList | Where-Object {
            $_.deviceType -match "meter"
        }
    )

    Write-Host ""
    Write-Host ("=" * 100) -ForegroundColor Cyan
    Write-Host "Temperature / Humidity Meter Candidates" -ForegroundColor Cyan
    Write-Host ("=" * 100) -ForegroundColor Cyan

    if ($MeterDevices.Count -gt 0) {

        $MeterTable = @(
            foreach ($Device in $MeterDevices) {
                [PSCustomObject]@{
                    DeviceName = $Device.deviceName
                    DeviceID   = $Device.deviceId
                    DeviceType = $Device.deviceType
                }
            }
        )

        $MeterTable | Format-Table -AutoSize | Out-Host

    }
    else {
        Write-Host "No temperature/humidity meter candidates found." -ForegroundColor Yellow
    }

    # --------------------------------------------------------
    # Plug Candidates
    # --------------------------------------------------------

    $PlugDevices = @(
        $DeviceList | Where-Object {
            $_.deviceType -match "plug"
        }
    )

    Write-Host ""
    Write-Host ("=" * 100) -ForegroundColor Cyan
    Write-Host "Plug Candidates" -ForegroundColor Cyan
    Write-Host ("=" * 100) -ForegroundColor Cyan

    if ($PlugDevices.Count -gt 0) {

        $PlugTable = @(
            foreach ($Device in $PlugDevices) {
                [PSCustomObject]@{
                    DeviceName = $Device.deviceName
                    DeviceID   = $Device.deviceId
                    DeviceType = $Device.deviceType
                }
            }
        )

        $PlugTable | Format-Table -AutoSize | Out-Host

    }
    else {
        Write-Host "No plug candidates found." -ForegroundColor Yellow
    }

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    Write-Host ""
    Write-Host ("=" * 100) -ForegroundColor Green
    Write-Host "Device list retrieval completed." -ForegroundColor Green
    Write-Host "Physical Devices       : $($DeviceList.Count)"
    Write-Host "Infrared Remote Devices: $($InfraredList.Count)"
    Write-Host "Meter Candidates       : $($MeterDevices.Count)"
    Write-Host "Plug Candidates        : $($PlugDevices.Count)"
    Write-Host ("=" * 100) -ForegroundColor Green

}
catch {

    Write-Host ""
    Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red

    if ($_.Exception.Response) {
        try {
            $StatusCode = [int]$_.Exception.Response.StatusCode

            Write-Host "HTTP Status: $StatusCode" -ForegroundColor Red

            if ($StatusCode -eq 401) {
                Write-Host "Authentication failed: Check Token / Secret." -ForegroundColor Red
            }
        }
        catch {}
    }

    Write-Host "Device list retrieval failed." -ForegroundColor Red
}
finally {

    # --------------------------------------------------------
    # Cleanup
    # --------------------------------------------------------

    $Token = $null
    $Secret = $null
    $Config = $null

    Write-Host ""
}
