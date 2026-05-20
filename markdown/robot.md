 当前项目本质上是一个 Windows 环境下的 Python 桌面自动化测试工具，核心目标不是通用 Wi‑Fi 管理，而是围绕“机器人移动到测试点 -> 切换/扫描 Wi‑Fi -> 执行 ping/iperf -> 生成报表”的一套半自动测试流程。

  项目画像

  - 主入口是 robot_wifi.py:1，用 wxPython 启动桌面 GUI。
  - UI 骨架在 wifi_ui.py:1，看起来是 wxFormBuilder 生成代码，业务逻辑基本都堆在 robot_wifi.py。
  - 默认参数放在 Tools/init.txt:1，包括 SSID、密码、测速时长、服务器 IP、测试点名称等。
  - 业务能力主要来自 mylib/：
      - mylib/oper_wifi.py:1：Wi‑Fi 扫描、连接、netsh 操作、pywifi
      - mylib/oper_robot.py:1：调用机器人 HTTP API，移动、回桩、读取 POI
      - mylib/oper_reg.py:1：改 Windows 网卡注册表/WMI
      - mylib/myiperf.py:1：调用 iperf3.exe
      - mylib/oper_excel.py:1：写 .xls 报表
      - mylib/remote_server.py:1 / mylib/remote_client.py:1：远端联动
  - report/ 里已经有大量历史测试产物，说明这个工具是持续实际使用中的，不是 demo。

  架构判断

  - 这是典型的“单体脚本式桌面工具”：
      - robot_wifi.py 体量约 2771 行，是事实上的控制中心。
      - wifi_ui.py 约 1074 行，只负责界面定义。
      - 其余模块多数是“能力封装”，但耦合仍高，尤其 from mylib import * 和大量共享全局状态。
  - 运行模型是“GUI 驱动 + 多线程后台任务 + 外部系统命令 + 远端设备协作”。
  - 平台假设非常强：
      - 明显依赖 Windows：netsh、winreg、wmi、taskkill、.exe
      - 还依赖真实硬件/环境：机器人、无线网卡、ONU/路由器、iperf 服务端

  当前项目的主要问题

  - 工程化比较弱：没有 README、requirements.txt、pyproject.toml 这类标准项目描述文件。
  - 配置方式偏脆弱：robot_wifi.py 和 wifi_ui.py 都直接 exec() Tools/init.txt:1 / pois.txt 内容，这会放大配置错误和安全风险。
  - 主逻辑过重：robot_wifi.py 同时管 UI、线程控制、业务编排、报表、异常处理，维护成本高。
  - 导入方式混乱：mylib/__init__.py 会递归改 sys.path，大量相对风格导入依赖当前工作目录，后续拆包会很麻烦。
  - 线程控制有风险：项目里有自定义 stop_thread，这类强停线程方式通常不安全，容易留下资源状态不一致。
  - 仓库状态不规范：当前目录下虽有 .git 文件夹，但看起来不是完整 Git 仓库，无法正常 git status，版本追踪能力基本不可用。

  依赖与运行前提

  - Python 库大概率至少需要：wxPython、pywifi、requests、wmi、pythoncom/pywin32、xlrd、xlwt、xlutils、matplotlib、numpy、pandas、flask、selenium、pyautogui、pycryptodome、psutil
  - 外部依赖还包括：
      - Tools/iperf3.exe
      - Tools/chromedriver.exe
      - Windows 无线网卡和管理员权限
      - 可访问的机器人 API 地址，如 192.168.11.1:1448

  如果你要的是“架构与模块分析”，结论就是：这个项目是一个面向真实测试场景的 可用型内部工具，不是标准化软件产品；它的优势是功能集中、落地快，问题是入口过重、配置不安全、环境绑定太死、后续扩展成本高。