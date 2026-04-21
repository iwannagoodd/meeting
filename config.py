"""全局配置文件"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env
load_dotenv(Path(__file__).parent / ".env", override=True)

# 项目根目录
PROJECT_ROOT = Path(__file__).parent

# 存储路径
STORAGE_UPLOADS = PROJECT_ROOT / "storage" / "uploads"
STORAGE_OUTPUT = PROJECT_ROOT / "storage" / "output"

# 确保目录存在
STORAGE_UPLOADS.mkdir(exist_ok=True)
STORAGE_OUTPUT.mkdir(exist_ok=True)

# LangGraph 配置
GRAPH_CHECKPOINT_PATH = PROJECT_ROOT / "storage" / "checkpoints.sqlite"

# LLM 配置
LLM_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen-plus")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://dashscope.aliyuncs.com/compatible-mode/v1")


# 会议状态枚举
class MeetingPhase:
    PRE = "pre"
    IN = "in"
    POST = "post"
