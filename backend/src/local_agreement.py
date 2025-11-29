"""Local Agreement algorithm for streaming transcription stability.

This module implements the Longest Common Prefix (LCP) algorithm to determine
which parts of a transcription are "stable" (agreed upon by multiple hypotheses)
versus "tentative" (may change with more context).

Based on research from: "Turning Whisper into Real-Time Transcription System"
https://aclanthology.org/2023.ijcnlp-demo.3.pdf
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional

logger = logging.getLogger(__name__)


@dataclass
class WordInfo:
    """Information about a single word with timing.

    Attributes:
        word: The word text
        start: Start time in seconds
        end: End time in seconds
    """

    word: str
    start: float
    end: float


@dataclass
class Hypothesis:
    """A transcription hypothesis with word-level timing.

    Attributes:
        text: Full transcription text
        words: List of WordInfo with timing data
        end_time: End timestamp of the hypothesis
    """

    text: str
    words: List[WordInfo]
    end_time: float


class LocalAgreementTracker:
    """Tracks transcription hypotheses and determines stable vs tentative text.

    The Local Agreement algorithm compares consecutive transcription hypotheses
    to find the Longest Common Prefix (LCP). Words that agree across multiple
    hypotheses (configurable via min_hypotheses) are considered "stable" and
    can be committed to the final output.

    A safety margin prevents committing words too close to the end of the
    transcription window, as these are most likely to change with more context.

    Attributes:
        min_hypotheses: Minimum number of matching hypotheses to consider stable
        max_hypotheses: Maximum number of hypotheses to keep in history
        safety_margin_seconds: Don't commit words within this time of the latest end
        hypotheses: List of recent hypotheses
        committed_text: Text that has been committed (won't change)
        committed_end_time: End timestamp of committed text
    """

    def __init__(
        self,
        min_hypotheses: int = 2,
        max_hypotheses: int = 5,
        safety_margin_seconds: float = 1.0,
    ):
        """Initialize the LocalAgreementTracker.

        Args:
            min_hypotheses: Minimum hypotheses required for stability (default: 2)
            max_hypotheses: Maximum hypotheses to keep in history (default: 5)
            safety_margin_seconds: Safety margin in seconds (default: 1.0)
        """
        if min_hypotheses < 1:
            raise ValueError("min_hypotheses must be >= 1")
        if max_hypotheses < min_hypotheses:
            raise ValueError("max_hypotheses must be >= min_hypotheses")

        self.min_hypotheses = min_hypotheses
        self.max_hypotheses = max_hypotheses
        self.safety_margin_seconds = safety_margin_seconds

        self.hypotheses: List[Hypothesis] = []
        self.committed_text: str = ""
        self.committed_end_time: float = 0.0

    def add_hypothesis(
        self,
        text: str,
        words: List[Dict[str, any]],
        end_time: float,
    ) -> None:
        """Add a new transcription hypothesis.

        Args:
            text: Full transcription text
            words: List of word dicts with 'word', 'start', 'end' keys
            end_time: End timestamp of this hypothesis
        """
        # Convert word dicts to WordInfo objects
        word_infos = [
            WordInfo(word=w["word"], start=w["start"], end=w["end"]) for w in words
        ]

        hypothesis = Hypothesis(text=text, words=word_infos, end_time=end_time)
        self.hypotheses.append(hypothesis)

        # Prune old hypotheses if limit exceeded
        if len(self.hypotheses) > self.max_hypotheses:
            self.hypotheses = self.hypotheses[-self.max_hypotheses :]

        logger.debug(
            f"Added hypothesis: '{text[:50]}...' ({len(self.hypotheses)} in history)"
        )

    def get_stable_prefix(self) -> Tuple[str, float]:
        """Get the stable (committed) prefix text and its end time.

        The stable prefix is the longest common prefix across all recent
        hypotheses (up to min_hypotheses), excluding words within the
        safety margin of the latest hypothesis end time.

        Returns:
            Tuple of (stable_text, stable_end_time)
            Returns ("", 0.0) if not enough hypotheses or no stable prefix
        """
        if len(self.hypotheses) < self.min_hypotheses:
            logger.debug(
                f"Not enough hypotheses ({len(self.hypotheses)}/{self.min_hypotheses})"
            )
            return "", 0.0

        # Get the hypotheses to compare (last N where N = min_hypotheses)
        hypotheses_to_compare = self.hypotheses[-self.min_hypotheses :]

        # Find longest common prefix of words
        stable_words = self._find_lcp_words(hypotheses_to_compare)

        if not stable_words:
            return "", 0.0

        # Apply safety margin - don't commit words too close to the end
        latest_end = max(h.end_time for h in hypotheses_to_compare)
        safety_threshold = latest_end - self.safety_margin_seconds

        # Filter words that end before the safety threshold
        safe_words = [w for w in stable_words if w.end <= safety_threshold]

        if not safe_words:
            logger.debug(f"All stable words within safety margin ({safety_threshold}s)")
            return "", 0.0

        # Build stable text from safe words
        stable_text = " ".join(w.word for w in safe_words)
        stable_end = safe_words[-1].end

        logger.debug(f"Stable prefix: '{stable_text}' (ends at {stable_end:.2f}s)")
        return stable_text, stable_end

    def get_tentative_suffix(self) -> str:
        """Get the tentative (uncommitted) text from the latest hypothesis.

        This is the text from the latest hypothesis that is not yet stable.
        It may change as more context arrives.

        Returns:
            Tentative text string (may be empty)
        """
        if not self.hypotheses:
            return ""

        latest = self.hypotheses[-1]

        # Get stable prefix
        stable_text, _ = self.get_stable_prefix()

        if not stable_text:
            # Everything is tentative
            return latest.text

        # Find where stable ends and tentative begins
        # Match by word count since word boundaries may vary in text representation
        stable_word_count = len(stable_text.split())
        tentative_words = latest.words[stable_word_count:]

        if not tentative_words:
            return ""

        return " ".join(w.word for w in tentative_words)

    def commit(self, text: str) -> None:
        """Mark text as committed (finalized).

        Committed text is tracked separately and won't be reconsidered
        for stability in future hypotheses.

        Args:
            text: Text to mark as committed
        """
        self.committed_text = text
        logger.info(f"Committed: '{text}'")

    def reset(self) -> None:
        """Reset all state.

        Clears hypotheses and committed text. Call this when starting
        a new transcription session.
        """
        self.hypotheses = []
        self.committed_text = ""
        self.committed_end_time = 0.0
        logger.info("LocalAgreementTracker reset")

    def _find_lcp_words(self, hypotheses: List[Hypothesis]) -> List[WordInfo]:
        """Find the Longest Common Prefix of words across hypotheses.

        Compares words case-insensitively and returns the common prefix
        from the first hypothesis (preserving original casing).

        Args:
            hypotheses: List of hypotheses to compare

        Returns:
            List of WordInfo representing the common prefix
        """
        if not hypotheses or not all(h.words for h in hypotheses):
            return []

        # Use first hypothesis as reference
        reference = hypotheses[0]
        common_prefix: List[WordInfo] = []

        for i, ref_word in enumerate(reference.words):
            # Check if this word matches in all other hypotheses
            matches = True
            for h in hypotheses[1:]:
                if i >= len(h.words):
                    matches = False
                    break

                # Case-insensitive comparison with whitespace normalization
                ref_normalized = ref_word.word.lower().strip()
                other_normalized = h.words[i].word.lower().strip()

                if ref_normalized != other_normalized:
                    matches = False
                    break

            if matches:
                common_prefix.append(ref_word)
            else:
                # First mismatch ends the common prefix
                break

        return common_prefix
