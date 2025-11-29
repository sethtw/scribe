"""Prompt Manager for recursive prompt engineering with Whisper.

This module manages the dynamic prompt context passed to Whisper for
better transcription accuracy. It accumulates committed text and
sanitizes it to create effective prompts.

Key features:
- Accumulates committed transcription as context for next inference
- Sanitizes prompt (removes brackets, dedupes words, limits length)
- Respects Whisper's 224-token prompt limit
"""

import logging
import re
from typing import Optional

logger = logging.getLogger(__name__)


class PromptManager:
    """Manages dynamic prompt context for Whisper transcription.

    Accumulates committed transcription text and combines it with a base
    prompt (e.g., D&D vocabulary) to create effective prompts for Whisper.
    Applies sanitization rules to prevent hallucination patterns.

    Attributes:
        max_tokens: Maximum tokens allowed in prompt (default: 224)
        context_buffer: Accumulated context text
    """

    # Regex patterns for sanitization
    BRACKET_PATTERN = re.compile(r"\[[^\]]*\]")  # [Music], [Applause], etc.
    ANGLE_BRACKET_PATTERN = re.compile(r"<[^>]*>")  # <Laughing>, etc.
    MULTIPLE_SPACES = re.compile(r"\s+")

    def __init__(self, max_tokens: int = 224):
        """Initialize the PromptManager.

        Args:
            max_tokens: Maximum number of tokens (words) in the prompt.
                        Default is 224, which is Whisper's prompt limit.
        """
        self.max_tokens = max_tokens
        self.context_buffer: str = ""

    def update_context(self, text: str) -> None:
        """Add new committed text to the context buffer.

        The text is sanitized and appended to the accumulated context.

        Args:
            text: New text to add to context
        """
        if not text or not text.strip():
            return

        # Sanitize the new text
        sanitized = self._sanitize(text)

        if not sanitized:
            return

        # Append to buffer with space separator
        if self.context_buffer:
            self.context_buffer = f"{self.context_buffer} {sanitized}"
        else:
            self.context_buffer = sanitized

        logger.debug(f"Context updated: '{sanitized[:50]}...'")

    def get_prompt(self, base_prompt: str = "") -> str:
        """Get the full prompt combining base and accumulated context.

        The prompt is constructed as: "{base_prompt} {context}"
        and truncated to max_tokens if necessary (preserving recent context).

        Args:
            base_prompt: Static base prompt (e.g., D&D vocabulary)

        Returns:
            Combined and truncated prompt string
        """
        # Get sanitized context
        context = self.get_context()

        # Combine base and context
        if base_prompt and context:
            full_prompt = f"{base_prompt} {context}"
        elif base_prompt:
            full_prompt = base_prompt
        else:
            full_prompt = context

        # Apply token limit
        return self._truncate_to_tokens(full_prompt)

    def get_context(self) -> str:
        """Get the accumulated context (sanitized).

        Returns:
            Sanitized accumulated context string
        """
        if not self.context_buffer:
            return ""

        # Re-sanitize to catch any accumulated issues
        return self._sanitize(self.context_buffer)

    def reset(self) -> None:
        """Reset the context buffer.

        Call this when starting a new transcription session.
        """
        self.context_buffer = ""
        logger.info("PromptManager reset")

    def _sanitize(self, text: str) -> str:
        """Apply sanitization rules to text.

        Sanitization includes:
        - Remove bracketed content [Music], [Applause], etc.
        - Remove angle-bracketed content <Laughing>, etc.
        - Deduplicate consecutive repeated words
        - Normalize whitespace

        Args:
            text: Text to sanitize

        Returns:
            Sanitized text
        """
        if not text:
            return ""

        # Remove bracketed content
        result = self.BRACKET_PATTERN.sub("", text)
        result = self.ANGLE_BRACKET_PATTERN.sub("", result)

        # Normalize whitespace
        result = self.MULTIPLE_SPACES.sub(" ", result).strip()

        # Deduplicate consecutive words
        result = self._dedupe_consecutive_words(result)

        return result

    def _dedupe_consecutive_words(self, text: str) -> str:
        """Remove consecutive duplicate words.

        Example: "the the quick fox fox fox" -> "the quick fox"

        Args:
            text: Text to deduplicate

        Returns:
            Text with consecutive duplicates removed
        """
        if not text:
            return ""

        words = text.split()
        if len(words) <= 1:
            return text

        deduped = [words[0]]
        for word in words[1:]:
            # Case-insensitive comparison for deduplication
            if word.lower() != deduped[-1].lower():
                deduped.append(word)

        return " ".join(deduped)

    def _truncate_to_tokens(self, text: str) -> str:
        """Truncate text to max_tokens, preserving recent content.

        Truncates from the beginning (removes oldest context) to fit
        within the token limit while preserving the most recent context.

        Args:
            text: Text to truncate

        Returns:
            Truncated text with at most max_tokens words
        """
        if not text:
            return ""

        words = text.split()
        if len(words) <= self.max_tokens:
            return text

        # Keep the most recent tokens (from the end)
        truncated_words = words[-self.max_tokens :]

        logger.debug(
            f"Truncated prompt from {len(words)} to {len(truncated_words)} tokens"
        )

        return " ".join(truncated_words)
