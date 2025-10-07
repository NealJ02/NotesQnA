"""Notes Q&A CLI Configuration."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict

from nqa.app.app import AppWorkflow


class NotesQnaCLIConfig(BaseSettings):
    """Notes Q&A CLI Configuration."""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    def cli_cmd(self) -> None:
        """Run Components of Notes Q&A."""
        # Create and run the NiceGUI app directly
        app = AppWorkflow()
        app.run()
