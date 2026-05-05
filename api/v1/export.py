from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from db.session import get_db
from services.export_service import export_service

router = APIRouter()


# 🔹 EXPORT PDF
@router.get("/export/pdf/{session_id}")
async def export_pdf(session_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        file = await export_service.export_pdf(session_id, db)

        return StreamingResponse(
            file,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=chat_{session_id}.pdf"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 🔹 EXPORT DOCX
@router.get("/export/docx/{session_id}")
async def export_docx(session_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        file = await export_service.export_docx(session_id, db)

        return StreamingResponse(
            file,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f"attachment; filename=chat_{session_id}.docx"}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
from fastapi.responses import JSONResponse

# 🔹 COPY CHAT (MARKDOWN)
@router.get("/copy/{session_id}")
async def copy_chat(session_id: UUID, db: AsyncSession = Depends(get_db)):
    try:
        content = await export_service.get_chat_markdown(session_id, db)

        return JSONResponse(
            content={
                "session_id": str(session_id),
                "copied_text": content
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))