"""Notes Q&A Database Models."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class File(Base):
    """Stores metadata about uploaded files."""
    __tablename__ = "files"

    file_id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String(255), nullable=False)  # Original filename
    file_path = Column(String(500), nullable=False)  # Path on disk
    file_size = Column(Integer, nullable=False)  # Size in bytes
    file_type = Column(String(50), nullable=False)  # MIME type
    upload_date = Column(DateTime, default=datetime.now)

    # One-to-many: File has many Chunks
    chunks = relationship("Chunk", back_populates="file", cascade="all, delete-orphan")

class Chunk(Base):
    """Stores text chunks extracted from files."""
    __tablename__ = "chunks"

    chunk_id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(Integer, ForeignKey("files.file_id"), nullable=False)
    chunk_text = Column(Text, nullable=False)  # The actual text content
    chunk_index = Column(Integer, nullable=False)  # Order within file
    start_char = Column(Integer, nullable=False)  # Character position in original file
    end_char = Column(Integer, nullable=False)    # End character position

    # Many-to-one: Chunk belongs to File
    file = relationship("File", back_populates="chunks")
    # One-to-many: Chunk can be cited in multiple Citations
    citations = relationship("Citation", back_populates="chunk", cascade="all, delete-orphan")

class Citation(Base):
    """Stores Q&A pairs and links them to chunks that were used."""
    __tablename__ = "citations"

    citation_id = Column(Integer, primary_key=True, autoincrement=True)
    chunk_id = Column(Integer, ForeignKey("chunks.chunk_id"), nullable=False)
    question = Column(Text, nullable=False)  # User's original question
    answer_text = Column(Text, nullable=False)  # AI-generated answer
    relevance_score = Column(Float, nullable=False)  # Similarity score (0.0-1.0)
    created_at = Column(DateTime, default=datetime.now)

    # Many-to-one: Citation belongs to Chunk
    chunk = relationship("Chunk", back_populates="citations")
