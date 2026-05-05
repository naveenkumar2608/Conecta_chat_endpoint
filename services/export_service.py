from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.chat_models import ChatSession, ChatMessage
from uuid import UUID

from io import BytesIO

# PDF
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# DOCX
from docx import Document


class ExportService:

    # ============================================================
    # 🔹 INTERNAL: LOAD SESSION + MESSAGES (SAFE)
    # ============================================================
    async def _load_session_with_messages(self, session_id: UUID, db: AsyncSession):
        # 🔹 Fetch session
        result = await db.execute(
            select(ChatSession).where(ChatSession.id == session_id)
        )
        session = result.scalar_one_or_none()

        if not session:
            raise ValueError(f"Chat session not found for ID: {session_id}")

        # 🔹 Fetch messages separately (NO JOIN ISSUES)
        msg_result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
        )
        messages = msg_result.scalars().all()

        return session, messages


    # ============================================================
    # 🔹 TEXT FORMAT
    # ============================================================
    async def get_chat_text(self, session_id: UUID, db: AsyncSession) -> str:
        session, messages = await self._load_session_with_messages(session_id, db)

        formatted = []

        for msg in messages:
            role = "User" if msg.role == "user" else "Assistant"
            formatted.append(f"{role}:\n{msg.content}\n")

        return "\n".join(formatted)


    # ============================================================
    # 🔥 PDF EXPORT
    # ============================================================
    async def export_pdf(self, session_id: UUID, db: AsyncSession) -> BytesIO:
        text = await self.get_chat_text(session_id, db)

        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer)

        styles = getSampleStyleSheet()
        story = []

        for line in text.split("\n"):
            story.append(Paragraph(line, styles["Normal"]))
            story.append(Spacer(1, 8))

        doc.build(story)
        buffer.seek(0)

        return buffer


    # ============================================================
    # 🔥 DOCX EXPORT
    # ============================================================
    async def export_docx(self, session_id: UUID, db: AsyncSession) -> BytesIO:
        text = await self.get_chat_text(session_id, db)

        document = Document()

        for line in text.split("\n"):
            document.add_paragraph(line)

        buffer = BytesIO()
        document.save(buffer)
        buffer.seek(0)

        return buffer


    # ============================================================
    # 🔥 COPY (MARKDOWN FORMAT)
    # ============================================================
    async def get_chat_markdown(self, session_id: UUID, db: AsyncSession) -> str:
        session, messages = await self._load_session_with_messages(session_id, db)

        lines = [f"# {session.title or 'Chat Session'}\n"]

        for msg in messages:
            role = "🧑 User" if msg.role == "user" else "🤖 Assistant"
            lines.append(f"## {role}\n{msg.content}\n")

        return "\n".join(lines)


# 🔹 Singleton instance
export_service = ExportService()