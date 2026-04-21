"""JSON 格式化技能"""
import json
from typing import Any


class JSONFormatter:
    """JSON 格式化工具"""

    @staticmethod
    def format(data: Any, indent: int = 2) -> str:
        """将数据格式化为 JSON 字符串"""
        return json.dumps(data, ensure_ascii=False, indent=indent)

    @staticmethod
    def parse(json_str: str) -> Any:
        """解析 JSON 字符串"""
        return json.loads(json_str)

    @staticmethod
    def validate(json_str: str) -> bool:
        """验证是否为有效 JSON"""
        try:
            json.loads(json_str)
            return True
        except:
            return False
