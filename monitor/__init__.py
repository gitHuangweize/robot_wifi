# coding=utf-8
"""测速过程中的状态采样与记录。"""

__all__ = [
    'NicSample',
    'NicSampler',
    'parse_netsh_wlan_interfaces',
    'MonitorRecorder',
]


def __getattr__(name):
    if name in ('NicSample', 'NicSampler', 'parse_netsh_wlan_interfaces'):
        from . import nic_sampler
        return getattr(nic_sampler, name)
    if name == 'MonitorRecorder':
        from . import recorder
        return recorder.MonitorRecorder
    raise AttributeError(name)
