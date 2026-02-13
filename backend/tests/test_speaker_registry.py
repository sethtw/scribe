"""Tests for speaker registry persistence."""

import json
import numpy as np
import pytest

from src.speaker_registry import SpeakerRegistry, SpeakerProfile
from src.clustering import SpeakerCentroid


@pytest.fixture
def registry(tmp_path):
    """Create a registry with temp storage."""
    return SpeakerRegistry(storage_path=str(tmp_path / "registry.json"))


@pytest.fixture
def sample_centroid():
    """Create a sample 192-dim centroid."""
    vec = np.random.randn(192).astype(np.float32)
    vec /= np.linalg.norm(vec)
    return vec.tolist()


class TestSpeakerRegistry:
    def test_register_speaker(self, registry, sample_centroid):
        profile = registry.register_speaker(
            speaker_id="speaker_0",
            centroid=sample_centroid,
            name="DM",
            sample_count=5,
            total_duration=10.0,
        )
        assert profile.speaker_id == "speaker_0"
        assert profile.name == "DM"
        assert profile.sample_count == 5
        assert profile.created_at > 0

    def test_get_profile(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid, name="Alice")
        profile = registry.get_profile("speaker_0")
        assert profile is not None
        assert profile.name == "Alice"

    def test_get_missing_profile(self, registry):
        assert registry.get_profile("nonexistent") is None

    def test_get_all_profiles(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid, name="DM")
        registry.register_speaker("speaker_1", sample_centroid, name="Alice")
        profiles = registry.get_all_profiles()
        assert len(profiles) == 2

    def test_rename_speaker(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid, name="Unknown")
        assert registry.rename_speaker("speaker_0", "Bob")
        assert registry.get_profile("speaker_0").name == "Bob"

    def test_rename_missing_speaker(self, registry):
        assert registry.rename_speaker("nonexistent", "Bob") is False

    def test_delete_speaker(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid)
        assert registry.delete_speaker("speaker_0")
        assert registry.get_profile("speaker_0") is None
        assert registry.speaker_count == 0

    def test_delete_missing_speaker(self, registry):
        assert registry.delete_speaker("nonexistent") is False

    def test_save_and_load_roundtrip(self, tmp_path, sample_centroid):
        path = str(tmp_path / "registry.json")

        # Save
        reg1 = SpeakerRegistry(storage_path=path)
        reg1.register_speaker("speaker_0", sample_centroid, name="DM", sample_count=10, total_duration=30.0)
        reg1.register_speaker("speaker_1", sample_centroid, name="Alice", enrolled=True)
        reg1.save()

        # Load fresh
        reg2 = SpeakerRegistry(storage_path=path)
        assert reg2.speaker_count == 2
        assert reg2.get_profile("speaker_0").name == "DM"
        assert reg2.get_profile("speaker_0").sample_count == 10
        assert reg2.get_profile("speaker_1").name == "Alice"
        assert reg2.get_profile("speaker_1").enrolled is True

    def test_corrupt_file_handled(self, tmp_path):
        path = tmp_path / "registry.json"
        path.write_text("not valid json {{{")

        registry = SpeakerRegistry(storage_path=str(path))
        assert registry.speaker_count == 0

    def test_missing_file_handled(self, tmp_path):
        registry = SpeakerRegistry(storage_path=str(tmp_path / "nonexistent.json"))
        assert registry.speaker_count == 0

    def test_to_centroids(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid, sample_count=5, total_duration=10.0)
        registry.register_speaker("speaker_1", sample_centroid, sample_count=3, total_duration=6.0)

        centroids = registry.to_centroids()
        assert len(centroids) == 2
        assert all(isinstance(c, SpeakerCentroid) for c in centroids)
        assert centroids[0].speaker_id == "speaker_0"
        assert centroids[0].sample_count == 5

        # Centroid vectors should be L2-normalized
        for c in centroids:
            norm = np.linalg.norm(c.centroid)
            assert abs(norm - 1.0) < 1e-5

    def test_to_centroids_skips_invalid(self, registry):
        # Register speaker with empty centroid - should be skipped
        registry.register_speaker("speaker_0", [], sample_count=1)
        centroids = registry.to_centroids()
        assert len(centroids) == 0

    def test_start_session(self, registry, sample_centroid):
        registry.register_speaker("speaker_0", sample_centroid, name="DM")
        centroids = registry.start_session()
        assert len(centroids) == 1
        assert centroids[0].speaker_id == "speaker_0"

    def test_update_from_session(self, registry):
        vec = np.random.randn(192).astype(np.float32)
        vec /= np.linalg.norm(vec)

        centroids = [
            SpeakerCentroid(speaker_id="speaker_0", centroid=vec, sample_count=10, total_duration=20.0),
            SpeakerCentroid(speaker_id="speaker_1", centroid=vec, sample_count=5, total_duration=10.0),
        ]
        names = {"speaker_0": "DM", "speaker_1": "Alice"}

        registry.update_from_session(centroids, speaker_names=names)

        assert registry.speaker_count == 2
        assert registry.get_profile("speaker_0").name == "DM"
        assert registry.get_profile("speaker_1").name == "Alice"

    def test_update_existing_speaker(self, registry, sample_centroid):
        # Create initial profile
        registry.register_speaker("speaker_0", sample_centroid, name="Unknown", sample_count=1)

        # Update with more samples and a name
        new_centroid = np.random.randn(192).astype(np.float32)
        new_centroid /= np.linalg.norm(new_centroid)
        registry.register_speaker("speaker_0", new_centroid.tolist(), name="DM", sample_count=10)

        profile = registry.get_profile("speaker_0")
        assert profile.name == "DM"
        assert profile.sample_count == 10

    def test_speaker_count(self, registry, sample_centroid):
        assert registry.speaker_count == 0
        registry.register_speaker("speaker_0", sample_centroid)
        assert registry.speaker_count == 1
        registry.register_speaker("speaker_1", sample_centroid)
        assert registry.speaker_count == 2
