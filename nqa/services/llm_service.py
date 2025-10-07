"""Local LLM Service for Notes Q&A Application."""
from __future__ import annotations

from typing import TYPE_CHECKING

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

if TYPE_CHECKING:
    from nqa.configs.database_config import DatabaseConfig


class LocalLLMService:
    """Handles local LLM operations using Hugging Face models."""

    def __init__(self, config: DatabaseConfig) -> None:
        """Initialize the LocalLLMService.

        Args:
            config: Database configuration containing LLM settings.
        """
        self.config = config
        self.model_name = config.llm_model_name
        self.max_context_length = config.max_context_length
        self.generation_temperature = config.generation_temperature
        self.max_new_tokens = config.max_new_tokens
        self.device = config.device

        # Initialize model and tokenizer
        self.model, self.tokenizer = self._load_model(self.model_name)

    def generate_answer(self, question: str, context_chunks: list[dict[str, any]]) -> str:
        """Generate an answer using the local LLM.

        Args:
            question: User's question.
            context_chunks: Relevant chunks from ChromaDB search.

        Returns:
            Generated answer string.
        """
        # Format the prompt with context and question
        prompt = self._format_prompt(question, context_chunks)

        # Generate answer using the model
        answer = self._generate_text(prompt)

        return answer

    def _load_model(self, model_name: str) -> tuple[any, any]:
        """Load the Hugging Face model and tokenizer.

        Args:
            model_name: Name of the model to load.

        Returns:
            Tuple of (model, tokenizer).
        """
        # Determine device
        device = ("cuda" if torch.cuda.is_available() else "cpu") if self.device == "auto" else self.device

        # Load tokenizer
        tokenizer = AutoTokenizer.from_pretrained(model_name)

        # Add padding token if it doesn't exist
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token

        # Load model
        device_map = "auto" if device == "cuda" else None
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            device_map=device_map
        )

        # Move to device if not using device_map
        if device != "cuda" or device_map is None:
            model = model.to(device)

        # Set to evaluation mode
        model.eval()

        return model, tokenizer

    def _format_prompt(self, question: str, context_chunks: list[dict[str, any]]) -> str:
        """Format the prompt with context and question.

        Args:
            question: User's question.
            context_chunks: Relevant chunks from search.

        Returns:
            Formatted prompt string.
        """
        # Extract text from context chunks
        context_texts = []
        for chunk in context_chunks:
            context_texts.append(chunk['text'])

        # Join all context texts
        context = "\n\n".join(context_texts)

        # Format the prompt
        prompt = f"""Context: {context}

        Question: {question}

        Answer:"""

        return prompt

    def _generate_text(self, prompt: str) -> str:
        """Generate text using the loaded model.

        Args:
            prompt: Formatted prompt string.

        Returns:
            Generated text from the model.
        """
        # Tokenize the prompt
        inputs = self.tokenizer.encode(prompt, return_tensors="pt")

        # Move inputs to the same device as the model
        inputs = inputs.to(self.model.device)

        # Generate text
        with torch.no_grad():
            outputs = self.model.generate(
                inputs,
                max_new_tokens=self.max_new_tokens,
                temperature=self.generation_temperature,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        # Decode the generated text
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Remove the original prompt from the generated text
        answer = generated_text[len(prompt):].strip()

        return answer
