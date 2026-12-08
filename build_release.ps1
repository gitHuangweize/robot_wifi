#Requires -Version 5.1
<#
.SYNOPSIS
  打包 robot_wifi 单体 exe，并同步到 dist\release（exe + Tools + report）。

.USAGE
  .\build_release.ps1
  .\build_release.ps1 -NoStart
#>
param(
    [switch]$NoStart
)

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

Get-Process robot_wifi -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1

if (Test-Path build) { Remove-Item -Recurse -Force build }
Get-ChildItem -Filter *.spec | Remove-Item -Force

$pilExcludes = @(
    'PIL.AvifImagePlugin', 'PIL.BlpImagePlugin', 'PIL.BufrStubImagePlugin', 'PIL.DcxImagePlugin',
    'PIL.DdsImagePlugin', 'PIL.EpsImagePlugin', 'PIL.FitsImagePlugin', 'PIL.FliImagePlugin',
    'PIL.FpxImagePlugin', 'PIL.FtexImagePlugin', 'PIL.GbrImagePlugin', 'PIL.GifImagePlugin',
    'PIL.GribStubImagePlugin', 'PIL.Hdf5StubImagePlugin', 'PIL.IcnsImagePlugin', 'PIL.IcoImagePlugin',
    'PIL.ImImagePlugin', 'PIL.ImtImagePlugin', 'PIL.IptcImagePlugin', 'PIL.Jpeg2KImagePlugin',
    'PIL.McIdasImagePlugin', 'PIL.MicImagePlugin', 'PIL.MpegImagePlugin', 'PIL.MpoImagePlugin',
    'PIL.MspImagePlugin', 'PIL.PalmImagePlugin', 'PIL.PcdImagePlugin', 'PIL.PdfImagePlugin',
    'PIL.PixarImagePlugin', 'PIL.PsdImagePlugin', 'PIL.QoiImagePlugin', 'PIL.SgiImagePlugin',
    'PIL.SpiderImagePlugin', 'PIL.SunImagePlugin', 'PIL.TgaImagePlugin', 'PIL.TiffImagePlugin',
    'PIL.WebPImagePlugin', 'PIL.WmfImagePlugin', 'PIL.XVThumbImagePlugin', 'PIL.XbmImagePlugin',
    'PIL.XpmImagePlugin', 'PIL.ImageTk', 'PIL.ImageQt'
)
$extraExcludes = @(
    'pandas', 'socks', 'urllib3.contrib.socks', 'tkinter', 'IPython', 'pytest', 'scipy',
    'PyQt5', 'PySide2', 'PySide6', 'notebook', 'jupyter', 'sphinx', 'tornado', 'flask', 'django',
    'numpy.tests', 'matplotlib.tests', 'pandas.tests', 'tzdata', 'babel', 'pyarrow', 'numba'
)
$excludeArgs = @()
foreach ($m in ($extraExcludes + $pilExcludes)) {
    $excludeArgs += @('--exclude-module', $m)
}

$hidden = @(
    'myiperf', 'mythread', 'oper_excel', 'oper_reg', 'oper_wifi', 'remote_client', 'remote_server',
    'handy_func', 'oper_robot', 'oper_telnet', 'oper_ping', 'oper_charts', 'check_battery', 'wifi_xml',
    'skip_robot_util', 'text_file_util', 'wifi_rssi_util', 'tcp_client', 'tcp_ser', 'report_excel', 'wmi', 'pythoncom', 'win32com',
    'win32com.client', 'monitor', 'monitor.stage_runner', 'monitor.nic_sampler',
    'monitor.telnet_sampler', 'monitor.telnet_parse', 'monitor.plotter', 'monitor.plot_summary',
    'monitor.summary_builder', 'monitor.recorder', 'unittest'
)
$hiddenArgs = @()
foreach ($m in $hidden) {
    $hiddenArgs += @('--hidden-import', $m)
}

& .\.venv\Scripts\pyinstaller.exe `
    --noconfirm --clean --onefile --windowed `
    --name robot_wifi `
    --paths .\mylib `
    --paths .\tcp_remote `
    @excludeArgs @hiddenArgs `
    robot_wifi.py
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

$exe = Get-Item dist\robot_wifi.exe
Write-Output ("EXE={0} MB={1}" -f $exe.FullName, [math]::Round($exe.Length / 1MB, 1))

$release = 'dist\release'
New-Item -ItemType Directory -Force -Path $release | Out-Null
Copy-Item -Force dist\robot_wifi.exe "$release\robot_wifi.exe"
if (Test-Path "$release\Tools") { Remove-Item -Recurse -Force "$release\Tools" }
Copy-Item -Recurse Tools "$release\Tools"
if (Test-Path report) {
    New-Item -ItemType Directory -Force -Path "$release\report" | Out-Null
    foreach ($name in @('log', 'curves', 'report')) {
        $src = Join-Path report $name
        $dst = Join-Path "$release\report" $name
        if (Test-Path $src) {
            if (Test-Path $dst) { Remove-Item -Recurse -Force $dst }
            Copy-Item -Recurse $src $dst
        }
    }
}

Write-Output '--- release root ---'
Get-ChildItem $release | Select-Object Name, Mode, Length | Format-Table -AutoSize
Write-Output '--- release Tools ---'
Get-ChildItem "$release\Tools" | Select-Object Name, Length | Format-Table -AutoSize

if (-not $NoStart) {
    Start-Process "$release\robot_wifi.exe"
}
