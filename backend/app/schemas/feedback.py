from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class FeedbackCreate(BaseModel):
    customer_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    product: str = Field(min_length=1, max_length=120)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=1, max_length=5000)


class FeedbackRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_name: str
    email: EmailStr
    product: str
    rating: int
    comment: str
    sentiment: str
    sentiment_score: float
    topics: list[str]
    created_at: datetime


class FeedbackListResponse(BaseModel):
    items: list[FeedbackRead]
    total: int
    page: int
    page_size: int


class MetricsResponse(BaseModel):
    total_feedback: int
    average_rating: float
    sentiment_counts: dict[str, int]
    topic_counts: dict[str, int]
    product_counts: dict[str, int]
    rating_distribution: dict[int, int]