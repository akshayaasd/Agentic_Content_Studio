"""
routes/history.py
─────────────────
Content generation history management endpoints.

Endpoints
─────────
GET    /api/history?session_id={id}   → list of past ContentHistory records
DELETE /api/history/{item_id}         → delete a specific history record
"""
import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.database import get_db
from ..db.models import ContentHistory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["history"])


@router.get("/history", summary="Get generation history for a session")
async def get_history(
    session_id: str = Query(..., description="Session identifier to filter history"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Return all ContentHistory records for the given *session_id*,
    ordered most-recent first.

    Response shape:
    ```json
    {
      "session_id": "...",
      "items": [ { ...ContentHistory fields... }, ... ]
    }
    ```
    """
    stmt = (
        select(ContentHistory)
        .where(ContentHistory.session_id == session_id)
        .order_by(ContentHistory.created_at.desc())
    )
    result = await db.execute(stmt)
    rows = result.scalars().all()

    logger.info(
        "History query | session_id=%s → %d records", session_id, len(rows)
    )
    return {
        "session_id": session_id,
        "items": [row.to_dict() for row in rows],
    }


@router.delete(
    "/history/{item_id}",
    summary="Delete a history record",
    status_code=200,
)
async def delete_history(
    item_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Delete the ContentHistory record identified by *item_id*.

    Returns:
      200 + `{"deleted": true, "id": item_id}` on success.
      404 if no record with that id exists.
    """
    # Verify the record exists before deleting
    stmt = select(ContentHistory).where(ContentHistory.id == item_id)
    result = await db.execute(stmt)
    record = result.scalar_one_or_none()

    if record is None:
        logger.warning("Delete requested for non-existent id=%s", item_id)
        raise HTTPException(
            status_code=404, detail=f"History item '{item_id}' not found."
        )

    await db.execute(delete(ContentHistory).where(ContentHistory.id == item_id))
    await db.commit()
    logger.info("Deleted ContentHistory id=%s", item_id)

    return {"deleted": True, "id": item_id}
