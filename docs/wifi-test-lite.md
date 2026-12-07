# wifi-test-lite 分支需求文档

## 1. 背景

当前项目是 Windows 环境下的 wxPython 桌面自动化测试工具，核心流程是：

机器人移动到测试点 -> 连接/扫描 WiFi -> 执行 ping/iperf -> 生成报表。

现状问题：

- 主逻辑集中在 `robot_wifi.py`，体量大、UI 与业务编排深度耦合。
- 历史模块较多，部分功能（ONU Web Selenium 自动化）已不再需要。
- 配置依赖 `exec()` 读取文本，缺少校验，出错时定位困难。
- 启动、依赖安装、打包流程不够顺畅。
- 测试过程中缺少设备状态和网卡信号的同步记录，特别是天线切换、RSSI 变化无法回溯。

本分支目标：先精简模块、稳定运行，再增量实现“测速过程状态采样与报告增强”。

## 2. 目标与非目标

### 2.1 目标

- 裁掉确定不用的模块和依赖，让安装、启动、编译/打包更顺畅。
- 保留并稳定现有核心能力：
  - 机器人定点/路线移动
  - WiFi 连接与状态检查
  - iperf 上下行测速
  - ping 测试
  - telnet 命令执行
  - 测试报告输出
- 新增测速过程中的 telnet 状态采样：
  - 定时执行设备查询命令
  - 记录设备原始返回
  - 自动识别状态变化（如天线切换）
- 新增网卡状态采样：
  - RSSI / 信号质量
  - 协商速率
  - BSSID / SSID / 信道 / 频段
- 每次测速生成：
  - 采样明细 CSV
  - 状态事件 JSON
  - 吞吐 + RSSI 曲线 PNG
- 报告增加状态摘要和曲线文件引用，便于复盘天线切换对速率的影响。

### 2.2 非目标

- 本期不做完整 Web 前端重构或大屏看板。
- 本期不做人工交互式终端（不要求实时手敲命令看回显）。
- 本期不保留 ONU Web（Selenium）自动化。
- 不改变现有测试物理拓扑：客户端 PC + 远端 iperf server。

## 3. 用户需求

### R1 机器人定点/路线

- 可从机器人 POI 列表中选择测试点。
- 支持按顺序执行测试点。
- 支持每个点重复测速次数。
- 移动后等待到达；失败或超时应记录并继续/终止（可配置）。

### R2 iperf 测速

- 支持上传/下载方向。
- 可配置时长、端口、额外 iperf 参数。
- 输出平均速率、最大速率、测试时间。

### R3 测速期间 telnet 状态采样

- 可配置：
  - host / port / username / password / prompt
  - 查询命令一条或多条
  - 采样间隔
- 在每个 iperf 测试阶段内定时执行查询命令。
- 记录时间戳、命令、完整返回。
- 与上一次返回对比，发生变化时记录“状态变化事件”。
  - 默认用完整输出 diff 判定。
  - 可选正则提取字段（如 `antenna`、`band`、`mode`）用于更清晰的曲线标注。
- telnet 失败默认只记录告警，不中断 iperf；可配置严格模式。

### R4 网卡状态采样

- 测速期间每 1 秒采样一次：
  - RSSI（优先 dBm，拿不到时用信号百分比）
  - 信号质量
  - 协商发送/接收速率
  - BSSID / SSID
  - 信道 / 频段
- 数据与 iperf interval 时间轴对齐。
- BSSID 变化记为“漫游事件”。

### R5 每次测速曲线

- 双轴曲线：吞吐（Mbps）+ RSSI（dBm/%）。
- 竖线标注：
  - 天线状态变化
  - BSSID 变化 / 漫游
- 输出 PNG、CSV、JSON，文件名带测试点、频段、方向、次数、时间。

### R6 报告

- 汇总每次测速记录，至少包含：
  - 机器人位置、次数、频段、方向
  - 平均/最大速率
  - RSSI 均值/最小值
  - 天线切换次数与时间点
  - 异常信息
  - 曲线文件路径
- 可选：在 xls/html 报告中嵌入曲线图片。

### R7 使用体验

