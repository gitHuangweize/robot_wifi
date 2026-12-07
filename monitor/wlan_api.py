# coding=utf-8
"""通过 Windows WLAN API 查询当前关联的 RSSI（真实 dBm）。

只查询当前连接状态，不触发无线扫描，不干扰 iperf 打流。
"""

import argparse
import ctypes
import json
import sys


DWORD = ctypes.c_uint32
WORD = ctypes.c_uint16
LONG = ctypes.c_int32
BYTE = ctypes.c_ubyte
HANDLE = ctypes.c_void_p
WCHAR = ctypes.c_wchar

WLAN_API_VERSION_2_0 = 2
WLAN_INTF_OPCODE_RSSI = 0x10000102
WLAN_INTERFACE_STATE_CONNECTED = 1
ERROR_SUCCESS = 0


class GUID(ctypes.Structure):
    _fields_ = [
        ('Data1', DWORD),
        ('Data2', WORD),
        ('Data3', WORD),
        ('Data4', BYTE * 8),
    ]


class WLAN_INTERFACE_INFO(ctypes.Structure):
    _fields_ = [
        ('InterfaceGuid', GUID),
        ('strInterfaceDescription', WCHAR * 256),
        ('isState', ctypes.c_int),
    ]


class WLAN_INTERFACE_INFO_LIST(ctypes.Structure):
    _fields_ = [
        ('dwNumberOfItems', DWORD),
        ('dwIndex', DWORD),
        ('InterfaceInfo', WLAN_INTERFACE_INFO * 1),
    ]


def is_available():
    return sys.platform == 'win32'


class WlanApiError(RuntimeError):
    pass


def normalize_rssi_raw(raw):
    """把 WlanQueryInterface(RSSI) 原始 LONG 归一成近似 dBm。

    依据：
    - NDIS OID_802_11_RSSI：官方写明单位 dBm，常见范围约 -10~-200
      https://learn.microsoft.com/en-us/previous-versions/windows/hardware/network/ff560022(v=vs.85)
    - WLAN API 只声明类型为 LONG，未保证所有驱动都返回 dBm
    - 实测/社区：Broadcom 常直接给负 dBm；Cisco/部分 Intel 给 0~100 指数；
      部分 Realtek 给 0~255。IEEE 802.11 的 RSSI 本就是厂商自定义相对指数。

    返回 (rssi_dbm|None, source, note)
    """
    if raw is None:
        return None, '', 'empty'
    value = int(raw)
    # 已是 dBm（合规驱动）
    if -200 <= value <= -1:
        return float(value), 'wlanapi_dbm', 'NDIS dBm range'
    # 0 通常表示未关联或无效
    if value == 0:
        return None, '', 'zero'
    # 常见 0~100 指数（Cisco/部分 Intel）：经验换算 dBm ≈ raw - 95
    if 1 <= value <= 100:
        return float(value - 95), 'wlanapi_index_0_100', 'vendor index -> raw-95'
    # 常见 0~255 读度：先按有符号字节再偏置（社区对 Realtek 的观察）
    if 101 <= value <= 255:
        signed = value if value < 128 else value - 256
        return float(signed - 50), 'wlanapi_u8_signed', 'u8/signed-byte heuristic'
    return None, '', f'out_of_range:{value}'


