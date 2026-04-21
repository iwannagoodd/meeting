@echo off
echo ========================================
echo 无纸化会议助手 - 启动脚本
echo ========================================
echo.

echo [*] 检查环境变量...
if not exist .env (
    echo [!] .env 文件不存在，请配置 ANTHROPIC_API_KEY
    echo [!] 复制 .env.example 并修改
    copy .env.example .env
)

echo [*] 启动 Chainlit 服务...
echo [*] 访问 http://localhost:8000
echo.

chainlit run app.py -w