- 优先保留现有 GUI 操作方式，减少迁移成本。
- 配置项改为结构化表单并提供校验。
- 启动前做预检：机器人、网卡、ONU telnet、iperf 端口。
- 错误提示给出可执行的下一步，而不是直接抛 traceback。
- 运行日志清晰区分：主流程、iperf、telnet、采样、报告。

## 4. 优先级

| 优先级 | 内容 |
| --- | --- |
| P0 | 模块精简、依赖整理、启动/运行稳定 |
| P0 | telnet 定时采样 + 状态变化检测 |
| P0 | 网卡 RSSI/状态采样 + CSV |
| P1 | 吞吐 + RSSI 曲线 PNG |
| P1 | 报告增加状态摘要与曲线引用 |
| P2 | 配置表单优化、预检 |
| P2 | Web UI / 实时看板 |

## 5. 模块精简候选

原则：先静态检查引用，再删除；每次删除后做启动冒烟验证。

### 5.1 可直接移除（需 grep 确认无引用）

| 路径 | 原因 |
| --- | --- |
| `mylib/webRun_onu.py` | ONU Web Selenium 自动化，当前主流程已不启用 |
| `mylib/web_page/**` | ONU Web 页面对象，随上项移除 |
| `Tools/chromedriver.exe` | 仅供 ONU Web 自动化 |
| `Tools/143.0.7499.169*` | Chrome 历史版本资源 |
| `tcp_remote/tcp_client0.py` | 疑似旧版本，未被引用 |
| `mylib/remote_server0.py` | 疑似旧版本，未被引用 |
| `mylib/oper_robot0.py` | 疑似旧版本，未被引用 |
| `mylib/tetest.py` | 疑似测试/临时模块 |
| `*.zip`（根目录历史包） | 历史备份，不参与运行 |
| `__pycache__/`、`.idea/` | 缓存与 IDE 配置，不应入库运行 |

### 5.2 待确认后移除

| 路径 | 说明 |
| --- | --- |
| `map_file/**` | 若当前流程只按 POI 名称移动，可移除；需确认是否用于建图/地图导入 |
| `get_wifi_mess.py`、根目录 `check_battery.py` | 与 `mylib` 内同名能力重复，需确认是否为独立入口 |
| `Tools/cygwin1.dll`、`cygcrypto-3.dll`、`cygz.dll` | 需确认 `iperf3.exe` 是否依赖 |

### 5.3 必须保留

- `mylib/oper_robot.py`：机器人 API
- `mylib/myiperf.py`：iperf 封装
- `mylib/oper_wifi.py`、`mylib/oper_reg.py`：网卡控制
- `mylib/oper_telnet.py`：telnet（后续改造）
- `mylib/oper_ping.py`：ping 测试
- `mylib/oper_excel.py`、`tcp_remote/report_excel.py`：报表与日志
- `iperf_curve_analyzer.py`：曲线/JSON 分析
- `robot_wifi.py`、`wifi_ui.py`：现有主流程与 UI（本期先保留）

### 5.4 依赖整理

- 移除 Selenium/pyautogui 相关依赖（随 ONU Web 模块删除）。
- 补充 `requirements.txt`，区分运行依赖与开发/打包依赖。
- 明确 Python 版本（受 `telnetlib` 影响，建议锁 3.11，或迁移到 `telnetlib3`）。

## 6. 新增模块设计

```text
monitor/
  __init__.py
  nic_sampler.py      # 网卡 RSSI/速率/BSSID 采样
  telnet_sampler.py   # telnet 定时查询与状态变化检测
  recorder.py         # CSV/JSON 落盘
  plotter.py          # 吞吐 + RSSI 曲线
  events.py           # 事件数据结构
```

### 6.1 网卡采样

- 优先使用 `netsh wlan show interfaces` 获取已连接网络状态。
- RSSI dBm 通过 `pywifi` 扫描结果补充。
- 独立线程，默认 1 秒周期。
- 输出字段：

```text
timestamp, rssi_dbm, signal_pct, link_tx_mbps, link_rx_mbps,
bssid, ssid, channel, band
```

### 6.2 Telnet 采样

