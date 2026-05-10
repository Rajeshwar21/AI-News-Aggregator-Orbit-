from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    item_id: Mapped[int] = mapped_column(Integer, ForeignKey("feed_items.id"), nullable=False)
    rating: Mapped[str] = mapped_column(String, nullable=False)  # "up" | "down"
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
