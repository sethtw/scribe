"""Tests for LocalAgreementTracker - Longest Common Prefix stability detection.

TDD: These tests are written BEFORE implementation.
"""

import pytest
from dataclasses import dataclass
from typing import List, Tuple

# Import will fail until we implement the module
from src.local_agreement import LocalAgreementTracker, Hypothesis


class TestLocalAgreementTrackerBasics:
    """Test basic LocalAgreementTracker operations."""

    def test_empty_tracker_returns_empty_stable(self):
        """Empty tracker should return empty stable text."""
        tracker = LocalAgreementTracker()
        stable_text, stable_end_time = tracker.get_stable_prefix()
        assert stable_text == ""
        assert stable_end_time == 0.0

    def test_empty_tracker_returns_empty_tentative(self):
        """Empty tracker should return empty tentative text."""
        tracker = LocalAgreementTracker()
        assert tracker.get_tentative_suffix() == ""

    def test_single_hypothesis_no_stability(self):
        """Single hypothesis cannot be stable (need 2+ to compare)."""
        tracker = LocalAgreementTracker(min_hypotheses=2)
        tracker.add_hypothesis(
            text="The weather is great",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.5},
                {"word": "is", "start": 0.5, "end": 0.6},
                {"word": "great", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )
        stable_text, _ = tracker.get_stable_prefix()
        assert stable_text == ""
        # All text should be tentative
        assert "The weather is great" in tracker.get_tentative_suffix()


class TestLongestCommonPrefixAlgorithm:
    """Test the core LCP algorithm."""

    def test_identical_hypotheses_full_match(self):
        """Two identical hypotheses should match fully (minus safety margin)."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        # First hypothesis
        tracker.add_hypothesis(
            text="Hello world today",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
                {"word": "today", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        # Second identical hypothesis
        tracker.add_hypothesis(
            text="Hello world today",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
                {"word": "today", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        stable_text, _ = tracker.get_stable_prefix()
        assert stable_text == "Hello world today"

    def test_partial_match_returns_common_prefix(self):
        """Different endings should return only the common prefix."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        # First hypothesis
        tracker.add_hypothesis(
            text="The sea is blue",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "sea", "start": 0.2, "end": 0.5},
                {"word": "is", "start": 0.5, "end": 0.6},
                {"word": "blue", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        # Second hypothesis - "sea" corrected to "see", rest different
        tracker.add_hypothesis(
            text="The see what happens",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "see", "start": 0.2, "end": 0.5},
                {"word": "what", "start": 0.5, "end": 0.7},
                {"word": "happens", "start": 0.7, "end": 1.2},
            ],
            end_time=1.2,
        )

        stable_text, _ = tracker.get_stable_prefix()
        # Only "The" matches
        assert stable_text == "The"

    def test_no_common_prefix(self):
        """Completely different hypotheses should return empty stable."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="Hello world",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        tracker.add_hypothesis(
            text="Goodbye friend",
            words=[
                {"word": "Goodbye", "start": 0.0, "end": 0.4},
                {"word": "friend", "start": 0.4, "end": 0.8},
            ],
            end_time=0.8,
        )

        stable_text, _ = tracker.get_stable_prefix()
        assert stable_text == ""


class TestSafetyMargin:
    """Test the safety margin that prevents committing edge words."""

    def test_safety_margin_withholds_recent_words(self):
        """Words within safety margin should not be committed even if matching."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=1.0)

        # Hypothesis 1: "Hello world today" ends at 1.5s
        tracker.add_hypothesis(
            text="Hello world today",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
                {"word": "today", "start": 0.6, "end": 1.5},
            ],
            end_time=1.5,
        )

        # Hypothesis 2: identical
        tracker.add_hypothesis(
            text="Hello world today",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
                {"word": "today", "start": 0.6, "end": 1.5},
            ],
            end_time=1.5,
        )

        stable_text, stable_end = tracker.get_stable_prefix()
        # "today" ends at 1.5s, with 1.0s margin, we shouldn't commit anything after 0.5s
        # So only "Hello" should be stable (ends at 0.3s < 0.5s threshold)
        assert stable_text == "Hello"
        assert stable_end <= 0.5

    def test_zero_safety_margin_commits_all(self):
        """With zero safety margin, all matching words should be committed."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="One two three",
            words=[
                {"word": "One", "start": 0.0, "end": 0.3},
                {"word": "two", "start": 0.3, "end": 0.6},
                {"word": "three", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        tracker.add_hypothesis(
            text="One two three",
            words=[
                {"word": "One", "start": 0.0, "end": 0.3},
                {"word": "two", "start": 0.3, "end": 0.6},
                {"word": "three", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        stable_text, _ = tracker.get_stable_prefix()
        assert stable_text == "One two three"


class TestTentativeText:
    """Test tentative (uncommitted) text extraction."""

    def test_tentative_excludes_stable(self):
        """Tentative text should not include stable prefix."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="The weather is nice",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.5},
                {"word": "is", "start": 0.5, "end": 0.6},
                {"word": "nice", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        tracker.add_hypothesis(
            text="The weather is great today",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.5},
                {"word": "is", "start": 0.5, "end": 0.6},
                {"word": "great", "start": 0.6, "end": 0.9},
                {"word": "today", "start": 0.9, "end": 1.2},
            ],
            end_time=1.2,
        )

        stable_text, _ = tracker.get_stable_prefix()
        tentative = tracker.get_tentative_suffix()

        # "The weather is" should be stable (common prefix)
        assert stable_text == "The weather is"
        # Tentative should be from the LATEST hypothesis, after stable
        assert "The weather is" not in tentative
        assert "great today" in tentative


