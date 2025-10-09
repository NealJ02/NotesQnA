# Notes QnA

An application designed to give answers grounded in user provided notes. Upload notes to the app and ask questions about the notes.
The application will give LLM generated answers grounded in user notes, with citations to where in notes the answer is from.

## Installation

```bash
# create and sync your uv environment
uv sync
```

## Architecture

```
nqa/
├── __init__.py           # Package initialization
├── cli.py                # Main entry point
├── app/                  # Workflow coordination
│   ├── app.py            # Central workflow manager
│   ├── file_processor.py # Notes file processing
│   └── ui_components.py  # UI manager
├── configs/              # Utility functions
│   ├── cli_config.py     # Workflow starter
│   └── database_config.py # Basic Config
├── services/
│   ├── database_service.py # SQL Database Operations
│   ├── llm_service.py      # LLM Operations
│   └── vectore_store.py    # ChromaDB Operations

```

## Command Line Usage
```bash
# run full nqa app
uv run nqa notes-qna
```

