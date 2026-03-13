from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, DateTime, func, CheckConstraint

from src.database.postgresql.core import Base

class BanModel(Base):
    __tablename__ = "ban_list"

    id: Mapped[int] = mapped_column(ForeignKey("users.tg_id", ondelete="CASCADE"), primary_key=True)
    time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    exp: Mapped[datetime] = mapped_column(DateTime())

class WarningModel(Base):
    __tablename__ = "warning_list"

    id: Mapped[int] = mapped_column(ForeignKey("users.tg_id", ondelete="CASCADE"), primary_key=True)
    count: Mapped[int] = mapped_column(default=0)

    __table_args__ = (
        CheckConstraint("count <= 3", name="limit_count_warnings"),
    )