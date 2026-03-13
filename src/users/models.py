from sqlalchemy import Index, CheckConstraint, VARCHAR, Enum, BigInteger
from sqlalchemy.orm import Mapped, mapped_column

from src.database.postgresql.core import Base
from src.users.enums import Gender, Status

class UserModel(Base):

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(BigInteger(), unique=True)
    name: Mapped[str] = mapped_column(VARCHAR(50), nullable=False)
    gender: Mapped[Gender] = mapped_column(Enum(Gender), nullable=False)
    age: Mapped[int] = mapped_column(default=14, nullable=False)
    status: Mapped[Status] = mapped_column(Enum(Status), nullable=False)

    __table_args__ = (
        Index("user_id_idx", "id"),
        CheckConstraint("age >= 14 and age <= 100", "allow_age_constraint"),
    )