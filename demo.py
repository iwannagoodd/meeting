"""
Demo 脚本 - 演示会议助手功能
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from graph.state import MeetingState, Document
from graph.workflow import create_simple_graph
from config import STORAGE_UPLOADS


def demo():
    """演示完整流程"""
    print("=" * 60)
    print("           无纸化会议助手 - Demo")
    print("=" * 60)

    # 创建示例会议文档
    demo_doc = """
2026 年度产品规划会议

时间：2026 年 5 月 10 日 上午 9:00-11:30
地点：公司总部 12 楼多功能厅

参会人员：张三，李四，王五，赵六，钱七

议程：
1. 2025 年产品回顾
2. 市场竞争分析
3. 2026 年产品路线图
4. 资源需求讨论
5. 风险评估

会议资料：
- 2025 年销售报告.pdf
- 竞争对手分析.xlsx
- 产品 roadmap 草案.pptx
"""

    # 创建测试文件
    demo_file = STORAGE_UPLOADS / "demo_meeting.txt"
    demo_file.write_text(demo_doc, encoding='utf-8')
    print(f"\n[1] 创建示例会议文档：{demo_file}")

    # 初始化状态
    initial_state: MeetingState = {
        "meeting_id": "demo_001",
        "meeting_info": None,
        "uploaded_docs": [
            Document(
                filename="demo_meeting.txt",
                filepath=str(demo_file),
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
    print("[2] 初始化会议状态...")

    # 运行工作流
    print("[3] 运行 LangGraph 工作流...")
    graph = create_simple_graph()
    config = {"configurable": {"thread_id": "demo_001"}}
    result = graph.invoke(initial_state, config=config)

    # 显示结果
    print("\n" + "=" * 60)
    print("                    处理结果")
    print("=" * 60)

    if result["meeting_info"]:
        info = result["meeting_info"]
        print(f"""
【会议信息】
  主题：{info.title}
  时间：{info.time}
  地点：{info.location}
  参会人员：{len(info.attendees)} 人
  议程项目：{len(info.agenda)} 项
""")

    print("\n【议程摘要】")
    print(result.get("agenda_summary", "无"))

    print("\n【通知消息】")
    notifications = result.get("notification_messages", [])
    if notifications:
        for n in notifications[:3]:
            print(f"\n  发送给：{n.recipient}")
            print(f"  内容：{n.content}")
    else:
        print("  暂无通知")

    print("\n【知识库】")
    kb = result.get("knowledge_base", [])
    if kb:
        for item in kb:
            print(f"  - {item.content[:50]}...")
    else:
        print("  暂无知识条目")

    print("\n【错误】")
    errors = result.get("errors", [])
    if errors:
        for e in errors:
            print(f"  - {e}")
    else:
        print("  无错误")

    print("\n" + "=" * 60)
    print("Demo 完成!")
    print("=" * 60)
    print("\n提示：运行 'chainlit run app.py -w' 启动完整 UI 界面")

    return result


if __name__ == "__main__":
    demo()
