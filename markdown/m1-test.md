 # Windows 单文件打包并验证 Telnet 功能

  ## Summary

  目标是在 Windows 上把当前项目打成一个可直接双击启动的单文件 exe，优先验证 param 页里的 Telnet UI、测试Telnet 按钮和命令执行链路是否正常。打包工具采用 PyInstaller，但首轮仍按“单文件 + 明确携带 Tools/ 资
  源”的方式做，避免只打出 exe 却因为 init.txt、iperf3.exe 等资源缺失而无法启动。

  ## Key Changes / Packaging Approach

  - 打包入口固定为 robot_wifi.py，不要用 wifi_ui.py。
  - Windows 打包环境建议固定：
      - Python 3.10.x 或 3.11.x
      - 已安装 pyinstaller
      - 已能在源码模式下运行 python robot_wifi.py
  - 运行时必须一并提供的资源：
      - Tools/init.txt
      - Tools/pois.txt
      - Tools/wpa3.xml
      - Tools/iperf3.exe
      - Tools/chromedriver.exe
      - Tools/cygcrypto-3.dll
      - Tools/cygwin1.dll
      - Tools/cygz.dll
  - 由于代码里大量使用相对路径如 Tools\\init.txt，单文件模式下也必须把 Tools/ 目录带到最终运行目录附近；不要尝试把这些文件都内嵌后再改路径逻辑，首轮验证不值得。
  - PyInstaller 命令以单文件为目标，但同时保留 Tools/ 目录到输出目录：
      - 构建命令核心思路：
          - --onefile
          - --windowed
          - --name robot_wifi
          - --add-data "Tools;Tools"
          - 补必要 hidden imports：wmi、pythoncom、win32com
  - 不要把这次目标定义成“完全独立于目录的纯单 exe”；当前代码结构决定了它更像“一个 exe + 同级 Tools 目录”的单文件交付。

  ## Implementation Steps

  - 在 Windows 虚拟环境中安装最小打包依赖：
      - pyinstaller
      - 如果源码模式还没补齐，则补当前项目运行所需依赖，如 wxPython、pywifi、requests、psutil、WMI、pywin32、xlrd、xlwt、xlutils、matplotlib、numpy、pandas
  - 先做源码运行前置确认：
      - python robot_wifi.py
      - 确认 UI 正常弹出，param 页可滚动，Telnet 区域可见
  - 执行首轮打包：
      - pyinstaller --noconfirm --clean --onefile --windowed --name robot_wifi --add-data "Tools;Tools" --hidden-import wmi --hidden-import pythoncom --hidden-import win32com robot_wifi.py
  - 构建后验证输出目录：
      - dist/robot_wifi.exe 存在
      - dist/Tools/ 目录存在且包含上面列出的关键文件
  - 运行 exe 验证 Telnet：
      - 双击 dist/robot_wifi.exe
      - 打开 param 页
      - 勾选 启用Telnet二阶段测试
      - 填目标 IP、端口、用户名、密码、提示符
      - 配置命令和还原命令各填 1-2 条最简单、可逆的命令
      - 点击 测试Telnet
      - 观察弹框、日志和目标设备行为
  - 如果单文件模式有资源路径或启动异常，再做一次“仅用于排障”的对照打包：
      - 改成 --onedir
      - 其余参数保持一致
      - 用来判断问题来自单文件解包路径还是依赖缺失

  ## Test Plan

  - 启动验证
      - exe 能正常弹出主窗口
      - 不需要设置 WXSUPPRESS_SIZER_FLAGS_CHECK
      - param 页滚动正常，Telnet 区域不被截断
  - Telnet UI 验证
      - 勾选前相关输入框应禁用，勾选后可编辑
      - 测试Telnet 按钮可用
      - 空 IP、非法端口、空命令时能给出错误提示
  - Telnet 连通性验证
      - 使用一个已知可达的 Telnet 设备
      - 测试Telnet 先执行配置命令，再执行还原命令
      - 成功时弹出成功提示
      - 失败时日志中能看到失败阶段
  - 日志验证
      - 检查 report/log/wifiLog*.txt
      - 确认 exe 启动和 Telnet 执行路径都有日志记录
  - 对照验证
      - 如果 --onefile 失败但 --onedir 成功，则问题优先归因于单文件资源路径/解包环境，而不是 Telnet 功能本身

  ## Assumptions

  - 本次目标是“先验证 Telnet UI/连通性”，不要求立刻验证完整定点打流链路。
  - 目标运行环境是 Windows，本地已有可用的 Telnet 设备或服务端。
  - 当前代码继续使用相对路径访问 Tools/，因此首轮交付默认允许 exe 旁边存在 Tools/ 目录。
  - 如果后续你要追求真正的“一个 exe 完全自包含”，那将是下一阶段任务，需要专门梳理资源路径和 sys._MEIPASS 兼容逻辑。
