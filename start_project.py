from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SERVER_DIR = ROOT / "server"
WEB_DIR = ROOT / "web"
LOG_DIR = ROOT / ".runlogs"

VENV_PYTHON = ROOT / ".venv" / "Scripts" / "python.exe"
NPM_CMD = "npm.cmd" if os.name == "nt" else "npm"

BACKEND_HOST = "127.0.0.1"
BACKEND_PORT = 8000
FRONTEND_HOST = "127.0.0.1"
FRONTEND_PORT = 5173


def is_port_open(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.5)
        return sock.connect_ex((host, port)) == 0


def wait_for_port(host: str, port: int, timeout: float = 20.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if is_port_open(host, port):
            return True
        time.sleep(0.5)
    return False


def ensure_exists(path: Path, label: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"{label} 不存在: {path}")


def start_process(command: list[str], cwd: Path, stdout_path: Path, stderr_path: Path) -> subprocess.Popen:
    stdout_file = open(stdout_path, "w", encoding="utf-8")
    stderr_file = open(stderr_path, "w", encoding="utf-8")
    return subprocess.Popen(
        command,
        cwd=str(cwd),
        stdout=stdout_file,
        stderr=stderr_file,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )


def terminate_process(process: subprocess.Popen | None) -> None:
    if process is None or process.poll() is not None:
        return

    try:
        if os.name == "nt":
            process.send_signal(signal.CTRL_BREAK_EVENT)
            time.sleep(1)
        else:
            process.terminate()
            time.sleep(1)
    except Exception:
        pass

    if process.poll() is None:
        process.kill()


def main() -> int:
    print("启动项目中...")

    ensure_exists(VENV_PYTHON, "虚拟环境 Python")
    ensure_exists(SERVER_DIR / "manage.py", "Django 启动文件")
    ensure_exists(WEB_DIR / "package.json", "前端 package.json")

    LOG_DIR.mkdir(exist_ok=True)

    backend_out = LOG_DIR / "backend.out.log"
    backend_err = LOG_DIR / "backend.err.log"
    frontend_out = LOG_DIR / "frontend.out.log"
    frontend_err = LOG_DIR / "frontend.err.log"

    for path in [backend_out, backend_err, frontend_out, frontend_err]:
        if path.exists():
            path.unlink()

    if is_port_open(BACKEND_HOST, BACKEND_PORT):
        print(f"警告：后端端口 {BACKEND_PORT} 已被占用，可能已有 Django 服务在运行。")
    if is_port_open(FRONTEND_HOST, FRONTEND_PORT):
        print(f"警告：前端端口 {FRONTEND_PORT} 已被占用，可能已有前端服务在运行。")

    backend_process = None
    frontend_process = None

    try:
        backend_process = start_process(
            [str(VENV_PYTHON), "manage.py", "runserver", f"{BACKEND_HOST}:{BACKEND_PORT}"],
            SERVER_DIR,
            backend_out,
            backend_err,
        )
        print("后端启动命令已执行。")

        frontend_process = start_process(
            [NPM_CMD, "run", "dev", "--", "--host", FRONTEND_HOST, "--port", str(FRONTEND_PORT)],
            WEB_DIR,
            frontend_out,
            frontend_err,
        )
        print("前端启动命令已执行。")

        backend_ready = wait_for_port(BACKEND_HOST, BACKEND_PORT)
        frontend_ready = wait_for_port(FRONTEND_HOST, FRONTEND_PORT)

        print()
        print(f"后端状态: {'已启动' if backend_ready else '未确认启动成功'}")
        print(f"前端状态: {'已启动' if frontend_ready else '未确认启动成功'}")
        print(f"前端地址: http://{FRONTEND_HOST}:{FRONTEND_PORT}")
        print(f"后台地址: http://{FRONTEND_HOST}:{FRONTEND_PORT}/#/adminLogin")
        print(f"后端地址: http://{BACKEND_HOST}:{BACKEND_PORT}")
        print()
        print(f"日志目录: {LOG_DIR}")
        print("按 Ctrl+C 可停止前后端服务。")

        while True:
            if backend_process.poll() is not None:
                print("后端进程已退出，请查看日志。")
                return 1
            if frontend_process.poll() is not None:
                print("前端进程已退出，请查看日志。")
                return 1
            time.sleep(1)

    except KeyboardInterrupt:
        print()
        print("正在停止服务...")
    except Exception as exc:
        print(f"启动失败: {exc}")
        return 1
    finally:
        terminate_process(frontend_process)
        terminate_process(backend_process)

    print("服务已停止。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
