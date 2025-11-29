"""Tests for PromptManager - recursive prompt engineering with sanitization.

TDD: These tests are written BEFORE implementation.
"""

import pytest
from src.prompt_manager import PromptManager


class TestPromptManagerBasics:
    """Test basic PromptManager operations."""

    def test_empty_manager_returns_base_prompt(self):
        """Empty manager should return only the base prompt."""
        manager = PromptManager()
        prompt = manager.get_prompt(base_prompt="D&D session")
        assert prompt == "D&D session"

    def test_empty_manager_with_no_base_returns_empty(self):
        """Empty manager with no base should return empty string."""
        manager = PromptManager()
        assert manager.get_prompt() == ""

    def test_update_context_accumulates(self):
        """Updating context should accumulate text."""
        manager = PromptManager()
        manager.update_context("Hello world")
        manager.update_context("How are you")

        prompt = manager.get_prompt()
        assert "Hello world" in prompt
        assert "How are you" in prompt


class TestPromptSanitization:
    """Test prompt sanitization rules."""

    def test_removes_music_brackets(self):
        """Should remove [Music] tags."""
        manager = PromptManager()
        manager.update_context("Hello [Music] world")

        prompt = manager.get_prompt()
        assert "[Music]" not in prompt
        assert "Hello" in prompt
        assert "world" in prompt

    def test_removes_applause_brackets(self):
        """Should remove [Applause] tags."""
        manager = PromptManager()
        manager.update_context("Thank you [Applause] everyone")

        prompt = manager.get_prompt()
        assert "[Applause]" not in prompt

    def test_removes_angle_bracket_tags(self):
        """Should remove angle-bracket tags like <Laughing>."""
        manager = PromptManager()
        laughing_tag = "<" + "Laughing" + ">"  # Avoid markdown interpretation
        manager.update_context(f"That was funny {laughing_tag} okay")

        prompt = manager.get_prompt()
        assert laughing_tag not in prompt
        assert "That" in prompt
        assert "was" in prompt
        assert "funny" in prompt
        assert "okay" in prompt

    def test_removes_arbitrary_brackets(self):
        """Should remove all bracketed content."""
        manager = PromptManager()
        manager.update_context("Hello [inaudible] world [background noise] test")

        prompt = manager.get_prompt()
        assert "[inaudible]" not in prompt
        assert "[background noise]" not in prompt
        assert "Hello" in prompt
        assert "world" in prompt
        assert "test" in prompt

    def test_removes_consecutive_duplicate_words(self):
        """Should dedupe consecutive repeated words."""
        manager = PromptManager()
        manager.update_context("The the quick brown fox fox fox")

        prompt = manager.get_prompt()
        # Should have "The quick brown fox" not "The the quick brown fox fox fox"
        # Count occurrences
        assert prompt.lower().count("the") == 1 or "the the" not in prompt.lower()
        assert prompt.lower().count("fox") == 1 or "fox fox" not in prompt.lower()

    def test_normalizes_whitespace(self):
        """Should normalize multiple spaces to single space."""
        manager = PromptManager()
        manager.update_context("Hello    world   today")

        prompt = manager.get_prompt()
        assert "    " not in prompt
        assert "   " not in prompt


class TestTokenLimit:
    """Test token limit enforcement (224 tokens for Whisper)."""

    def test_limits_to_max_tokens(self):
        """Should limit prompt to max_tokens."""
        manager = PromptManager(max_tokens=10)

        # Add a lot of text
        long_text = " ".join([f"word{i}" for i in range(100)])
        manager.update_context(long_text)

        prompt = manager.get_prompt()
        word_count = len(prompt.split())
        assert word_count <= 10

    def test_preserves_recent_context(self):
        """When truncating, should preserve most recent context."""
        manager = PromptManager(max_tokens=5)

        manager.update_context("old old old old old")
        manager.update_context("new new new")

        prompt = manager.get_prompt()
        # Should prefer newer context
        assert "new" in prompt.lower()

    def test_default_limit_is_224(self):
        """Default max_tokens should be 224 (Whisper's limit)."""
        manager = PromptManager()
        assert manager.max_tokens == 224


class TestBasePromptCombination:
    """Test combining base prompt with accumulated context."""

    def test_base_prompt_comes_first(self):
        """Base prompt should come before accumulated context."""
        manager = PromptManager()
        manager.update_context("The dragon attacks")

        prompt = manager.get_prompt(base_prompt="D&D fantasy game:")
        # Base should be at the start
        assert prompt.startswith("D&D fantasy game:")
        assert "dragon attacks" in prompt

    def test_separator_between_base_and_context(self):
        """There should be proper separation between base and context."""
        manager = PromptManager()
        manager.update_context("Hello")

        prompt = manager.get_prompt(base_prompt="Base")
        # Should have space or separator
        assert "BaseHello" not in prompt
        assert "Base" in prompt and "Hello" in prompt

    def test_base_prompt_counts_toward_limit(self):
        """Base prompt should count toward token limit."""
        manager = PromptManager(max_tokens=10)

        base = "One two three four five"  # 5 tokens
        manager.update_context("six seven eight nine ten eleven twelve")  # 7 tokens

        prompt = manager.get_prompt(base_prompt=base)
        word_count = len(prompt.split())
        assert word_count <= 10


class TestReset:
    """Test reset functionality."""

    def test_reset_clears_context(self):
        """Reset should clear accumulated context."""
        manager = PromptManager()
        manager.update_context("Hello world")

        manager.reset()

        assert manager.get_prompt() == ""
        assert manager.get_prompt(base_prompt="Base") == "Base"


class TestEdgeCases:
    """Test edge cases and special scenarios."""

    def test_empty_context_update(self):
        """Empty string update should be handled gracefully."""
        manager = PromptManager()
        manager.update_context("")
        manager.update_context("Hello")

        prompt = manager.get_prompt()
        assert "Hello" in prompt

    def test_whitespace_only_context(self):
        """Whitespace-only update should be handled."""
        manager = PromptManager()
        manager.update_context("   ")
        manager.update_context("Hello")

        prompt = manager.get_prompt()
        assert "Hello" in prompt
        assert prompt.strip() == prompt or prompt.strip() == "Hello"

    def test_punctuation_preserved(self):
        """Punctuation should be preserved."""
        manager = PromptManager()
        manager.update_context("Hello, world! How are you?")

        prompt = manager.get_prompt()
        assert "," in prompt
        assert "!" in prompt
        assert "?" in prompt

    def test_numbers_preserved(self):
        """Numbers should be preserved."""
        manager = PromptManager()
        manager.update_context("Roll 20 for initiative")

        prompt = manager.get_prompt()
        assert "20" in prompt

    def test_dnd_vocabulary(self):
        """D&D vocabulary should be preserved."""
        manager = PromptManager()
        manager.update_context("The Tiefling casts Fireball")

        prompt = manager.get_prompt()
        assert "Tiefling" in prompt
        assert "Fireball" in prompt


class TestGetContext:
    """Test getting accumulated context."""

    def test_get_context_returns_accumulated(self):
        """get_context should return accumulated text."""
        manager = PromptManager()
        manager.update_context("Hello")
        manager.update_context("world")

        context = manager.get_context()
        assert "Hello" in context
        assert "world" in context

    def test_get_context_applies_sanitization(self):
        """get_context should return sanitized text."""
        manager = PromptManager()
        manager.update_context("Hello [Music] world")

        context = manager.get_context()
        assert "[Music]" not in context