- 每个测试阶段建立一条连接，阶段结束关闭。
- 命令串行执行，避免并发写同一会话。
- 保存每次返回原文，计算 diff；变化时生成事件。
- 输出字段：

```text
timestamp, command, output, output_hash, changed, parsed_fields
```

### 6.3 文件产物

每个测速阶段输出：

```text
report/<子目录>/
  <point>_<band>_<direction>_<try>_monitor.csv
  <point>_<band>_<direction>_<try>_events.json
  <point>_<band>_<direction>_<try>_monitor.png
```

## 7. 接口草案

```python
class NicSampler:
    def start(self, interval=1.0): ...
    def stop(self): ...
    def samples(self): ...


class TelnetSampler:
    def start(self, config, interval=3.0): ...
    def stop(self): ...
    def samples(self): ...
    def events(self): ...


class MonitorRecorder:
    def add_nic_sample(self, sample): ...
    def add_telnet_sample(self, sample): ...
    def save_csv(self, path): ...
    def save_events(self, path): ...


class MonitorPlotter:
    def plot(self, nic_samples, iperf_intervals, events, output_path): ...
```

## 8. 验收标准

- 在干净 Windows 环境按文档安装依赖后可启动现有 GUI。
- 移除 Selenium/chromedriver 后主流程仍可运行。
- 单点 iperf 测试自动生成 CSV、JSON、PNG 三类文件。
- telnet 定时采样能根据返回变化识别天线状态切换。
- RSSI 曲线与 iperf 时间轴对齐，BSSID 变化有标记。
- 报告包含 RSSI 摘要、切换次数、切换时间和曲线路径。
- telnet 失败不会导致测速崩溃（默认非严格模式）。
- 删除模块后无 ImportError，打包命令可复用。

## 9. 里程碑与估算

| 阶段 | 内容 | 预估 |
| --- | --- | --- |
| M0 | 分支、需求文档、依赖引用审计 | 0.5 天 |
| M1 | 模块精简 + 冒烟运行 + requirements | 1–2 天 |
| M2 | 网卡采样 + CSV | 0.5–1 天 |
| M3 | telnet 采样 + 变化检测 | 1–2 天 |
| M4 | 曲线 + 报告集成 | 1 天 |
| M5 | 真机联调与稳定 | 1–2 天 |

合计约 **5–8 人天**；token 约 **30–70 万**。

## 10. 待确认问题

1. telnet 查询天线状态的命令示例及返回样例是什么？
2. 天线切换判定用“输出全文变化”还是“正则提取字段变化”？
3. RSSI 优先 dBm 还是 Windows 信号百分比？两者都记录是否可以？
4. 报告需要直接嵌入曲线图，还是只给文件路径？
5. telnet 采样失败时，默认继续测速还是严格失败？
6. `map_file` 是否仍在当前建图/移动流程中使用？

## 11. 风险

- Windows 强绑定：`netsh`、`winreg`、`wmi`、`iperf3.exe`、管理员权限。
- `telnetlib` 在 Python 3.13 移除，需锁版本或替换库。
- 精简模块时可能误删被动态导入的代码，必须每次 grep + 冒烟验证。
- 真机联调依赖机器人、ONU、无线网卡，实际耗时不可控。

## 12. M1 执行记录

执行日期：2026-12-07

### 12.1 引用审计结论

已用 `rg` 全仓库检查以下候选模块，确认主流程无有效引用：

- `webRun_onu`：仅 `mylib/__init__.py` 与 `robot_wifi.py` 中存在注释引用。
- `web_page`：仅被 `webRun_onu.py` 引用。
- `remote_lib`、`RobotRemoteServer`：仅存在注释引用。
- `tcp_client0`、`remote_server0`、`oper_robot0`、`tetest`、`test.py`、`wo.py`：无引用。
- `chromedriver`、`selenium`、`pyautogui`：仅 ONU Web 模块使用。

### 12.2 已删除

- `mylib/webRun_onu.py`
- `mylib/web_page/`（全部页面对象与 `wifiLog.txt`）
- `mylib/remote_lib/`（`Remote.py`、`RobotRemoteServer.py`）
- `mylib/remote_server0.py`
- `mylib/oper_robot0.py`
- `mylib/tetest.py`
- `mylib/test.py`（空文件）
- `tcp_remote/tcp_client0.py`
- `tcp_remote/wo.py`
- `Tools/chromedriver.exe`
- `Tools/143.0.7499.169/`、`Tools/143.0.7499.169.zip`
- 各目录 `__pycache__/`

