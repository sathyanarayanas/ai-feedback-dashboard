import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.feedback import Feedback
from app.schemas.feedback import (
    FeedbackCreate,
    FeedbackListResponse,
    FeedbackRead,
    MetricsResponse,
)
from app.services.analysis import analyze_feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


def serialize_feedback(feedback: Feedback) -> FeedbackRead:
    return FeedbackRead(
        id=feedback.id,
        customer_name=feedback.customer_name,
        email=feedback.email,
        product=feedback.product,
        rating=feedback.rating,
        comment=feedback.comment,
        sentiment=feedback.sentiment,
        sentiment_score=feedback.sentiment_score,
        topics=json.loads(feedback.topics or "[]"),
        created_at=feedback.created_at,
    )


@router.post(
    "",
    response_model=FeedbackRead,
    status_code=status.HTTP_201_CREATED,
)
def create_feedback(
    payload: FeedbackCreate,
    db: Session = Depends(get_db),
) -> FeedbackRead:
    sentiment, sentiment_score, topics = analyze_feedback(
        payload.comment,
        payload.rating,
    )

    feedback = Feedback(
        customer_name=payload.customer_name,
        email=payload.email,
        product=payload.product,
        rating=payload.rating,
        comment=payload.comment,
        sentiment=sentiment,
        sentiment_score=sentiment_score,
        topics=json.dumps(topics),
    )

    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    return serialize_feedback(feedback)


@router.get("", response_model=FeedbackListResponse)
def list_feedback(
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    product: str | None = None,
    sentiment: str | None = None,
    topic: str | None = None,
    search: str | None = None,
) -> FeedbackListResponse:
    query = select(Feedback)

    if product:
        query = query.where(Feedback.product.ilike(f"%{product}%"))

    if sentiment:
        query = query.where(Feedback.sentiment == sentiment.lower())

    if topic:
        query = query.where(Feedback.topics.ilike(f"%{topic}%"))

    if search:
        search_pattern = f"%{search}%"
        query = query.where(
            Feedback.comment.ilike(search_pattern)
            | Feedback.customer_name.ilike(search_pattern)
            | Feedback.product.ilike(search_pattern)
        )

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    feedback_items = db.scalars(
        query.order_by(Feedback.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    ).all()

    return FeedbackListResponse(
        items=[serialize_feedback(feedback) for feedback in feedback_items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/metrics", response_model=MetricsResponse)
def get_metrics(db: Session = Depends(get_db)) -> MetricsResponse:
    feedback_items = db.scalars(select(Feedback)).all()

    sentiment_counts: dict[str, int] = {
        "positive": 0,
        "neutral": 0,
        "negative": 0,
    }
    topic_counts: dict[str, int] = {}
    product_counts: dict[str, int] = {}
    rating_distribution: dict[int, int] = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}

    for item in feedback_items:
        sentiment_counts[item.sentiment] = (
            sentiment_counts.get(item.sentiment, 0) + 1
        )
        product_counts[item.product] = (
            product_counts.get(item.product, 0) + 1
        )
        rating_distribution[item.rating] = (
            rating_distribution.get(item.rating, 0) + 1
        )

        for topic in json.loads(item.topics or "[]"):
            topic_counts[topic] = topic_counts.get(topic, 0) + 1

    average_rating = (
        round(sum(item.rating for item in feedback_items) / len(feedback_items), 2)
        if feedback_items
        else 0.0
    )

    return MetricsResponse(
        total_feedback=len(feedback_items),
        average_rating=average_rating,
        sentiment_counts=sentiment_counts,
        topic_counts=topic_counts,
        product_counts=product_counts,
        rating_distribution=rating_distribution,
    )


@router.get("/{feedback_id}", response_model=FeedbackRead)
def get_feedback(
    feedback_id: int,
    db: Session = Depends(get_db),
) -> FeedbackRead:
    feedback = db.get(Feedback, feedback_id)

    if feedback is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found",
        )

    return serialize_feedback(feedback)