class TestHypothesisHistory:
    """Test hypothesis history management."""

    def test_max_hypotheses_limit(self):
        """Old hypotheses should be pruned when limit exceeded."""
        tracker = LocalAgreementTracker(min_hypotheses=2, max_hypotheses=3)

        for i in range(5):
            tracker.add_hypothesis(
                text=f"Word {i}",
                words=[{"word": "Word", "start": 0.0, "end": 0.3}, {"word": str(i), "start": 0.3, "end": 0.5}],
                end_time=0.5,
            )

        # Should only keep last 3
        assert len(tracker.hypotheses) == 3

    def test_commit_clears_committed_words(self):
        """After committing stable text, committed words should be tracked."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="Hello world",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        tracker.add_hypothesis(
            text="Hello world today",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
                {"word": "today", "start": 0.6, "end": 1.0},
            ],
            end_time=1.0,
        )

        # Commit the stable prefix
        stable, _ = tracker.get_stable_prefix()
        tracker.commit(stable)

        # After commit, "Hello world" should be tracked as committed
        assert tracker.committed_text == "Hello world"


class TestEdgeCases:
    """Test edge cases and error handling."""

    def test_empty_text_hypothesis(self):
        """Empty hypothesis should be handled gracefully."""
        tracker = LocalAgreementTracker()
        tracker.add_hypothesis(text="", words=[], end_time=0.0)
        assert tracker.get_stable_prefix() == ("", 0.0)

    def test_whitespace_normalization(self):
        """Whitespace differences should not affect matching."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="Hello  world",  # double space
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        tracker.add_hypothesis(
            text="Hello world",  # single space
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        stable, _ = tracker.get_stable_prefix()
        # Should still match based on words, not raw text
        assert "Hello" in stable
        assert "world" in stable

    def test_case_sensitivity(self):
        """Case differences should not prevent matching."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="Hello World",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.3},
                {"word": "World", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        tracker.add_hypothesis(
            text="hello world",
            words=[
                {"word": "hello", "start": 0.0, "end": 0.3},
                {"word": "world", "start": 0.3, "end": 0.6},
            ],
            end_time=0.6,
        )

        stable, _ = tracker.get_stable_prefix()
        # Should match case-insensitively
        assert len(stable) > 0

    def test_reset_clears_all_state(self):
        """Reset should clear hypotheses and committed text."""
        tracker = LocalAgreementTracker()

        tracker.add_hypothesis(
            text="Hello",
            words=[{"word": "Hello", "start": 0.0, "end": 0.3}],
            end_time=0.3,
        )
        tracker.committed_text = "Previous"

        tracker.reset()

        assert len(tracker.hypotheses) == 0
        assert tracker.committed_text == ""
        assert tracker.get_stable_prefix() == ("", 0.0)


class TestWordTimingIntegration:
    """Test integration with word-level timestamps."""

    def test_stable_end_time_from_word_timing(self):
        """Stable end time should be based on word timestamps."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.0)

        tracker.add_hypothesis(
            text="Hello world",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.35},
                {"word": "world", "start": 0.4, "end": 0.7},
            ],
            end_time=0.7,
        )

        tracker.add_hypothesis(
            text="Hello world",
            words=[
                {"word": "Hello", "start": 0.0, "end": 0.35},
                {"word": "world", "start": 0.4, "end": 0.7},
            ],
            end_time=0.7,
        )

        _, stable_end = tracker.get_stable_prefix()
        # Should end at the end of "world" = 0.7
        assert abs(stable_end - 0.7) < 0.01

    def test_progressive_stabilization(self):
        """Words should progressively become stable as more hypotheses agree."""
        tracker = LocalAgreementTracker(min_hypotheses=2, safety_margin_seconds=0.5)

        # First window: "The weather"
        tracker.add_hypothesis(
            text="The weather",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.6},
            ],
            end_time=0.6,
        )

        # No stability yet (only 1 hypothesis)
        stable1, _ = tracker.get_stable_prefix()
        assert stable1 == ""

        # Second window: "The weather is nice"
        tracker.add_hypothesis(
            text="The weather is nice",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.6},
                {"word": "is", "start": 0.6, "end": 0.8},
                {"word": "nice", "start": 0.8, "end": 1.2},
            ],
            end_time=1.2,
        )

        # Now "The" should be stable (matches in both, outside safety margin)
        stable2, _ = tracker.get_stable_prefix()
        assert "The" in stable2

        # Third window: "The weather is nice today"
        tracker.add_hypothesis(
            text="The weather is nice today",
            words=[
                {"word": "The", "start": 0.0, "end": 0.2},
                {"word": "weather", "start": 0.2, "end": 0.6},
                {"word": "is", "start": 0.6, "end": 0.8},
                {"word": "nice", "start": 0.8, "end": 1.2},
                {"word": "today", "start": 1.2, "end": 1.6},
            ],
            end_time=1.6,
        )

        # More words should now be stable
        stable3, _ = tracker.get_stable_prefix()
        assert "The weather" in stable3