class WlanApiRssiProvider:
    """进程内查询当前无线连接的 RSSI（dBm）。"""

    def __init__(self, interface_description=''):
        if not is_available():
            raise OSError('WLAN API 仅在 Windows 上可用')
        self.interface_description = interface_description or ''
        self._wlanapi = ctypes.WinDLL('wlanapi.dll')
        self._configure_api()
        self._handle = HANDLE()
        self._negotiated_version = DWORD()
        self._selected_description = ''
        self._open()

    def _configure_api(self):
        api = self._wlanapi
        api.WlanOpenHandle.argtypes = [
            DWORD, ctypes.c_void_p, ctypes.POINTER(DWORD), ctypes.POINTER(HANDLE),
        ]
        api.WlanOpenHandle.restype = DWORD
        api.WlanCloseHandle.argtypes = [HANDLE, ctypes.c_void_p]
        api.WlanCloseHandle.restype = DWORD
        api.WlanEnumInterfaces.argtypes = [
            HANDLE, ctypes.c_void_p, ctypes.POINTER(ctypes.POINTER(WLAN_INTERFACE_INFO_LIST)),
        ]
        api.WlanEnumInterfaces.restype = DWORD
        api.WlanQueryInterface.argtypes = [
            HANDLE,
            ctypes.POINTER(GUID),
            ctypes.c_int,
            ctypes.c_void_p,
            ctypes.POINTER(DWORD),
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(ctypes.c_int),
        ]
        api.WlanQueryInterface.restype = DWORD
        api.WlanFreeMemory.argtypes = [ctypes.c_void_p]
        api.WlanFreeMemory.restype = None

    def _open(self):
        ret = self._wlanapi.WlanOpenHandle(
            WLAN_API_VERSION_2_0,
            None,
            ctypes.byref(self._negotiated_version),
            ctypes.byref(self._handle),
        )
        if ret != ERROR_SUCCESS:
            raise WlanApiError(f'WlanOpenHandle 失败，错误码 {ret}')

    def _interfaces(self):
        interface_list = ctypes.POINTER(WLAN_INTERFACE_INFO_LIST)()
        ret = self._wlanapi.WlanEnumInterfaces(
            self._handle, None, ctypes.byref(interface_list),
        )
        if ret != ERROR_SUCCESS:
            raise WlanApiError(f'WlanEnumInterfaces 失败，错误码 {ret}')

        items = []
        try:
            count = interface_list.contents.dwNumberOfItems
            if not count:
                return items
            base = ctypes.cast(
                interface_list.contents.InterfaceInfo,
                ctypes.POINTER(WLAN_INTERFACE_INFO),
            )
            for index in range(count):
                info = base[index]
                items.append({
                    'guid': GUID(
                        info.InterfaceGuid.Data1,
                        info.InterfaceGuid.Data2,
                        info.InterfaceGuid.Data3,
                        (BYTE * 8)(*info.InterfaceGuid.Data4),
                    ),
                    'description': info.strInterfaceDescription,
                    'state': info.isState,
                })
        finally:
            self._wlanapi.WlanFreeMemory(ctypes.cast(interface_list, ctypes.c_void_p))
        return items

    def _select_interface(self):
        interfaces = self._interfaces()
        if not interfaces:
            return None

        if self.interface_description:
            key = self.interface_description.lower()
            for info in interfaces:
                if key in info['description'].lower():
                    return info

        for info in interfaces:
            if info['state'] == WLAN_INTERFACE_STATE_CONNECTED:
                return info
        return interfaces[0]

    def _query_rssi(self, guid):
        data_size = DWORD()
        data = ctypes.c_void_p()
        value_type = ctypes.c_int()
        ret = self._wlanapi.WlanQueryInterface(
            self._handle,
            ctypes.byref(guid),
            WLAN_INTF_OPCODE_RSSI,
            None,
            ctypes.byref(data_size),
            ctypes.byref(data),
            ctypes.byref(value_type),
        )
        if ret != ERROR_SUCCESS:
            raise WlanApiError(f'WlanQueryInterface(RSSI) 失败，错误码 {ret}')

        try:
            if data_size.value < ctypes.sizeof(LONG) or not data:
                raise WlanApiError('WLAN API 返回的 RSSI 数据长度为 0')
            rssi = ctypes.cast(data, ctypes.POINTER(LONG)).contents.value
        finally:
            self._wlanapi.WlanFreeMemory(ctypes.cast(data, ctypes.c_void_p))
        return int(rssi)

    def query(self):
        info = self._select_interface()
        if info is None:
            return {}
        self._selected_description = info['description']
        try:
            raw = self._query_rssi(info['guid'])
        except WlanApiError:
            return {}
        rssi_dbm, source, note = normalize_rssi_raw(raw)
        if rssi_dbm is None:
            return {
                'rssi_dbm': None,
                'rssi_source': '',
                'raw_rssi': raw,
                'note': note,
                'interface': self._selected_description,
            }
        return {
            'rssi_dbm': rssi_dbm,
            'rssi_source': source,
            'raw_rssi': raw,
            'note': note,
            'interface': self._selected_description,
        }

    def __call__(self, ssid=''):
        return self.query()

    def close(self):
        if self._handle:
            try:
                self._wlanapi.WlanCloseHandle(self._handle, None)
            except Exception:
                pass
            self._handle = HANDLE()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


def default_provider():
    if not is_available():
        return None
    try:
        return WlanApiRssiProvider()
    except Exception:
        return None


def main():
    parser = argparse.ArgumentParser(description='查询 Windows WLAN API RSSI')
    parser.add_argument('--interface', default='')
    args = parser.parse_args()
    if not is_available():
        print('WLAN API 仅在 Windows 上可用。', file=sys.stderr)
        return 1
    with WlanApiRssiProvider(args.interface) as provider:
        print(json.dumps(provider.query(), ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
