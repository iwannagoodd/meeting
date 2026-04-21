"""
无纸化会议助手 - Chainlit UI 入口
"""
import asyncio
import os       # <--- 添加导入
import shutil   # <--- 添加导入
from pathlib import Path
import chainlit as cl
from graph.state import MeetingState, Document, Message
from graph.workflow import create_simple_graph
from config import STORAGE_UPLOADS
from memory.store import MemoryStore
from memory.models import MemoryRecord

# 初始化记忆存储
memory_store = MemoryStore(str(Path(__file__).parent / "storage" / "memories.db"))

# 系统提示
SYSTEM_PROMPT = """你是一个专业的无纸化会议助手。你可以帮助用户：

1. **会前准备**
   - 读取会议文档，提取会议信息（时间、地点、人员、议程）
   - 生成会议通知短信（JSON 格式）
   - 整理知识库

2. **会中支持**
   - 实时记录会议笔记
   - 提取待办事项

3. **会后总结**
   - 生成会议纪要
   - 创建追踪任务

请友好、专业地响应用户请求。"""

# 当前会议状态
current_state: MeetingState = {
    "meeting_id": "",
    "meeting_info": None,
    "uploaded_docs": [],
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


@cl.on_chat_start
async def on_chat_start():
    """聊天开始时"""
    # 初始化状态
    current_state["meeting_id"] = ""
    current_state["errors"] = []

    # 发送欢迎消息
    await cl.Message(
        content=f"""👋 欢迎使用无纸化会议助手！

{SYSTEM_PROMPT}

**快速开始：**
1. 上传会议通知文档（支持 .txt, .md, .docx, .pdf）
2. 我会自动提取会议信息并生成通知

或者，直接告诉我你需要什么帮助！"""
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """处理用户消息"""
    # 获取用户输入
    user_input = message.content

    # 添加到对话历史
    current_state["conversation_history"].append(
        Message(role="user", content=user_input)
    )

    # 创建处理消息
    msg = cl.Message(content="")
    await msg.send()

    # 检查是否有上传的文件
    if message.elements:
        for file in message.elements:
            await handle_file_upload(file)

    # 判断意图并处理
    response = await process_user_input(user_input)

    # 发送响应
    await msg.stream_token(response)

    # 添加到对话历史
    current_state["conversation_history"].append(
        Message(role="assistant", content=response)
    )


async def handle_file_upload(file):
    """处理文件上传"""
    try:
        # 1. 确定目标路径
        target_path = STORAGE_UPLOADS / file.name
        
        # 确保目标目录存在
        STORAGE_UPLOADS.mkdir(parents=True, exist_ok=True)

        # 2. 复制文件
        # 调试打印，确认属性
        print(f"Debug: File name={file.name}, Has path={hasattr(file, 'path')}, Path val={getattr(file, 'path', None)}")
        
        if hasattr(file, 'path') and file.path is not None:
            # 如果 Chainlit 已经提供了临时文件路径，直接复制
            if os.path.exists(file.path):
                shutil.copy2(file.path, target_path)
                print(f"Success: Copied from {file.path} to {target_path}")
            else:
                raise FileNotFoundError(f"Temporary file not found at {file.path}")
        elif file.content is not None:
            # 备选：如果只有 content
            mode = 'wb' if isinstance(file.content, bytes) else 'w'
            encoding = None if mode == 'wb' else 'utf-8'
            with open(target_path, mode, encoding=encoding) as f:
                f.write(file.content)
        else:
            raise ValueError("File object has neither valid path nor content")

        # 3. 创建文档记录
        doc = Document(
            filename=file.name,
            filepath=str(target_path),
        )
        current_state["uploaded_docs"].append(doc)

        await cl.Message(content=f"📄 已上传文件：{file.name}").send()

        # 4. 触发知识库处理
        await process_knowledge()
        
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"File upload error: {error_trace}")
        await cl.Message(content=f"❌ 文件上传失败：{str(e)}").send()

async def process_knowledge():
    """触发知识库处理流程"""
    graph = create_simple_graph()

    # 运行图
    config = {"configurable": {"thread_id": current_state["meeting_id"] or "default"}}

    try:
        result = await asyncio.to_thread(
            lambda: graph.invoke(current_state, config=config)
        )

        # 更新状态
        current_state.update(result)

        # 反馈结果
        if current_state["meeting_info"]:
            info = current_state["meeting_info"]
            await cl.Message(
                content=f"""
✅ 会议信息提取完成！

**会议主题：** {info.title or '未命名'}
**会议时间：** {info.time or '未提取到'}
**会议地点：** {info.location or '未提取到'}
**参会人员：** {len(info.attendees)} 人
**议程项目：** {len(info.agenda)} 项

可以使用 `/notify` 生成会议通知
"""
            ).send()
        else:
            await cl.Message(
                content="⚠️ 未能从文档中提取到会议信息，请检查文档格式"
            ).send()

    except Exception as e:
        await cl.Message(content=f"❌ 处理失败：{e}").send()


async def process_user_input(user_input: str) -> str:
    """处理用户输入"""
    # 检测命令
    if user_input.strip().startswith("/"):
        return await handle_command(user_input)

    # 默认对话响应
    return f"""收到您的消息：{user_input}

当前会议状态：
- 已上传文档：{len(current_state['uploaded_docs'])} 份
- 会议阶段：{current_state['meeting_phase']}
- 知识库条目：{len(current_state['knowledge_base'])} 条

**可用命令：**
- `/info` - 查看会议信息
- `/notify` - 生成会议通知
- `/notes` - 添加会议笔记
- `/summary` - 生成会议总结
- `/help` - 显示帮助"""


async def handle_command(command: str) -> str:
    """处理命令"""
    cmd = command.strip().lower()

    if cmd == "/info":
        if current_state["meeting_info"]:
            info = current_state["meeting_info"]
            return f"""
## 会议信息

**主题：** {info.title or '未命名'}
**时间：** {info.time or '未提取到'}
**地点：** {info.location or '未提取到'}
**人员：** {', '.join(info.attendees) if info.attendees else '未提取到'}
**议程：** {'、'.join(info.agenda) if info.agenda else '未提取到'}
"""
        return "暂无会议信息，请先上传会议文档"

    elif cmd == "/notify":
        if current_state["notification_messages"]:
            notifications = current_state["notification_messages"]
            output = "## 会议通知\n\n"
            for n in notifications[:3]:  # 只显示前 3 条
                output += f"**发送给 {n.recipient}:**\n{n.content}\n\n"
            if len(notifications) > 3:
                output += f"... 共 {len(notifications)} 条通知"
            return output
        return "暂无通知，请先上传会议文档并提取信息"

    elif cmd == "/notes":
        notes = current_state["realtime_notes"]
        if not notes:
            return "暂无会议笔记"
        return "\n".join([f"[{n.timestamp.strftime('%H:%M')}] {n.content}" for n in notes[-5:]])

    elif cmd == "/summary":
        if current_state["final_summary"]:
            return current_state["final_summary"]
        return "暂无会议总结"

    elif cmd == "/help":
        return """
## 帮助

**会前：**
1. 上传会议文档
2. 自动提取会议信息
3. `/notify` 生成通知

**会中：**
- 直接输入会议内容，我会自动记录
- 待办事项会自动提取

**会后：**
- `/summary` 查看会议纪要

**其他命令：**
- `/info` - 会议信息
- `/notes` - 会议笔记
- `/help` - 帮助
"""

    return f"未知命令：{command}\n使用 `/help` 查看帮助"


@cl.on_chat_end
async def on_chat_end():
    """聊天结束时保存记忆"""
    if current_state["meeting_id"]:
        # 保存会议摘要
        if current_state["final_summary"]:
            record = MemoryRecord(
                meeting_id=current_state["meeting_id"],
                memory_type="summary",
                content=current_state["final_summary"]
            )
            memory_store.save(record)
