"""UI Components for Notes Q&A Application."""
from __future__ import annotations

from typing import TYPE_CHECKING

from nicegui import ui

if TYPE_CHECKING:
    from nqa.app.app import AppWorkflow


class UIComponents:
    """Handles all NiceGUI UI component creation and management."""

    def __init__(self, app_workflow: AppWorkflow) -> None:
        """Initialize UI Components.

        Args:
            app_workflow: Reference to the main AppWorkflow instance for callbacks.
        """
        self.app_workflow = app_workflow

    def setup_page_config(self) -> None:
        """Configure NiceGUI page settings."""
        ui.page_title("Notes Q&A")
        ui.add_head_html(
            '<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>📝</text></svg>">'
        )

    def create_header(self) -> None:
        """Create the application header."""
        with ui.header().classes('items-center justify-between'):
            ui.label('📝 Notes Q&A').classes('text-h4 font-bold text-primary')
            ui.label('v0.1.0').classes('text-caption text-grey-6')

        ui.separator()

        with ui.row().classes('w-full items-center justify-center py-4'):
            ui.label(
                'Welcome to Notes Q&A! Upload your documents and get intelligent answers '
                'to your questions about their content.'
            ).classes('text-body1 text-center max-w-2xl')

    def create_file_upload_section(self) -> None:
        """Create the file upload section."""
        ui.label('📁 Upload Your Documents').classes('text-h5 font-semibold mt-6 mb-4')

        with ui.row().classes('w-full gap-6'), \
             ui.column().classes('flex-1 min-w-0') as main_col, \
             ui.column().classes('w-80') as tips_col:

            # Main upload area
            with main_col:
                ui.label(
                    'Please upload your documents below. Supported formats include PDF, '
                    'TXT, DOCX, and MD. You can upload multiple files at once.'
                ).classes('text-body2 mb-4')

                # File upload area
                with ui.card().classes('w-full p-6 border-2 border-dashed border-primary rounded-lg hover:border-secondary transition-colors'), \
                     ui.upload(
                         on_upload=self.app_workflow.handle_file_upload,
                         multiple=True,
                         max_file_size=50 * 1024 * 1024  # 50MB limit
                     ).classes('w-full'), \
                     ui.row().classes('items-center justify-center w-full py-8'):
                    ui.icon('cloud_upload', size='48px').classes('text-primary mr-4')
                    ui.label('Click or drag files here to upload').classes('text-body1 text-grey-7')

                # File list container
                self.app_workflow.file_list_container = ui.column().classes('w-full mt-4')

                # Status messages
                self.app_workflow.status_label = ui.label().classes('w-full mt-2')

            # Tips sidebar
            with tips_col, ui.card().classes('p-4 bg-blue-50 border-l-4 border-blue-400'):
                ui.label('💡 Tips').classes('text-h6 font-semibold text-blue-800 mb-3')

                tips = [
                    'PDF files: Best for documents and reports',
                    'TXT files: Plain text documents',
                    'DOCX files: Microsoft Word documents',
                    'MD files: Markdown formatted text'
                ]

                for tip in tips:
                    ui.label(f'• {tip}').classes('text-body2 text-blue-700 mb-1')

    def create_question_section(self) -> None:
        """Create the question asking section."""
        ui.label('❓ Ask Questions About Your Documents').classes('text-h5 font-semibold mt-8 mb-4')

        with ui.card().classes('w-full p-6'):
            # Question input
            with ui.row().classes('w-full items-end gap-4'):
                self.app_workflow.question_input = ui.input(
                    placeholder='Ask a question about your uploaded documents...'
                ).classes('flex-1').props('outlined')
                ui.button('Ask', icon='send').props('color=primary').on('click', self.app_workflow.handle_question)

            # Answer display area
            self.app_workflow.answer_container = ui.column().classes('w-full mt-4')

            # Initialize with placeholder
            with self.app_workflow.answer_container:
                ui.label('💭 Your answer will appear here...').classes('text-body2 text-grey-6 italic')

    def create_sidebar(self) -> None:
        """Create the sidebar with additional information."""
        with ui.left_drawer().classes('bg-grey-1').style('width: 300px'):
            ui.label('🚀 Getting Started').classes('text-h6 font-semibold mb-4')

            steps = [
                'Upload your documents using the file uploader',
                'Process your files (coming soon!)',
                'Ask questions about your content (coming soon!)',
                'Get answers powered by AI (coming soon!)'
            ]

            for i, step in enumerate(steps, 1):
                with ui.row().classes('items-start mb-3'):
                    ui.badge(str(i)).classes('mr-3 mt-1').props('color=primary')
                    ui.label(step).classes('text-body2 flex-1')

            ui.separator().classes('my-4')

            ui.label('📊 Status').classes('text-h6 font-semibold mb-3')
            ui.label('Current Phase: File Upload').classes('text-body2 text-primary mb-1')
            ui.label('Next Phase: Document Processing').classes('text-body2 text-grey-6 mb-4')

            ui.separator().classes('my-4')

            ui.label('⚙️ Settings').classes('text-h6 font-semibold mb-3')
            ui.button('🔄 Refresh', icon='refresh').classes('w-full').on('click', self.app_workflow.refresh_app)

    def create_footer(self) -> None:
        """Create the application footer."""
        with ui.footer().classes('bg-grey-2 text-center py-4'), \
             ui.row().classes('w-full items-center justify-between'):
            ui.label('Notes Q&A v0.1.0').classes('text-body2')
            ui.label('Built with ❤️ using NiceGUI').classes('text-body2')
            ui.label('🔧 Development Mode').classes('text-body2')

    def add_custom_css(self) -> None:
        """Add custom CSS for better styling."""
        ui.add_head_html('''
            <style>
                .q-page {
                    background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                    min-height: 100vh;
                }
                .q-card {
                    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                }
                .q-uploader {
                    border: 2px dashed #1976d2;
                    border-radius: 8px;
                    transition: all 0.3s ease;
                }
                .q-uploader:hover {
                    border-color: #ff6b6b;
                    background-color: #fff5f5;
                }
            </style>
        ''')

    def create_file_list_display(self) -> None:
        """Create the file list display (called by AppWorkflow)."""
        if not self.app_workflow.file_list_container:
            return

        self.app_workflow.file_list_container.clear()

        if not self.app_workflow.uploaded_files:
            with self.app_workflow.file_list_container:
                ui.label('👆 Please select files to upload').classes('text-body2 text-grey-6 italic')
            return

        with self.app_workflow.file_list_container, \
             ui.expansion('📋 Uploaded Files', icon='folder').classes('w-full').props('default-opened'):
            for i, file in enumerate(self.app_workflow.uploaded_files, 1):
                with ui.row().classes('w-full items-center justify-between p-2 hover:bg-grey-1 rounded'), \
                     ui.row().classes('gap-2'):
                    ui.label(f'{i}. {file["name"]} ({file["size"]:,} bytes)').classes('flex-1')
                    #ui.button(icon='visibility').props('flat round size=sm').tooltip('Preview')
                    ui.button(icon='delete').props('flat round color=red size=sm').tooltip('Remove').on('click', lambda f=file: self.app_workflow.remove_file(f))

    def update_status_display(self, message: str) -> None:
        """Update the status message display."""
        if self.app_workflow.status_label:
            self.app_workflow.status_label.text = message
            self.app_workflow.status_label.classes('text-body2 text-green-600')

    def update_answer_display(self, answer: str, sources: list[dict[str, any]] | None = None) -> None:
        """Update the answer display with LLM response.

        Args:
            answer: The generated answer from the LLM.
            sources: Optional list of source chunks used for the answer.
        """
        if not self.app_workflow.answer_container:
            return

        # Clear the answer container
        self.app_workflow.answer_container.clear()

        with self.app_workflow.answer_container:
            # Answer section
            ui.label('🤖 AI Answer').classes('text-h6 font-semibold text-primary mb-2')

            with ui.card().classes('w-full p-4 bg-green-50 border-l-4 border-green-400'):
                ui.label(answer).classes('text-body1 text-grey-8')

            # Sources section (if provided)
            if sources:
                ui.label('📚 Sources').classes('text-h6 font-semibold text-primary mb-2 mt-4')

                for i, source in enumerate(sources, 1):
                    with ui.card().classes('w-full p-3 bg-blue-50 border-l-4 border-blue-400 mb-2'):
                        with ui.row().classes('items-center justify-between'):
                            ui.label(f'Source {i}').classes('text-body2 font-medium text-blue-800')
                            if 'similarity_score' in source:
                                ui.label(f'Relevance: {source["similarity_score"]:.1%}').classes('text-caption text-blue-600')

                        if 'text' in source:
                            ui.label(source['text'][:200] + '...' if len(source['text']) > 200 else source['text']).classes('text-body2 text-blue-700 mt-1')
