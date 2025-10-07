"""Notes Q&A Database Service."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from nqa.database.connection import DatabaseManager

from datetime import datetime

from nqa.database.models import Chunk, Citation, File


class DatabaseService:
    """Notes Q&A Database Service."""
    def __init__(self, db_manager: DatabaseManager) -> None:
        """Initialize the DatabaseService.

        Args:
            db_manager: The database manager to use.
        """
        self.db_manager = db_manager

    # File Operations
    def create_file(self, session: Session, filename: str, file_path: str, file_size: int, file_type: str) -> int:
        """Creates a new file record in the database.

        Args:
            session: Database session.
            filename: The name of the file.
            file_path: The path of the file.
            file_size: The size of the file.
            file_type: The type of the file.

        Returns:
            int: The generated file_id.
        """
        file_record = File(
            filename=filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file_type,
            upload_date=datetime.now()
        )
        session.add(file_record)
        session.flush()  # Get the file_id
        return file_record.file_id

    def get_file(self, session: Session, file_id: int) -> dict[str, Any] | None:
        """Retrieves file information by ID.

        Args:
            session: Database session.
            file_id: The ID of the file.

        Returns:
            dict[str, Any] | None: File information or None if not found.
        """
        file_record = session.query(File).filter(File.file_id == file_id).first()
        if not file_record:
            return None

        return {
            "file_id": file_record.file_id,
            "filename": file_record.filename,
            "file_path": file_record.file_path,
            "file_size": file_record.file_size,
            "file_type": file_record.file_type,
            "upload_date": file_record.upload_date,
            "chunks_count": len(file_record.chunks)
        }

    def get_all_files(self, session: Session) -> list[dict[str, Any]]:
        """Returns list of all uploaded files with metadata.

        Used for displaying file list in UI.

        Returns:
            list[dict[str, Any]]: List of file information dictionaries.
        """
        files = session.query(File).all()
        return [
            {
                "file_id": file.file_id,
                "filename": file.filename,
                "file_path": file.file_path,
                "file_size": file.file_size,
                "file_type": file.file_type,
                "upload_date": file.upload_date,
                "chunks_count": len(file.chunks)
            }
            for file in files
        ]

    def delete_file(self, session: Session, file_id: int) -> bool:
        """Deletes file record and all associated chunks/citations.

        Args:
            session: Database session.
            file_id: The ID of the file.

        Returns:
            bool: True if deleted successfully, False if file not found.
        """
        file_record = session.query(File).filter(File.file_id == file_id).first()
        if not file_record:
            return False

        # Cascading delete will handle chunks and citations
        session.delete(file_record)
        return True

    # Chunk Operations
    def create_chunk(self, session: Session, file_id: int, chunk_text: str, chunk_index: int,
                    start_char: int, end_char: int) -> int:
        """Creates a new chunk record linked to a file.

        Args:
            session: Database session.
            file_id: The ID of the file.
            chunk_text: The text of the chunk.
            chunk_index: The index of the chunk.
            start_char: The start character of the chunk.
            end_char: The end character of the chunk.

        Returns:
            int: The generated chunk_id.
        """
        chunk_record = Chunk(
            file_id=file_id,
            chunk_text=chunk_text,
            chunk_index=chunk_index,
            start_char=start_char,
            end_char=end_char
        )
        session.add(chunk_record)
        session.flush()  # Get the chunk_id
        return chunk_record.chunk_id

    def get_chunk(self, session: Session, chunk_id: int) -> dict[str, Any] | None:
        """Retrieves chunk information including file metadata.

        Args:
            session: Database session.
            chunk_id: The ID of the chunk.

        Returns:
            dict[str, Any] | None: Chunk information or None if not found.
        """
        chunk_record = session.query(Chunk).filter(Chunk.chunk_id == chunk_id).first()
        if not chunk_record:
            return None

        return {
            "chunk_id": chunk_record.chunk_id,
            "file_id": chunk_record.file_id,
            "chunk_text": chunk_record.chunk_text,
            "chunk_index": chunk_record.chunk_index,
            "start_char": chunk_record.start_char,
            "end_char": chunk_record.end_char,
            "filename": chunk_record.file.filename
        }

    def get_chunks_by_file(self, session: Session, file_id: int) -> list[dict[str, Any]]:
        """Returns all chunks for a specific file.

        Used when deleting files or displaying file contents.

        Args:
            session: Database session.
            file_id: The ID of the file.

        Returns:
            list[dict[str, Any]]: List of chunk information dictionaries.
        """
        chunks = session.query(Chunk).filter(Chunk.file_id == file_id).order_by(Chunk.chunk_index).all()
        return [
            {
                "chunk_id": chunk.chunk_id,
                "file_id": chunk.file_id,
                "chunk_text": chunk.chunk_text,
                "chunk_index": chunk.chunk_index,
                "start_char": chunk.start_char,
                "end_char": chunk.end_char
            }
            for chunk in chunks
        ]

    # Citation Operations (Combined Q&A)
    def create_citation(self, session: Session, chunk_id: int, question: str, answer_text: str,
                       relevance_score: float) -> int:
        """Creates a citation record with question and answer.

        Args:
            session: Database session.
            chunk_id: The ID of the chunk.
            question: The question.
            answer_text: The answer text.
            relevance_score: The relevance score.

        Returns:
            int: The generated citation_id.
        """
        citation_record = Citation(
            chunk_id=chunk_id,
            question=question,
            answer_text=answer_text,
            relevance_score=relevance_score,
            created_at=datetime.now()
        )
        session.add(citation_record)
        session.flush()  # Get the citation_id
        return citation_record.citation_id

    def get_citations_for_question(self, session: Session, question: str) -> list[dict[str, Any]]:
        """Returns all citations for a specific question.

        Args:
            session: Database session.
            question: The question.

        Returns:
            list[dict[str, Any]]: List of citation information dictionaries.
        """
        citations = session.query(Citation).filter(Citation.question == question).order_by(Citation.created_at.desc()).all()
        return [
            {
                "citation_id": citation.citation_id,
                "chunk_id": citation.chunk_id,
                "question": citation.question,
                "answer_text": citation.answer_text,
                "relevance_score": citation.relevance_score,
                "created_at": citation.created_at,
                "filename": citation.chunk.file.filename
            }
            for citation in citations
        ]

    def get_citations_for_chunk(self, session: Session, chunk_id: int) -> list[dict[str, Any]]:
        """Returns all Q&A pairs that cited this chunk.

        Args:
            session: Database session.
            chunk_id: The ID of the chunk.

        Returns:
            list[dict[str, Any]]: List of citation information dictionaries.
        """
        citations = session.query(Citation).filter(Citation.chunk_id == chunk_id).order_by(Citation.created_at.desc()).all()
        return [
            {
                "citation_id": citation.citation_id,
                "chunk_id": citation.chunk_id,
                "question": citation.question,
                "answer_text": citation.answer_text,
                "relevance_score": citation.relevance_score,
                "created_at": citation.created_at
            }
            for citation in citations
        ]

    def get_recent_questions(self, session: Session, limit: int = 10) -> list[dict[str, Any]]:
        """Returns recent questions asked by users.

        Args:
            session: Database session.
            limit: The number of recent questions to return.

        Returns:
            list[dict[str, Any]]: List of recent question information dictionaries.
        """
        citations = session.query(Citation).order_by(Citation.created_at.desc()).limit(limit).all()

        # Group by unique questions to avoid duplicates
        seen_questions = set()
        unique_questions = []

        for citation in citations:
            if citation.question not in seen_questions:
                seen_questions.add(citation.question)
                unique_questions.append({
                    "question": citation.question,
                    "answer_text": citation.answer_text,
                    "created_at": citation.created_at,
                    "filename": citation.chunk.file.filename
                })

                if len(unique_questions) >= limit:
                    break

        return unique_questions
