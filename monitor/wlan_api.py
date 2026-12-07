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
            rssi = self._query_rssi(info['guid'])
        except WlanApiError:
            return {}
        # 0 通常表示未关联或驱动未上报，避免覆盖 netsh 的估算值。
        if rssi == 0 or rssi < -120:
            return {}
        return {
            'rssi_dbm': float(rssi),
            'rssi_source': 'wlanapi',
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
