from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, unique=True, nullable=False)
    title = Column(String, nullable=False)
    sender = Column(String, nullable=False)
    status = Column(String, default="registered")
    created_at = Column(DateTime(timezone=True), default=utc_now)

    resolutions = relationship(
        "Resolution",
        back_populates="document",
        cascade="all, delete-orphan",
    )


class Resolution(Base):
    __tablename__ = "resolutions"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(
        Integer,
        ForeignKey("documents.id"),
        nullable=False,
    )
    text = Column(String, nullable=False)
    responsible = Column(String, nullable=False)

    document = relationship(
        "Document",
        back_populates="resolutions",
    )
