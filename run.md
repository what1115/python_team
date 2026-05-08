# 项目启动说明

这个项目是一个前后端分离项目：

- 后端：Django，目录是 `server`
- 前端：Vite + Vue，目录是 `web`
- 数据库：MySQL，库名是 `python_team`

## 一键启动

在项目根目录运行：

```powershell
.\\.venv\\Scripts\\python.exe .\\start_project.py
```

如果你当前已经激活了虚拟环境，也可以运行：

```powershell
python .\\start_project.py
```

脚本会自动：

- 检查后端虚拟环境 Python 是否存在
- 启动 Django 后端
- 启动 Vite 前端
- 把日志写到 `.runlogs`

启动成功后访问：

- 前端首页：`http://127.0.0.1:5173`
- 后台登录页：`http://127.0.0.1:5173/#/adminLogin`
- Django 后端：`http://127.0.0.1:8000`

默认后台账号：

- 用户名：`admin123`
- 密码：`admin123`

## 手动启动

### 1. 启动 MySQL

确保本机 MySQL 已启动，并且存在如下数据库：

```sql
CREATE DATABASE IF NOT EXISTS python_team DEFAULT CHARSET utf8 COLLATE utf8_general_ci;
```

如果你还没有导入数据，可以执行项目根目录的 SQL：

```powershell
mysql -u root -p python_team < .\\python_team.sql
```

项目当前默认数据库配置在：

- 主机：`127.0.0.1`
- 端口：`3306`
- 用户名：`root`
- 密码：`123456`
- 数据库：`python_team`

对应配置文件：

- [settings.py](D:\Code\True\Project\BS\test1\python_team\server\server\settings.py)

### 2. 启动后端

进入后端目录：

```powershell
cd .\\server
```

如果是第一次启动，先安装依赖：

```powershell
..\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
```

启动 Django：

```powershell
..\\.venv\\Scripts\\python.exe manage.py runserver 127.0.0.1:8000
```

### 3. 启动前端

新开一个终端，进入前端目录：

```powershell
cd .\\web
```

如果是第一次启动，先安装依赖：

```powershell
npm install
```

启动前端：

```powershell
npm run dev -- --host 127.0.0.1 --port 5173
```

## 日志位置

如果你使用 `start_project.py` 一键启动，日志会写到：

- [backend.out.log](D:\Code\True\Project\BS\test1\python_team\.runlogs\backend.out.log)
- [backend.err.log](D:\Code\True\Project\BS\test1\python_team\.runlogs\backend.err.log)
- [frontend.out.log](D:\Code\True\Project\BS\test1\python_team\.runlogs\frontend.out.log)
- [frontend.err.log](D:\Code\True\Project\BS\test1\python_team\.runlogs\frontend.err.log)

## 停止项目

如果你是手动启动的，在对应终端按 `Ctrl + C` 即可停止。

如果你是运行 `start_project.py` 启动的：

- 保持脚本窗口打开
- 在脚本窗口按 `Ctrl + C`

脚本会自动停止前后端子进程。

## 常见问题

### 1. 登录接口跨域

这个问题已经在项目里修过了，后端已允许前端本地地址跨域访问。

### 2. 后台提示“演示帐号无法操作”

本地开发环境已经关闭这层限制，可以正常新增、编辑、删除。

### 3. 某些封面图片 404

这通常是数据库里记录了旧图片路径，但本地文件不存在。不会影响项目启动，但会导致个别卡片图片显示失败。
