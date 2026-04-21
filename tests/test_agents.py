"""
测试会前流程
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from graph.state import MeetingState, Document
from graph.workflow import create_simple_graph
from config import STORAGE_UPLOADS


def test_pre_meeting_flow():
    """测试会前流程"""
    # 创建测试文档
    test_doc_content = """
2026 年度 Q2 项目评审会议

时间：2026 年 4 月 25 日 14:00-16:00
地点：公司三楼会议室 A

参会人员：张三，李四，王五，赵六

议程：
1. Q1 项目进展汇报
2. Q2 目标规划
3. 资源分配讨论
4. 风险识别与应对
"""

    # 创建测试文件
    test_file = STORAGE_UPLOADS / "test_meeting.txt"
    test_file.write_text(test_doc_content, encoding='utf-8')

    # 初始化状态
    initial_state: MeetingState = {
        "meeting_id": "",
        "meeting_info": None,
        "uploaded_docs": [
            Document(
                filename="test_meeting.txt",
                filepath=str(test_file),
            )
        ],
        "knowledge_base": [],
        "agenda_summary": "",
        "notification_messages": [],
        "meeting_phase": "pre",
        "realtime_notes": [],
        "action_items": [],
        "final_summary": "",
        "follow_up_tasks": [],
        "conversation_history": [],
        "long_term_memory": [],
        "errors": [],
    }

    # 创建并运行图
    graph = create_simple_graph()
    config = {"configurable": {"thread_id": "test_001"}}

    print("=" * 50)
    print("测试会前流程")
    print("=" * 50)

    result = graph.invoke(initial_state, config=config)

    # 输出结果
    print("\n【会议信息】")
    if result["meeting_info"]:
        info = result["meeting_info"]
        print(f"  主题：{info.title}")
        print(f"  时间：{info.time}")
        print(f"  地点：{info.location}")
        print(f"  人员：{info.attendees}")
        print(f"  议程：{info.agenda}")
    else:
        print("  未能提取会议信息")

    print("\n【议程摘要】")
    print(result.get("agenda_summary", "无"))

    print("\n【通知消息】")
    for n in result.get("notification_messages", [])[:2]:
        print(f"  发送给 {n.recipient}: {n.content[:50]}...")

    print("\n【错误】")
    for e in result.get("errors", []):
        print(f"  - {e}")

    if not result["errors"]:
        print("  无错误 [OK]")

    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

    return result


if __name__ == "__main__":
    test_pre_meeting_flow()
