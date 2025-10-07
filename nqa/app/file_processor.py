"""File Processing Service for Notes Q&A Application."""
from __future__ import annotations

from io import BytesIO

from docx import Document
from pypdf import PdfReader


class FileProcessor:
    """Handles file content processing."""

    def __init__(self) -> None:
        """Initialize the FileProcessor."""
        pass

    def process_file_content(self, file_type: str, content: bytes) -> str:
        """Process the file content and create chunks."""
        if file_type == 'application/pdf':
            return self._process_pdf_file(content)
        elif file_type == 'text/plain':
            return self._process_txt_file(content)
        elif file_type == 'text/markdown':
            return self._process_md_file(content)
        elif file_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            return self._process_docx_file(content)
        else:
            return f"Unsupported file type: {file_type}"

    def _process_pdf_file(self, content: bytes) -> str:
        """Process PDF file content."""
        # Extract text from PDF
        pdf_reader = PdfReader(BytesIO(content))
        text_content = ""

        for page in pdf_reader.pages:
            text_content += page.extract_text() + "\n"

        return text_content

    def _process_txt_file(self, content: bytes) -> str:
        """Process TXT file content."""
        # Decode bytes to text
        text_content = content.decode('utf-8')

        return text_content

    def _process_md_file(self, content: bytes) -> str:
        """Process Markdown file content."""
        # Decode bytes to text
        text_content = content.decode('utf-8')

        return text_content

    def _process_docx_file(self, content: bytes) -> str:
        """Process DOCX file content."""
        # Extract text from DOCX
        doc = Document(BytesIO(content))
        text_content = ""

        for paragraph in doc.paragraphs:
            text_content += paragraph.text + "\n"

        return text_content

    def _clean_text(self, text: str) -> str:
        """Clean extracted text by removing unnecessary characters.

        Args:
            text: Raw extracted text.

        Returns:
            Cleaned text with unnecessary characters removed.
        """
        import re

        # Remove excessive hyphens and dashes
        text = re.sub(r'-{3,}', '', text)  # Remove 3+ consecutive hyphens
        text = re.sub(r'-{2,}', ' ', text)  # Replace 2+ hyphens with space

        # Remove excessive whitespace
        text = re.sub(r'\n{3,}', '\n\n', text)  # Replace 3+ newlines with 2
        text = re.sub(r' {3,}', ' ', text)  # Replace 3+ spaces with 1

        # Remove excessive dots and other punctuation
        text = re.sub(r'\.{3,}', '...', text)  # Replace 3+ dots with ...
        text = re.sub(r'_{3,}', '', text)  # Remove 3+ underscores

        # Remove standalone special characters
        text = re.sub(r'\s+[^\w\s]\s+', ' ', text)  # Remove standalone special chars

        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)  # Replace multiple whitespace with single space
        text = text.strip()

        return text

    def create_chunks(self, text: str, chunk_size: int = 500, overlap: int = 100) -> list[dict[str, any]]:
        """Create overlapping text chunks from content.

        Args:
            text: The text content to chunk.
            chunk_size: Maximum characters per chunk.
            overlap: Number of characters to overlap between chunks.

        Returns:
            List of chunk dictionaries with text, index, start_char, end_char.
        """
        # Clean the text first
        cleaned_text = self._clean_text(text)

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(cleaned_text):
            end = start + chunk_size
            chunk_text = cleaned_text[start:end]

            chunks.append({
                'text': chunk_text.strip(),
                'index': chunk_index,
                'start_char': start,
                'end_char': end
            })

            # Move start position with overlap
            start += chunk_size - overlap
            chunk_index += 1

        return chunks


