@echo off
chcp 65001 >nul
echo 🚀 HalluSafe Bench v2.0 一键部署启动脚本
echo ================================================

:: 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)
echo ✅ Python 已安装

:: 安装依赖
echo 📦 正在安装依赖包...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ 依赖安装失败，请检查网络连接
    pause
    exit /b 1
)
echo ✅ 依赖安装完成

:: 初始化数据库
echo 🗄️  正在初始化基准数据库...
python init_final_db.py
if %errorlevel% neq 0 (
    echo ❌ 数据库初始化失败
    pause
    exit /b 1
)
echo ✅ 数据库初始化完成

:: 启动应用
echo 🌐 正在启动HalluSafe Bench系统...
echo ℹ️  启动完成后，请在浏览器中访问: http://localhost:8501
echo ℹ️  默认登录密码: 142354
streamlit run app.py --server.port=8501

pause