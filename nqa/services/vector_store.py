"""Vector Store Service for Notes Q&A Application."""
from __future__ import annotations

from typing import TYPE_CHECKING

import chromadb
from sentence_transformers import SentenceTransformer

if TYPE_CHECKING:
    from nqa.configs.database_config import DatabaseConfig


class ChromaDBService:
    """Handles vector storage and retrieval using ChromaDB."""

    def __init__(self, config: DatabaseConfig) -> None:
        """Initialize the ChromaDB service.

        Args:
            config: Database configuration containing ChromaDB settings.
        """
        self.config = config
        self.chroma_path = config.chroma_path
        self.embedding_model_name = config.embedding_model

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(path=self.chroma_path)

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"description": "Document chunks for Notes Q&A"}
        )

        # Initialize embedding model
        self.embedding_model = SentenceTransformer(self.embedding_model_name)

    def add_chunks(self, file_id: int, chunks: list[dict[str, any]]) -> None:
        """Add chunks to the vector store.

        Args:
            file_id: ID of the file these chunks belong to.
            chunks: List of chunk dictionaries with text, index, start_char, end_char.
        """
        if not chunks:
            return

        # Prepare data for ChromaDB
        chunk_texts = [chunk['text'] for chunk in chunks]
        chunk_ids = [f"file_{file_id}_chunk_{chunk['index']}" for chunk in chunks]

        # Generate embeddings
        embeddings = self.embedding_model.encode(chunk_texts).tolist()

        # Prepare metadata
        metadatas = []
        for chunk in chunks:
            metadatas.append({
                "file_id": file_id,
                "chunk_index": chunk['index'],
                "start_char": chunk['start_char'],
                "end_char": chunk['end_char'],
                "chunk_length": len(chunk['text'])
            })

        # Add to ChromaDB
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=chunk_texts,
            metadatas=metadatas
        )

        print(f"Added {len(chunks)} chunks to ChromaDB for file {file_id}")

    def search_chunks(self, query: str, file_id: int | None = None) -> list[dict[str, any]]:
        """Search for relevant chunks using semantic similarity.

        Args:
            query: Search query text.
            top_k: Number of top results to return.
            file_id: Optional file ID to limit search to specific file.

        Returns:
            List of relevant chunks with metadata and similarity scores.
        """
        top_k = self.config.top_k

        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()[0]

        # Prepare where clause for file filtering
        where_clause = {"file_id": file_id} if file_id else None

        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_clause,
            include=["documents", "metadatas", "distances"]
        )

        # Format results
        search_results = []
        if results['documents'] and results['documents'][0]:
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0], strict=False
            )):
                search_results.append({
                    'text': doc,
                    'file_id': metadata['file_id'],
                    'chunk_index': metadata['chunk_index'],
                    'start_char': metadata['start_char'],
                    'end_char': metadata['end_char'],
                    'similarity_score': 1 - distance,  # Convert distance to similarity
                    'rank': i + 1
                })

        return search_results

    def delete_file_chunks(self, file_id: int) -> None:
        """Delete all chunks for a specific file.

        Args:
            file_id: ID of the file to delete chunks for.
        """
        # Get all chunk IDs for this file
        results = self.collection.get(
            where={"file_id": file_id},
            include=["metadatas"]
        )

        if results['ids']:
            self.collection.delete(ids=results['ids'])
            print(f"Deleted {len(results['ids'])} chunks for file {file_id}")
        else:
            print(f"No chunks found for file {file_id}")

    def get_collection_stats(self) -> dict[str, any]:
        """Get statistics about the collection.

        Returns:
            Dictionary with collection statistics.
        """
        count = self.collection.count()
        return {
            "total_chunks": count,
            "embedding_model": self.embedding_model_name,
            "collection_name": self.collection.name
        }

    def clear_all(self) -> None:
        """Clear all chunks from the collection."""
        # Delete the collection and recreate it
        self.client.delete_collection("documents")
        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"description": "Document chunks for Notes Q&A"}
        )
        print("Cleared all chunks from ChromaDB")
