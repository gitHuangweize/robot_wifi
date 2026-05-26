pyinstaller --noconfirm --clean --windowed --onedir --name robot_wifi --paths .\\mylib --paths .\\tcp_remote --add-data "Tools;Tools" --hidden-import myiperf --hidden-import mythread --hidden-import oper_excel --hidden-import oper_reg --hidden-import oper_wifi --hidden-import remote_client --hidden-import remote_server --hidden-import handy_func --hidden-import oper_robot --hidden-import oper_telnet --hidden-import oper_ping --hidden-import oper_charts --hidden-import check_battery --hidden-import wifi_xml --hidden-import tcp_client --hidden-import tcp_ser --hidden-import report_excel --hidden-import wmi --hidden-import pythoncom --hidden-import win32com --hidden-import win32com.client robot_wifi.py

pyinstaller -F -w   --hidden-import myiperf robot_wifi.py

pyinstaller -F -w --hidden-import=comtypes --hidden-import=myiperf robot_wifi.py



pyinstaller --noconfirm --clean --onefile --windowed ^
  --name robot_wifi ^
  --paths .\mylib ^
  --paths .\tcp_remote ^
  --hidden-import myiperf ^
  --hidden-import mythread ^
  --hidden-import oper_excel ^
  --hidden-import oper_reg ^
  --hidden-import oper_wifi ^
  --hidden-import remote_client ^
  --hidden-import remote_server ^
  --hidden-import handy_func ^
  --hidden-import oper_robot ^
  --hidden-import oper_telnet ^
  --hidden-import oper_ping ^
  --hidden-import oper_charts ^
  --hidden-import check_battery ^
  --hidden-import wifi_xml ^
  --hidden-import tcp_client ^
  --hidden-import tcp_ser ^
  --hidden-import report_excel ^
  --hidden-import wmi ^
  --hidden-import pythoncom ^
  --hidden-import win32com ^
  --hidden-import win32com.client ^
  robot_wifi.py