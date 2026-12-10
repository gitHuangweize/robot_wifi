# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['robot_wifi.py'],
    pathex=['mylib', 'tcp_remote'],
    binaries=[],
    datas=[],
    hiddenimports=['myiperf', 'mythread', 'oper_excel', 'oper_reg', 'oper_wifi', 'remote_client', 'remote_server', 'handy_func', 'oper_robot', 'oper_telnet', 'oper_ping', 'oper_charts', 'check_battery', 'wifi_xml', 'skip_robot_util', 'text_file_util', 'wifi_rssi_util', 'iperf_direction_util', 'iperf_result_util', 'nic_name_util', 'nic_ip_util', 'app_version', '_build_version', 'tcp_client', 'tcp_ser', 'report_excel', 'wmi', 'pythoncom', 'win32com', 'win32com.client', 'monitor', 'monitor.stage_runner', 'monitor.nic_sampler', 'monitor.telnet_sampler', 'monitor.telnet_parse', 'monitor.plotter', 'monitor.plot_summary', 'monitor.summary_builder', 'monitor.recorder', 'monitor.link_rate', 'monitor.wlan_select', 'monitor.plot_stats', 'monitor.plot_events', 'unittest'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['pandas', 'socks', 'urllib3.contrib.socks', 'tkinter', 'IPython', 'pytest', 'scipy', 'PyQt5', 'PySide2', 'PySide6', 'notebook', 'jupyter', 'sphinx', 'tornado', 'flask', 'django', 'numpy.tests', 'matplotlib.tests', 'pandas.tests', 'tzdata', 'babel', 'pyarrow', 'numba', 'PIL.AvifImagePlugin', 'PIL.BlpImagePlugin', 'PIL.BufrStubImagePlugin', 'PIL.DcxImagePlugin', 'PIL.DdsImagePlugin', 'PIL.EpsImagePlugin', 'PIL.FitsImagePlugin', 'PIL.FliImagePlugin', 'PIL.FpxImagePlugin', 'PIL.FtexImagePlugin', 'PIL.GbrImagePlugin', 'PIL.GifImagePlugin', 'PIL.GribStubImagePlugin', 'PIL.Hdf5StubImagePlugin', 'PIL.IcnsImagePlugin', 'PIL.IcoImagePlugin', 'PIL.ImImagePlugin', 'PIL.ImtImagePlugin', 'PIL.IptcImagePlugin', 'PIL.Jpeg2KImagePlugin', 'PIL.McIdasImagePlugin', 'PIL.MicImagePlugin', 'PIL.MpegImagePlugin', 'PIL.MpoImagePlugin', 'PIL.MspImagePlugin', 'PIL.PalmImagePlugin', 'PIL.PcdImagePlugin', 'PIL.PdfImagePlugin', 'PIL.PixarImagePlugin', 'PIL.PsdImagePlugin', 'PIL.QoiImagePlugin', 'PIL.SgiImagePlugin', 'PIL.SpiderImagePlugin', 'PIL.SunImagePlugin', 'PIL.TgaImagePlugin', 'PIL.TiffImagePlugin', 'PIL.WebPImagePlugin', 'PIL.WmfImagePlugin', 'PIL.XVThumbImagePlugin', 'PIL.XbmImagePlugin', 'PIL.XpmImagePlugin', 'PIL.ImageTk', 'PIL.ImageQt'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='robot_wifi',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
