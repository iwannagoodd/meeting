"""文档解析技能 - 支持多种格式"""
from pathlib import Path
from typing import Optional


class DocumentParser:
    """文档解析器"""

    def __init__(self):
        self.supported_extensions = {".txt", ".md", ".docx", ".pdf"}

    def parse(self, filepath: str) -> Optional[str]:
        """
        解析文档并返回内容
        """
        path = Path(filepath)
        ext = path.suffix.lower()

        if ext not in self.supported_extensions:
            return None

        try:
            if ext == ".docx":
                return self._parse_docx(filepath)
            elif ext == ".pdf":
                return self._parse_pdf(filepath)
            else:  # .txt, .md
                return self._parse_text(filepath)
        except Exception as e:
            print(f"Error parsing {filepath}: {e}")
            return None

    def _parse_text(self, filepath: str) -> str:
        """解析纯文本文件"""
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()

    def _parse_docx(self, filepath: str) -> str:
        """解析 Word 文档"""
        from docx import Document
        doc = Document(filepath)
        return "\n".join([para.text for para in doc.paragraphs if para.text])

    def _parse_pdf(self, filepath: str) -> str:
        """解析 PDF 文件"""
        from PyPDF2 import PdfReader
        reader = PdfReader(filepath)
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text())
        return "\n".join(text_parts)
