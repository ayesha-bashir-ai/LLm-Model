"""
Improved Data preparation for Courage Is Calling book
Creates reasoning-based instruction dataset for better chatbot training
"""

import re
import random
from typing import List, Dict
from loguru import logger


class BookDataProcessor:
    def __init__(self, book_path: str, config: dict):
        self.book_path = book_path
        self.config = config
        self.book_name = "Courage Is Calling"
        self.author = "Ryan Holiday"

    def extract_text(self) -> str:
        """Extract text from the book"""
        with open(self.book_path, "r", encoding="utf-8") as f:
            text = f.read()

        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def create_chunks(self, text: str, chunk_size: int = 300, overlap: int = 60) -> List[str]:
        """Create overlapping text chunks"""
        words = text.split()
        chunks = []

        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if len(chunk.split()) > 50:
                chunks.append(chunk)

        logger.info(f"Created {len(chunks)} chunks from {self.book_name}")
        return chunks

    def _make_reasoning_answer(self, sentence: str) -> str:
        """Convert raw sentence into reasoning-style answer"""
        templates = [
            f"This shows that courage is about taking action despite fear. In context: {sentence}",
            f"The idea reflects that courage requires discipline and mindset. It means: {sentence}",
            f"Ryan Holiday explains courage as action over hesitation. Here, it suggests: {sentence}"
        ]
        return random.choice(templates)

    def create_training_examples(self, chunks: List[str]) -> List[Dict]:
        """Create improved instruction dataset"""

        examples = []

        for chunk in chunks[:200]:
            sentences = re.split(r"[.!?]", chunk)
            sentences = [s.strip() for s in sentences if len(s.split()) > 6]

            for sentence in sentences[:2]:
                if not sentence:
                    continue

                instruction_variants = [
                    f"Explain this idea from '{self.book_name}' by {self.author}",
                    "What does courage mean in this context?",
                    "How does this relate to courage?",
                    "Explain the lesson from this text"
                ]

                examples.append({
                    "instruction": random.choice(instruction_variants),
                    "input": sentence[:250],
                    "output": self._make_reasoning_answer(sentence)
                })

        logger.info(f"Created {len(examples)} improved training examples")
        return examples
