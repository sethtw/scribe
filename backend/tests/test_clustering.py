"""Tests for online speaker clustering."""

import numpy as np
import pytest

from src.clustering import OnlineSpeakerClustering, SpeakerCentroid
from src.embedding import SpeakerEmbedding


def _make_embedding(seed: int, duration: float = 2.0) -> SpeakerEmbedding:
    """Create a deterministic test embedding."""
    rng = np.random.RandomState(seed)
    vec = rng.randn(192).astype(np.float32)
    vec /= np.linalg.norm(vec)
    return SpeakerEmbedding(vector=vec, duration=duration, energy=0.1)


def _make_similar_embedding(base: SpeakerEmbedding, noise_scale: float = 0.05) -> SpeakerEmbedding:
    """Create an embedding similar to base with small perturbation."""
    noise = np.random.randn(192).astype(np.float32) * noise_scale
    vec = base.vector + noise
    vec /= np.linalg.norm(vec)
    return SpeakerEmbedding(vector=vec, duration=base.duration, energy=0.1)


class TestOnlineSpeakerClustering:
    def test_first_embedding_creates_speaker(self):
        clustering = OnlineSpeakerClustering()
        emb = _make_embedding(0)
        speaker_id, sim = clustering.assign(emb)
        assert speaker_id == "speaker_0"
        assert sim == 1.0
        assert clustering.speaker_count == 1

    def test_similar_embeddings_cluster_together(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.5)
        base = _make_embedding(0)

        speaker_id_1, _ = clustering.assign(base)
        similar = _make_similar_embedding(base, noise_scale=0.02)
        speaker_id_2, sim = clustering.assign(similar)

        assert speaker_id_1 == speaker_id_2
        assert sim > 0.5
        assert clustering.speaker_count == 1

    def test_different_embeddings_create_new_speaker(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.8)
        emb1 = _make_embedding(0)
        emb2 = _make_embedding(42)  # Different seed = very different embedding

        speaker_id_1, _ = clustering.assign(emb1)
        speaker_id_2, _ = clustering.assign(emb2)

        assert speaker_id_1 != speaker_id_2
        assert clustering.speaker_count == 2

    def test_max_speakers_forces_assignment(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.95, max_speakers=2)

        # Create 2 distinct speakers
        emb1 = _make_embedding(0)
        emb2 = _make_embedding(42)
        clustering.assign(emb1)
        clustering.assign(emb2)
        assert clustering.speaker_count == 2

        # Third distinct speaker should be forced to match
        emb3 = _make_embedding(100)
        speaker_id, sim = clustering.assign(emb3)
        assert clustering.speaker_count == 2  # Still 2, not 3
        assert speaker_id in ("speaker_0", "speaker_1")

    def test_centroid_updates_with_new_samples(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.5)
        base = _make_embedding(0)
        clustering.assign(base)

        centroid_before = clustering.get_centroids()[0].centroid.copy()

        similar = _make_similar_embedding(base, noise_scale=0.02)
        clustering.assign(similar)

        centroid_after = clustering.get_centroids()[0].centroid
        # Centroid should have shifted slightly
        assert not np.array_equal(centroid_before, centroid_after)
        # But still be close to original
        sim = float(centroid_before @ centroid_after)
        assert sim > 0.95

    def test_centroid_remains_normalized(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.5)
        base = _make_embedding(0)
        clustering.assign(base)

        for i in range(10):
            similar = _make_similar_embedding(base, noise_scale=0.05)
            clustering.assign(similar)

        for centroid in clustering.get_centroids():
            norm = np.linalg.norm(centroid.centroid)
            assert abs(norm - 1.0) < 1e-5

    def test_get_set_centroids_roundtrip(self):
        clustering = OnlineSpeakerClustering()
        emb1 = _make_embedding(0)
        emb2 = _make_embedding(42)
        clustering.assign(emb1)
        clustering.assign(emb2)

        centroids = clustering.get_centroids()
        assert len(centroids) == 2

        # Create new clustering and load centroids
        new_clustering = OnlineSpeakerClustering()
        new_clustering.set_centroids(centroids)

        assert new_clustering.speaker_count == 2
        # New speaker should get ID 2
        emb3 = _make_embedding(100)
        speaker_id, _ = new_clustering.assign(emb3)
        if speaker_id not in ("speaker_0", "speaker_1"):
            assert speaker_id == "speaker_2"

    def test_reset_clears_state(self):
        clustering = OnlineSpeakerClustering()
        clustering.assign(_make_embedding(0))
        clustering.assign(_make_embedding(42))
        assert clustering.speaker_count == 2

        clustering.reset()
        assert clustering.speaker_count == 0

        # After reset, first speaker should be speaker_0 again
        speaker_id, _ = clustering.assign(_make_embedding(0))
        assert speaker_id == "speaker_0"

    def test_invalid_threshold_raises(self):
        with pytest.raises(ValueError, match="similarity_threshold"):
            OnlineSpeakerClustering(similarity_threshold=1.5)
        with pytest.raises(ValueError, match="similarity_threshold"):
            OnlineSpeakerClustering(similarity_threshold=0.0)

    def test_invalid_max_speakers_raises(self):
        with pytest.raises(ValueError, match="max_speakers"):
            OnlineSpeakerClustering(max_speakers=1)
        with pytest.raises(ValueError, match="max_speakers"):
            OnlineSpeakerClustering(max_speakers=25)

    def test_duration_weighted_centroid(self):
        clustering = OnlineSpeakerClustering(similarity_threshold=0.3)

        # Short sample
        short_emb = _make_embedding(0, duration=0.5)
        # Very similar but with 10x longer duration - should dominate centroid
        long_vec = short_emb.vector + np.random.randn(192).astype(np.float32) * 0.01
        long_vec /= np.linalg.norm(long_vec)
        long_emb = SpeakerEmbedding(vector=long_vec, duration=5.0, energy=0.1)

        clustering.assign(short_emb, session_time=0.0)
        clustering.assign(long_emb, session_time=1.0)

        centroid = clustering.get_centroids()[0].centroid
        # Centroid should be closer to long_emb due to duration weighting
        sim_short = float(centroid @ short_emb.vector)
        sim_long = float(centroid @ long_emb.vector)
        assert sim_long > sim_short

    def test_session_time_tracking(self):
        clustering = OnlineSpeakerClustering()
        emb = _make_embedding(0)
        clustering.assign(emb, session_time=5.0)

        centroid = clustering.get_centroids()[0]
        assert centroid.last_seen_time == 5.0
        assert centroid.sample_count == 1
        assert centroid.total_duration == emb.duration

    def test_set_centroids_renormalizes(self):
        """Centroids loaded from JSON may have float precision drift."""
        clustering = OnlineSpeakerClustering()

        # Create a centroid with non-unit norm (simulating JSON roundtrip drift)
        vec = np.random.randn(192).astype(np.float32)
        vec = vec / np.linalg.norm(vec) * 1.001  # Slightly off unit
        centroid = SpeakerCentroid(speaker_id="speaker_0", centroid=vec, sample_count=5)
        clustering.set_centroids([centroid])

        loaded = clustering.get_centroids()[0]
        norm = np.linalg.norm(loaded.centroid)
        assert abs(norm - 1.0) < 1e-5
