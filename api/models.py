import secrets
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from api.database import Base


def _access_code() -> str:
    return secrets.token_urlsafe(6).upper()[:8]


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="instructor")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    assignments: Mapped[list["Assignment"]] = relationship(back_populates="instructor")


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(primary_key=True)
    instructor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text, default="")
    access_code: Mapped[str] = mapped_column(String(12), unique=True, default=_access_code, index=True)
    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    instructor: Mapped["User"] = relationship(back_populates="assignments")
    submissions: Mapped[list["Submission"]] = relationship(back_populates="assignment")


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("assignments.id"))
    student_name: Mapped[str] = mapped_column(String(120))
    student_email: Mapped[str] = mapped_column(String(255), default="")
    content_text: Mapped[str] = mapped_column(Text)
    original_filename: Mapped[str] = mapped_column(String(255), default="")
    ai_score: Mapped[float] = mapped_column(default=0.0)
    plagiarism_score: Mapped[float] = mapped_column(default=0.0)
    analysis_json: Mapped[str] = mapped_column(Text, default="{}")
    plagiarism_json: Mapped[str] = mapped_column(Text, default="{}")
    status: Mapped[str] = mapped_column(String(30), default="analyzed")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    assignment: Mapped["Assignment"] = relationship(back_populates="submissions")
