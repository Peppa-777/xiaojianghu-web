@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo 未找到虚拟环境，请先按 README 的“快速开始”创建 .venv 并安装依赖。
  pause
  exit /b 1
)

if not exist "db.sqlite3" (
  echo 首次运行，正在初始化数据库和演示数据...
  ".venv\Scripts\python.exe" manage.py migrate
  ".venv\Scripts\python.exe" manage.py seed_demo
)

echo 正在启动博客：http://127.0.0.1:8000/
echo 请保持此窗口打开；按 Ctrl+C 可停止服务。
start "" "http://127.0.0.1:8000/"
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000
pause
