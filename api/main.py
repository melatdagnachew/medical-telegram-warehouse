from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from api.database import get_db

app = FastAPI(
    title="Medical Telegram Analytics API",
    description="Analytics API for Ethiopian Medical Telegram Channels",
    version="1.0"
)


@app.get("/")
def root():
    return {"message": "Medical Telegram Analytics API"}


@app.get(
    "/api/channels/{channel_name}/activity",
    summary="Channel activity",
    description="Returns posting activity for a Telegram channel."
)
def channel_activity(
    channel_name: str,
    db: Session = Depends(get_db)
):

    sql = text("""
        SELECT
            channel_name,
            COUNT(*) AS total_posts,
            AVG(views) AS average_views,
            MAX(views) AS max_views,
            SUM(CASE WHEN has_media THEN 1 ELSE 0 END) AS media_posts
        FROM raw.stg_telegram_messages
        WHERE LOWER(channel_name)=LOWER(:channel)
        GROUP BY channel_name
    """)

    result = db.execute(
        sql,
        {"channel": channel_name}
    ).mappings().first()

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Channel not found."
        )

    return result

@app.get(
    "/api/search/messages",
    summary="Search messages",
    description="Search Telegram messages containing a keyword."
)
def search_messages(
    query: str = Query(..., description="Keyword to search"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):

    sql = text("""
        SELECT
            message_id,
            channel_name,
            message_date,
            message_text,
            views,
            forwards
        FROM raw.stg_telegram_messages
        WHERE LOWER(message_text) LIKE LOWER(:keyword)
        ORDER BY message_date DESC
        LIMIT :limit
    """)

    results = db.execute(
        sql,
        {
            "keyword": f"%{query}%",
            "limit": limit
        }
    ).mappings().all()

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No matching messages found."
        )

    return results
