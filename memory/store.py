"""Memory storage using SQLite"""
import sqlite3
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from .models import MemoryRecord


class MemoryStore:
    """SQLite-based memory storage"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize database schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id TEXT PRIMARY KEY,
                meeting_id TEXT NOT NULL,
                memory_type TEXT NOT NULL,
                content TEXT NOT NULL,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_meeting_id ON memories(meeting_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_memory_type ON memories(memory_type)
        """)
        conn.commit()
        conn.close()

    def save(self, record: MemoryRecord) -> bool:
        """Save a memory record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO memories
                (id, meeting_id, memory_type, content, metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                record.id,
                record.meeting_id,
                record.memory_type,
                record.content,
                str(record.metadata),
                record.created_at.isoformat(),
                record.updated_at.isoformat() if record.updated_at else None
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving memory: {e}")
            return False
        finally:
            conn.close()

    def get_by_meeting(self, meeting_id: str) -> List[MemoryRecord]:
        """Get all memories for a meeting"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT id, meeting_id, memory_type, content, metadata, created_at, updated_at
                FROM memories
                WHERE meeting_id = ?
                ORDER BY created_at DESC
            """, (meeting_id,))
            rows = cursor.fetchall()
            return [
                MemoryRecord(
                    id=row[0],
                    meeting_id=row[1],
                    memory_type=row[2],
                    content=row[3],
                    metadata=eval(row[4]) if row[4] else {},
                    created_at=datetime.fromisoformat(row[5]) if row[5] else datetime.now(),
                    updated_at=datetime.fromisoformat(row[6]) if row[6] else None
                )
                for row in rows
            ]
        finally:
            conn.close()

    def get_by_type(self, meeting_id: str, memory_type: str) -> Optional[MemoryRecord]:
        """Get memory by type for a meeting"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT id, meeting_id, memory_type, content, metadata, created_at, updated_at
                FROM memories
                WHERE meeting_id = ? AND memory_type = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, (meeting_id, memory_type))
            row = cursor.fetchone()
            if row:
                return MemoryRecord(
                    id=row[0],
                    meeting_id=row[1],
                    memory_type=row[2],
                    content=row[3],
                    metadata=eval(row[4]) if row[4] else {},
                    created_at=datetime.fromisoformat(row[5]) if row[5] else datetime.now(),
                    updated_at=datetime.fromisoformat(row[6]) if row[6] else None
                )
            return None
        finally:
            conn.close()
