# robot_wifi 打包说明

## 推荐命令（slim 单体 exe）

在项目根目录执行：

```powershell
.\build_release.ps1
```

只编译、不同步后自动启动：

```powershell
.\build_release.ps1 -NoStart
```

产物：

- `dist\robot_wifi.exe`
- `dist\release\`：`robot_wifi.exe` + `Tools\` + `report\`

## 等价核心 PyInstaller 参数

```powershell
.\.venv\Scripts\pyinstaller.exe --noconfirm --clean --onefile --windowed `
  --name robot_wifi `
  --paths .\mylib `
  --paths .\tcp_remote `
  --exclude-module pandas --exclude-module socks --exclude-module urllib3.contrib.socks `
  # ... 其余 excludes / hidden-imports 见 build_release.ps1 ...
  robot_wifi.py
```

要点：

- 入口固定 `robot_wifi.py`
- 使用 `.venv` 内 PyInstaller
- 单体 `--onefile --windowed`
- 排除 `pandas` / `socks` 等瘦身
- 需带 `monitor.*`、`skip_robot_util`、`unittest`（pyparsing 依赖）
- 发布目录手动同步 `Tools` 与 `report`（脚本已做）

## 历史备忘（勿优先使用）

旧 onedir / 未瘦身命令仅作对照，见 git 历史或下方草稿：

```text
pyinstaller --noconfirm --clean --windowed --onedir --name robot_wifi ...
pyinstaller -F -w --hidden-import=myiperf robot_wifi.py
```
