"""Notes Q&A Database Configuration."""
from __future__ import annotations


class DatabaseConfig:
    """Notes Q&A Database Configuration."""
    def __init__(self) -> None:
        """Initialize the DatabaseConfig."""
        self.sqlite_path = "notes_qa.db"
        self.chroma_path = "./chroma_db"
        self.embedding_model = "all-MiniLM-L6-v2"
        self.llm_model_name = "Qwen/Qwen3-4B-Instruct-2507"
        self.max_context_length = 1024
        self.generation_temperature = 1
        self.max_new_tokens = 300
        self.device = "auto"
        self.top_k = 3

    def get_database_url(self) -> str:
        """Get the database URL."""
        return f"sqlite:///{self.sqlite_path}"
