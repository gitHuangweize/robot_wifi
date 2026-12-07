# coding=utf-8
"""测速过程中的状态采样与记录。"""

__all__ = [
    'NicSample',
    'NicSampler',
    'parse_netsh_wlan_interfaces',
    'MonitorRecorder',
    'TelnetSample',
    'TelnetConfig',
    'TelnetSampler',
    'TelnetClient',
    'StdlibTelnetClient',
    'MonitorPlotter',
    'StageMonitorSession',
]


def __getattr__(name):
    if name in ('NicSample', 'NicSampler', 'parse_netsh_wlan_interfaces'):
        from . import nic_sampler
        return getattr(nic_sampler, name)
    if name == 'MonitorRecorder':
        from . import recorder
        return recorder.MonitorRecorder
    if name in ('TelnetSample', 'TelnetConfig', 'TelnetSampler'):
        from . import telnet_sampler
        return getattr(telnet_sampler, name)
    if name in ('TelnetClient', 'StdlibTelnetClient'):
        from . import telnet_client
        return getattr(telnet_client, name)
    if name == 'MonitorPlotter':
        from . import plotter
        return plotter.MonitorPlotter
    if name == 'StageMonitorSession':
        from . import stage_runner
        return stage_runner.StageMonitorSession
    raise AttributeError(name)
