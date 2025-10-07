"""Notes Q&A NiceGUI Application."""
from __future__ import annotations

from typing import TYPE_CHECKING

from nicegui import ui

from nqa.app.file_processor import FileProcessor
from nqa.app.ui_components import UIComponents
from nqa.configs.database_config import DatabaseConfig
from nqa.database.connection import DatabaseManager
from nqa.services.llm_service import LocalLLMService
from nqa.services.vector_store import ChromaDBService

if TYPE_CHECKING:
    from sqlalchemy.orm import Session


class AppWorkflow:
    """Notes Q&A Application Business Logic."""

    def __init__(self) -> None:
        """Initialize the AppWorkflow."""
        # Business logic state
        self.uploaded_files: list[dict[str, any]] = []
        self.file_list_container = None
        self.status_label = None

        # Initialize database
        self._initialize_database()

        # Initialize file processor
        self.file_processor = FileProcessor()

        # Initialize UI components
        self.ui = UIComponents(self)

    def _initialize_database(self) -> None:
        """Initialize database connection and services."""
        config = DatabaseConfig()
        self.db_manager = DatabaseManager(config.get_database_url())
        self.db_manager.create_tables()
        self.db_service = self.db_manager.get_service()

        # Initialize ChromaDB service
        self.vector_service = ChromaDBService(config)

        # Initialize LLM service
        self.llm_service = LocalLLMService(config)

    def handle_file_upload(self, e: any) -> None:
        """Handle file upload events."""
        # Get database session
        session = self.db_manager.get_session()

        try:
            # Read the file content
            content = e.content.read() if e.content else b''

            # e is a single UploadEventArguments object, not a list
            file_info = {
                'name': e.name,
                'size': len(content),  # Calculate size from content
                'type': e.type,
                'content': content
            }

            # Save to database
            file_id = self._save_file_to_database(session, file_info)
            file_info['file_id'] = file_id

            # Add to uploaded files list
            self.uploaded_files.append(file_info)

            # Commit all changes
            session.commit()
            self.update_file_list()
            self.update_status(f"✅ File '{e.name}' uploaded successfully!")

        except Exception as e:
            # Rollback on error
            session.rollback()
            self.update_status(f"❌ Error uploading files: {e}")

        finally:
            # Always close session
            session.close()

    def _save_file_to_database(self, session: Session, file_info: dict[str, any]) -> int:
        """Save file information to database.

        Args:
            session: Database session.
            file_info: File information dictionary.

        Returns:
            int: The generated file_id.
        """
        # Create file record in database
        file_id = self.db_service.create_file(
            session=session,
            filename=file_info['name'],
            file_path=f"uploads/{file_info['name']}",  # You might want to save the actual file
            file_size=file_info['size'],
            file_type=file_info['type']
        )

        # Process file content and create chunks
        try:
            extracted_text = self.file_processor.process_file_content(
                file_type=file_info['type'],
                content=file_info['content']
            )
            print(f"File processed: {len(extracted_text)} characters extracted")
        except Exception as e:
            print(f"Error processing file: {e}")
            extracted_text = ""
        # Save chunks to database
        if extracted_text:
            self.save_chunks_to_database(session, file_id, extracted_text)

        return file_id

    def save_chunks_to_database(self, session: Session, file_id: int, extracted_text: str) -> None:
        """Save chunks to database."""
        # Create chunks from extracted text
        chunks = self.file_processor.create_chunks(extracted_text)

        # Save each chunk to SQLite database
        for chunk in chunks:
            self.db_service.create_chunk(
                session=session,
                file_id=file_id,
                chunk_text=chunk['text'],
                chunk_index=chunk['index'],
                start_char=chunk['start_char'],
                end_char=chunk['end_char']
            )

        # Save chunks to ChromaDB
        self.vector_service.add_chunks(file_id, chunks)

    def handle_question(self) -> None:
        """Handle question asking."""
        if not hasattr(self, 'question_input') or not self.question_input.value:
            self.update_status("❌ Please enter a question")
            return

        question = self.question_input.value
        print(f"User asked: {question}")

        # Search for relevant chunks using ChromaDB
        try:
            search_results = self.vector_service.search_chunks(question, top_k=1)
            print(f"Found {len(search_results)} relevant chunks:")
            for i, result in enumerate(search_results, 1):
                print(f"  {i}. File {result['file_id']}, Chunk {result['chunk_index']} (Score: {result['similarity_score']:.3f})")
                print(f"     Text: {result['text'][:100]}...")

            # Generate answer using LLM if chunks found
            if search_results:
                try:
                    answer = self.llm_service.generate_answer(question, search_results)
                    print(f"Generated answer: {answer}")

                    # Display answer in UI
                    self.ui.update_answer_display(answer, search_results)

                except Exception as e:
                    print(f"Error generating answer: {e}")
                    # Show error in UI
                    self.ui.update_answer_display(f"Error generating answer: {e}")
            else:
                print("No relevant chunks found for question")
                # Show no results message in UI
                self.ui.update_answer_display("No relevant information found in your documents for this question.")

        except Exception as e:
            print(f"Error searching ChromaDB: {e}")

        # Clear the input
        self.question_input.value = ""

        # Update status
        self.update_status(f"✅ Question received: '{question}'")

    def update_file_list(self) -> None:
        """Update the file list display."""
        self.ui.create_file_list_display()

    def remove_file(self, file_to_remove: dict[str, any]) -> None:
        """Remove a file from the uploaded files list."""
        # Get database session
        session = self.db_manager.get_session()

        try:
            # Delete from database if it has a file_id
            if 'file_id' in file_to_remove:
                success = self.db_service.delete_file(session=session, file_id=file_to_remove['file_id'])
                if not success:
                    self.update_status("❌ Error deleting file from database")
                    return

                # Delete from ChromaDB
                self.vector_service.delete_file_chunks(file_to_remove['file_id'])

            # Remove from UI list
            self.uploaded_files = [f for f in self.uploaded_files if f != file_to_remove]

            # Commit changes
            session.commit()
            self.update_file_list()
            self.update_status(f"🗑️ File removed. {len(self.uploaded_files)} file(s) remaining.")

        except Exception as e:
            session.rollback()
            self.update_status(f"❌ Error removing file: {e}")

        finally:
            session.close()

    def update_status(self, message: str) -> None:
        """Update the status message."""
        self.ui.update_status_display(message)

    def refresh_app(self) -> None:
        """Refresh the application."""
        ui.navigate.to('/')

    def run(self) -> None:
        """Run the main application workflow."""
        # Configure page
        self.ui.setup_page_config()

        # Create the main application layout
        self.ui.create_header()
        self.ui.create_sidebar()
        self.ui.create_file_upload_section()
        self.ui.create_question_section()
        self.ui.create_footer()

        # Add custom CSS for better styling
        self.ui.add_custom_css()

        # Start the NiceGUI server
        ui.run(
            port=8080,
            title='Notes Q&A',
            favicon='📝',
            show=True,
            reload=False
        )

