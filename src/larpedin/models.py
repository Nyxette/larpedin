from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    forwarding_address: Mapped[str | None] = mapped_column(unique=True)
    prefs: Mapped[dict] = mapped_column(JSONB, server_default="{}")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class RawEmail(Base):
    __tablename__ = "raw_emails"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    source: Mapped[str]
    message_id: Mapped[str] = mapped_column(unique=True)
    received_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    storage_key: Mapped[str]


class Posting(Base):
    __tablename__ = "postings"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    company: Mapped[str]
    location: Mapped[str]
    years_min: Mapped[int | None]
    content_hash: Mapped[str] = mapped_column(index=True)
    first_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class PostingSource(Base):
    __tablename__ = "posting_sources"
    __table_args__ = (UniqueConstraint("source", "external_job_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    posting_id: Mapped[int] = mapped_column(ForeignKey("postings.id"))
    source: Mapped[str]
    external_job_id: Mapped[str]
    url: Mapped[str]
    seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class UserPosting(Base):
    __tablename__ = "user_postings"
    __table_args__ = (UniqueConstraint("user_id", "posting_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    posting_id: Mapped[int] = mapped_column(ForeignKey("postings.id"))
    rule_score: Mapped[float]
    llm_score: Mapped[float | None]
    final_score: Mapped[float | None]
    reasons: Mapped[dict] = mapped_column(JSONB, server_default="{}")
    status: Mapped[str | None]
    label: Mapped[str | None]
    label_split: Mapped[str | None]


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    kind: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSONB, server_default="{}")
    duration_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class DeadLetter(Base):
    __tablename__ = "dead_letters"

    id: Mapped[int] = mapped_column(primary_key=True)
    stage: Mapped[str]
    input_ref: Mapped[str]
    error: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
