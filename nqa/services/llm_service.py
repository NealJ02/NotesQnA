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

        # Load model (use CUDA_VISIBLE_DEVICES env var to control GPU selection)
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if "cuda" in device else torch.float32,
            low_cpu_mem_usage=True  # More efficient loading
        )

        # Move to specific device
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
        # Tokenize the prompt with attention mask
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=self.max_context_length
        )

        # Move inputs to the same device as the model
        inputs = {k: v.to(self.model.device) for k, v in inputs.items()}

        # Clamp temperature to avoid numerical instability
        temperature = max(0.1, min(self.generation_temperature, 2.0))

        # Generate text
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=self.max_new_tokens,
                temperature=temperature,
                do_sample=temperature > 0,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
                top_p=0.9,  # Add nucleus sampling for stability
                repetition_penalty=1.1  # Reduce repetition
            )

        # Decode only the newly generated tokens (excluding the input prompt)
        input_length = inputs['input_ids'].shape[1]
        generated_tokens = outputs[0][input_length:]
        answer = self.tokenizer.decode(generated_tokens, skip_special_tokens=True).strip()

        return answer