### 12.3 同时清理

- `mylib/__init__.py`：移除废弃的 `webRun_onu` 注释导入。
- `robot_wifi.py`：移除未使用的 `driver_path`、`close_all_driver()` 和 ONU Web 残留注释。
- `check_battery.py`、`mylib/check_battery.py`：移除未使用的 Flask 导入和 `app` 对象。

### 12.4 暂不删除

- `map_file/`：未发现代码引用，但可能是外部建图数据，待确认。
- 根目录 `check_battery.py` 与 `mylib/check_battery.py`：内容完全一致；当前保留两份以避免导入路径回归。
- `get_wifi_mess.py`：独立诊断脚本，不影响主流程。
- `Tools/cygwin1.dll`、`cygcrypto-3.dll`、`cygz.dll`：保留，供 `iperf3.exe` 依赖。
- 根目录历史 zip：保留为本地备份，不随仓库提交。

### 12.5 冒烟结果

- `python3 -m compileall` 全部通过。
- 移除模块后无断链导入（`tcp_remote` 为命名空间包，`tcp_remote.tcp_client` 可正常解析）。
- 仅存在既有 `SyntaxWarning`（`return` in `finally`、正则未使用 raw string），不影响运行。
- 未在 Linux 环境执行 GUI 启动、机器人和网卡联调；需在 Windows 测试机复验。

### 12.6 依赖清单

新增：

- `requirements.txt`：运行依赖
- `requirements-dev.txt`：运行依赖 + PyInstaller

推荐 Python 3.10/3.11，避免 Python 3.13 移除 `telnetlib` 的问题。

## 13. M2 执行记录

执行日期：2026-12-07

### 13.1 已实现

- `monitor/nic_sampler.py`
  - 解析 `netsh wlan show interfaces`，兼容中英文输出。
  - 字段：接口、状态、SSID、BSSID、信号百分比、RSSI、信道、频段、收发协商速率、无线类型。
  - `NicSampler` 支持后台线程、可配置间隔、订阅回调、历史采样。
- `monitor/wlan_api.py`
  - 通过 `ctypes` 调用 `wlanapi.dll`，使用 `WlanQueryInterface` 查询当前关联 RSSI。
  - 返回真实 dBm，进程内查询，不触发无线扫描，不干扰 iperf。
  - Windows 上 `NicSampler` 默认自动启用；非 Windows 或调用失败时自动回退到 netsh 估算值。
- `monitor/recorder.py`
  - `MonitorRecorder` 按行实时写 `*_monitor.csv`。
  - 预留事件写入 `*_events.json`，供 M3 天线切换事件使用。
- `monitor/__init__.py`
  - 懒加载导出，支持 `from monitor import NicSampler, MonitorRecorder`。

### 13.2 CLI

```bash
python -m monitor.nic_sampler --once
python -m monitor.nic_sampler --interval 1 --duration 60 --csv out.csv
python -m monitor.wlan_api
```

### 13.3 说明

- Windows 上优先使用 WLAN API，CSV 中 `rssi_source=wlanapi`。
- WLAN API 不可用或未关联时，按 `rssi_dbm = signal_pct / 2 - 100` 估算，标记 `rssi_source=estimated_from_signal_pct`。
- 不使用 `pywifi` 主动扫描作为周期采样源，避免扫描导致打流掉速。
- BSSID 变化即漫游事件；该判定留给 M3/M4 与事件合并。

### 13.4 冒烟结果

- 中文/英文 netsh 样例解析通过。
- 注入命令的采样线程测试通过，CSV 与 events JSON 正常落盘。
- WLAN API provider 在非 Windows 环境安全降级，注入真实 dBm 的覆盖逻辑通过。
- `compileall` 通过。
- 当前 Linux 环境无法加载 `wlanapi.dll` 且无 `netsh`，CLI 会明确提示并以 1 退出；需在 Windows 测试机复验真实 RSSI。
