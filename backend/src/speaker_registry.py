"""Speaker registry for cross-session speaker persistence.

Stores speaker profiles (name, centroid, metadata) in a JSON file
so speakers can be recognized across sessions without re-enrollment.
"""

import json
import logging
import os
import tempfile
import time
from dataclasses import dataclass, field, asdict, replace
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from src.clustering import SpeakerCentroid

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SpeakerProfile:
    """Persistent speaker profile.

    Attributes:
        speaker_id: Unique speaker identifier (e.g., "speaker_0")
        name: Human-assigned name (e.g., "DM", "Alice")
        centroid: Embedding centroid as tuple of floats (JSON-serializable, immutable)
        sample_count: Number of audio samples used to build centroid
        total_duration: Total audio duration contributing to centroid
        enrolled: True if speaker was explicitly enrolled (vs auto-detected)
        created_at: Unix timestamp of first detection
        last_seen_at: Unix timestamp of last detection
    """

    speaker_id: str
    name: str = ""
    centroid: tuple = ()
    sample_count: int = 0
    total_duration: float = 0.0
    enrolled: bool = False
    created_at: float = 0.0
    last_seen_at: float = 0.0


class SpeakerRegistry:
    """Cross-session speaker persistence using JSON file storage.

    Stores and retrieves speaker profiles so speakers can be recognized
    across sessions. Integrates with OnlineSpeakerClustering by converting
    between SpeakerProfile (persistent) and SpeakerCentroid (runtime).

    Storage format: JSON at `.cache/speakers/registry.json` (~2KB/speaker).
    """

    def __init__(
        self,
        storage_path: str = ".cache/speakers/registry.json",
        max_speakers: int = 50,
    ):
        """Initialize the speaker registry.

        Args:
            storage_path: Path to the JSON storage file
            max_speakers: Maximum speakers to persist (LRU eviction when exceeded)
        """
        self._storage_path = Path(storage_path)
        self._max_speakers = max(1, max_speakers)
        self._profiles: Dict[str, SpeakerProfile] = {}
        self._load()

    def _load(self) -> None:
        """Load profiles from JSON file."""
        if not self._storage_path.exists():
            logger.info(f"No existing registry at {self._storage_path}")
            return

        try:
            data = json.loads(self._storage_path.read_text())
            for speaker_id, profile_data in data.get("speakers", {}).items():
                self._profiles[speaker_id] = SpeakerProfile(
                    speaker_id=profile_data.get("speaker_id", speaker_id),
                    name=profile_data.get("name", ""),
                    centroid=tuple(profile_data.get("centroid", [])),
                    sample_count=profile_data.get("sample_count", 0),
                    total_duration=profile_data.get("total_duration", 0.0),
                    enrolled=profile_data.get("enrolled", False),
                    created_at=profile_data.get("created_at", 0.0),
                    last_seen_at=profile_data.get("last_seen_at", 0.0),
                )
            logger.info(f"Loaded {len(self._profiles)} speaker profiles from {self._storage_path}")
        except json.JSONDecodeError as e:
            logger.error(f"Corrupt registry file, starting fresh: {e}")
            self._profiles = {}
        except Exception as e:
            logger.error(f"Error loading registry: {e}")
            self._profiles = {}

    def _evict_lru(self) -> None:
        """Evict the least-recently-seen non-enrolled speaker.

        Enrolled speakers are protected from eviction. If all speakers
        are enrolled, evicts the least-recently-seen enrolled speaker.
        """
        if not self._profiles:
            return

        # Prefer evicting non-enrolled speakers
        non_enrolled = {
            sid: p for sid, p in self._profiles.items() if not p.enrolled
        }
        candidates = non_enrolled if non_enrolled else self._profiles

        lru_id = min(candidates, key=lambda sid: candidates[sid].last_seen_at)
        logger.info(f"Evicting LRU speaker {lru_id} (max_speakers={self._max_speakers})")
        del self._profiles[lru_id]

    def save(self) -> None:
        """Save profiles to JSON file (atomic write via temp file + rename)."""
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)

        data = {
            "version": 1,
            "speakers": {
                sid: asdict(profile)
                for sid, profile in self._profiles.items()
            },
        }

        # Atomic write: write to temp file first, then rename
        temp_fd = None
        temp_path = None
        try:
            temp_fd, temp_path = tempfile.mkstemp(
                dir=str(self._storage_path.parent),
                prefix=".registry_",
                suffix=".tmp",
            )
            with os.fdopen(temp_fd, "w") as f:
                temp_fd = None  # os.fdopen takes ownership
                json.dump(data, f, indent=2)

            # Atomic rename (on Windows, need to remove target first)
            if self._storage_path.exists():
                self._storage_path.unlink()
            os.rename(temp_path, str(self._storage_path))
            temp_path = None  # Rename succeeded, no cleanup needed

            logger.info(f"Saved {len(self._profiles)} speaker profiles to {self._storage_path}")
        except Exception as e:
            logger.error(f"Failed to save registry: {e}")
            if temp_path and os.path.exists(temp_path):
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass
            raise
        finally:
            if temp_fd is not None:
                os.close(temp_fd)

    def register_speaker(
        self,
        speaker_id: str,
        centroid: list,
        name: str = "",
        sample_count: int = 1,
        total_duration: float = 0.0,
        enrolled: bool = False,
    ) -> SpeakerProfile:
        """Register or update a speaker profile.

        Args:
            speaker_id: Unique speaker identifier
            centroid: Embedding centroid as list of floats
            name: Human-readable name (optional)
            sample_count: Number of embedding samples
            total_duration: Total audio duration
            enrolled: Whether explicitly enrolled

        Returns:
            The created or updated SpeakerProfile
        """
        now = time.time()
        centroid_tuple = tuple(centroid)

        if speaker_id in self._profiles:
            existing = self._profiles[speaker_id]
            profile = replace(
                existing,
                centroid=centroid_tuple,
                sample_count=sample_count,
                total_duration=total_duration,
                last_seen_at=now,
                name=name if name else existing.name,
                enrolled=existing.enrolled or enrolled,
            )
        else:
            # Evict least-recently-seen non-enrolled speaker if at capacity
            if len(self._profiles) >= self._max_speakers:
                self._evict_lru()
            profile = SpeakerProfile(
                speaker_id=speaker_id,
                name=name or speaker_id,
                centroid=centroid_tuple,
                sample_count=sample_count,
                total_duration=total_duration,
                enrolled=enrolled,
                created_at=now,
                last_seen_at=now,
            )
        self._profiles[speaker_id] = profile
        return profile

    def get_profile(self, speaker_id: str) -> Optional[SpeakerProfile]:
        """Get a speaker profile by ID.

        Args:
            speaker_id: Speaker identifier

        Returns:
            SpeakerProfile or None if not found
        """
        return self._profiles.get(speaker_id)

    def get_all_profiles(self) -> List[SpeakerProfile]:
        """Get all speaker profiles.

        Returns:
            List of all SpeakerProfile objects
        """
        return list(self._profiles.values())

    def rename_speaker(self, speaker_id: str, name: str) -> bool:
        """Rename a speaker.

        Args:
            speaker_id: Speaker identifier
            name: New human-readable name

        Returns:
            True if speaker was found and renamed
        """
        if speaker_id in self._profiles:
            self._profiles[speaker_id] = replace(self._profiles[speaker_id], name=name)
            return True
        return False

    def delete_speaker(self, speaker_id: str) -> bool:
        """Delete a speaker profile.

        Args:
            speaker_id: Speaker identifier

        Returns:
            True if speaker was found and deleted
        """
        if speaker_id in self._profiles:
            del self._profiles[speaker_id]
            return True
        return False

    def to_centroids(self) -> List[SpeakerCentroid]:
        """Convert profiles to SpeakerCentroid objects for clustering.

        Returns:
            List of SpeakerCentroid suitable for OnlineSpeakerClustering.set_centroids()
        """
        centroids = []
        for profile in self._profiles.values():
            if len(profile.centroid) != 192:
                continue

            vec = np.array(list(profile.centroid), dtype=np.float32)
            # Re-normalize to handle float precision drift
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm

            centroids.append(SpeakerCentroid(
                speaker_id=profile.speaker_id,
                centroid=vec,
                sample_count=profile.sample_count,
                total_duration=profile.total_duration,
                last_seen_time=profile.last_seen_at,
            ))

        return centroids

    def start_session(self) -> List[SpeakerCentroid]:
        """Prepare for a new session by returning known speaker centroids.

        Call this at pipeline init to pre-seed the clustering with
        known speakers for immediate recognition.

        Returns:
            List of SpeakerCentroid for pre-seeding clustering
        """
        centroids = self.to_centroids()
        if centroids:
            logger.info(f"Pre-seeding session with {len(centroids)} known speakers")
        return centroids

    def update_from_session(
        self,
        centroids: List[SpeakerCentroid],
        speaker_names: Optional[Dict[str, str]] = None,
    ) -> None:
        """Update registry from session results.

        Call this at session end to persist newly detected speakers
        and updated centroids.

        Args:
            centroids: Current clustering centroids
            speaker_names: Optional mapping of speaker_id -> human name
        """
        for centroid in centroids:
            name = ""
            if speaker_names and centroid.speaker_id in speaker_names:
                name = speaker_names[centroid.speaker_id]

            self.register_speaker(
                speaker_id=centroid.speaker_id,
                centroid=centroid.centroid.tolist(),
                name=name,
                sample_count=centroid.sample_count,
                total_duration=centroid.total_duration,
            )

        self.save()
        logger.info(f"Updated registry with {len(centroids)} speakers from session")

    @property
    def speaker_count(self) -> int:
        """Number of registered speakers."""
        return len(self._profiles)
