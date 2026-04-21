"""知识库 Agent - 处理文档上传和知识提取"""
import json
from typing import List
from agents.base import BaseAgent
from graph.state import MeetingState, Document, KnowledgeItem
from skills.document_parser import DocumentParser
from config import STORAGE_UPLOADS


class KnowledgeAgent(BaseAgent):
    """
    知识库 Agent
    职责：
    1. 解析上传的文档
    2. 用 LLM 提取文档摘要
    3. 用 LLM 提取关键词标签
    4. 构建知识条目
    """

    def __init__(self):
        super().__init__("KnowledgeAgent")
        self.parser = DocumentParser()

    def process(self, state: MeetingState) -> MeetingState:
        """处理上传的文档并更新知识库"""
        self._log("开始处理文档...")

        docs_to_process = [
            doc for doc in state["uploaded_docs"]
            if not doc.summary and doc.filepath
        ]

        for doc in docs_to_process:
            try:
                content = self.parser.parse(doc.filepath)
                if content:
                    doc.content = content
                    self._log(f"解析文档 {doc.filename} 成功，{len(content)} 字符")

                    doc.summary = self._generate_summary(content)
                    tags = self._extract_tags(content)

                    knowledge_item = KnowledgeItem(
                        source_doc_id=doc.id,
                        content=doc.content[:500],
                        tags=tags
                    )
                    state["knowledge_base"].append(knowledge_item)
                else:
                    state = self._add_error(state, f"无法解析文档 {doc.filename}")
            except Exception as e:
                state = self._add_error(state, f"处理文档 {doc.filename} 失败：{e}")

        self._log(f"知识库现有 {len(state['knowledge_base'])} 条记录")
        return state

    def _generate_summary(self, content: str) -> str:
        """用 LLM 生成文档摘要"""
        system = "你是一个文档摘要生成助手。请用中文为给定文档生成一段简洁的摘要，不超过150字。"
        user = f"请为以下文档内容生成摘要：\n\n{content[:3000]}"
        result = self._call_llm(system, user)
        return result if result else (content[:200] + "..." if len(content) > 200 else content)

    def _extract_tags(self, content: str) -> List[str]:
        """用 LLM 提取关键词标签"""
        system = '你是一个关键词提取助手。请从给定文本中提取3-5个关键标签，以JSON数组格式返回，例如：["会议","项目","计划"]。只返回JSON数组，不要其他内容。'
        user = f"请从以下内容中提取关键标签：\n\n{content[:2000]}"
        result = self._call_llm(system, user)
        if result:
            try:
                tags = json.loads(result.strip().strip("`").strip())
                if isinstance(tags, list):
                    return [str(t) for t in tags[:5]]
            except json.JSONDecodeError:
                pass
        # fallback
        common_words = ["会议", "讨论", "决定", "任务", "项目", "时间", "人员"]
        return [word for word in common_words if word in content]
