"""MCP Server - Model Context Protocol"""
from mcp.server.fastmcp import FastMCP
from skills.document_parser import DocumentParser
from skills.json_formatter import JSONFormatter
from skills.sms_generator import SMSGenerator, NotificationAgentInput
from skills.summary_generator import SummaryGenerator

# 创建 MCP 服务器
mcp = FastMCP("Meeting Assistant")

# 初始化工具
parser = DocumentParser()
json_formatter = JSONFormatter()
sms_generator = SMSGenerator()
summary_generator = SummaryGenerator()


@mcp.tool()
def parse_document(filepath: str) -> str:
    """
    解析文档并返回内容

    Args:
        filepath: 文件路径

    Returns:
        文档内容文本
    """
    content = parser.parse(filepath)
    return content if content else "无法解析文档"


@mcp.tool()
def format_json(data: str) -> str:
    """
    格式化 JSON 字符串

    Args:
        data: 要格式化的数据（可以是 dict 字符串或 JSON）

    Returns:
        格式化后的 JSON 字符串
    """
    try:
        import ast
        # 尝试解析 Python dict 字符串
        data_obj = ast.literal_eval(data)
        return json_formatter.format(data_obj)
    except:
        # 尝试直接解析 JSON
        if json_formatter.validate(data):
            return json_formatter.format(json_formatter.parse(data))
        return "无效的 JSON 格式"


@mcp.tool()
def generate_sms_notification(
    meeting_title: str,
    meeting_time: str,
    meeting_location: str,
    attendees: str,
    agenda: str = ""
) -> str:
    """
    生成会议通知短信

    Args:
        meeting_title: 会议主题
        meeting_time: 会议时间
        meeting_location: 会议地点
        attendees: 参会人员列表（逗号分隔）
        agenda: 议程（可选）

    Returns:
        JSON 格式的通知消息列表
    """
    attendee_list = [a.strip() for a in attendees.split(",") if a.strip()]
    agenda_list = [a.strip() for a in agenda.split(",") if a.strip()] if agenda else []

    input_data = NotificationAgentInput(
        meeting_title=meeting_title,
        meeting_time=meeting_time,
        meeting_location=meeting_location,
        attendees=attendee_list,
        agenda=agenda_list
    )

    notifications = sms_generator.generate(input_data)
    return json_formatter.format({
        "meeting_title": meeting_title,
        "notifications": notifications
    })


@mcp.tool()
def extract_meeting_info(document_content: str) -> str:
    """
    从文档中提取会议信息

    Args:
        document_content: 文档内容

    Returns:
        JSON 格式的会议信息
    """
    prompt = summary_generator.generate_agenda_summary(document_content)
    # 这里应该调用 LLM，简化版直接返回提示
    return f"请调用 LLM 执行以下提示:\n\n{prompt}"


@mcp.tool()
def generate_summary(notes: str) -> str:
    """
    生成会议总结

    Args:
        notes: 会议记录

    Returns:
        会议总结文本
    """
    prompt = summary_generator.generate_meeting_summary(notes)
    return f"请调用 LLM 执行以下提示:\n\n{prompt}"


if __name__ == "__main__":
    # 运行 MCP 服务器
    mcp.run()
