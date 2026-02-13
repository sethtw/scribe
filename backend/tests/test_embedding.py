"""Tests for speaker embedding extraction."""

import numpy as np
import pytest
from unittest.mock import MagicMock, patch

from src.embedding import SpeakerEmbedding, SpeakerEmbeddingExtractor, MIN_RMS_ENERGY


class TestSpeakerEmbedding:
    """Tests for SpeakerEmbedding dataclass."""

    def test_valid_embedding(self):
        vec = np.random.randn(192).astype(np.float32)
        vec /= np.linalg.norm(vec)
        emb = SpeakerEmbedding(vector=vec, duration=2.0, energy=0.1)
        assert emb.vector.shape == (192,)
        assert emb.duration == 2.0
        assert emb.energy == 0.1

    def test_wrong_dimension_raises(self):
        vec = np.random.randn(256).astype(np.float32)
        with pytest.raises(ValueError, match="192-dim"):
            SpeakerEmbedding(vector=vec, duration=2.0, energy=0.1)

    def test_zero_duration_raises(self):
        vec = np.random.randn(192).astype(np.float32)
        with pytest.raises(ValueError, match="Duration"):
            SpeakerEmbedding(vector=vec, duration=0, energy=0.1)

    def test_frozen(self):
        vec = np.random.randn(192).astype(np.float32)
        vec /= np.linalg.norm(vec)
        emb = SpeakerEmbedding(vector=vec, duration=2.0, energy=0.1)
        with pytest.raises(AttributeError):
            emb.duration = 3.0


class TestSpeakerEmbeddingExtractor:
    """Tests for SpeakerEmbeddingExtractor with mocked SpeechBrain."""

    @pytest.fixture
    def mock_model(self):
        """Create a mock ECAPA-TDNN model that returns 192-dim embeddings."""
        import torch

        model = MagicMock()
        # Simulate 192-dim embedding output
        fake_embedding = torch.randn(1, 1, 192)
        model.encode_batch.return_value = fake_embedding
        return model

    @pytest.fixture
    def extractor(self, mock_model, tmp_path):
        """Create extractor with mocked model."""
        with patch("src.embedding.SpeakerEmbeddingExtractor._load_model"):
            ext = SpeakerEmbeddingExtractor(device="cpu", cache_dir=str(tmp_path))
            ext._model = mock_model
        return ext

    def test_extract_returns_embedding(self, extractor):
        # 2 seconds of audio at 16kHz
        audio = np.random.randn(32000).astype(np.float32) * 0.1
        result = extractor.extract(audio, sample_rate=16000)

        assert result is not None
        assert result.vector.shape == (192,)
        assert result.duration == pytest.approx(2.0)
        # Should be L2-normalized
        assert np.linalg.norm(result.vector) == pytest.approx(1.0, abs=1e-5)

    def test_extract_too_short_returns_none(self, extractor):
        # 0.5 seconds - below 1.5s minimum
        audio = np.random.randn(8000).astype(np.float32) * 0.1
        result = extractor.extract(audio, sample_rate=16000)
        assert result is None

    def test_extract_silence_returns_none(self, extractor):
        # 2 seconds of near-silence
        audio = np.zeros(32000, dtype=np.float32)
        result = extractor.extract(audio, sample_rate=16000)
        assert result is None

    def test_extract_very_quiet_returns_none(self, extractor):
        # Audio below MIN_RMS_ENERGY threshold
        audio = np.ones(32000, dtype=np.float32) * (MIN_RMS_ENERGY * 0.1)
        result = extractor.extract(audio, sample_rate=16000)
        assert result is None

    def test_extract_no_model_returns_none(self, tmp_path):
        with patch("src.embedding.SpeakerEmbeddingExtractor._load_model"):
            ext = SpeakerEmbeddingExtractor(device="cpu", cache_dir=str(tmp_path))
            ext._model = None
        audio = np.random.randn(32000).astype(np.float32) * 0.1
        result = ext.extract(audio, sample_rate=16000)
        assert result is None

    def test_extract_batch(self, extractor):
        segments = [
            np.random.randn(32000).astype(np.float32) * 0.1,  # 2s - should work
            np.random.randn(8000).astype(np.float32) * 0.1,   # 0.5s - too short
            np.zeros(32000, dtype=np.float32),                  # silence
        ]
        results = extractor.extract_batch(segments, sample_rate=16000)
        assert len(results) == 3
        assert results[0] is not None
        assert results[1] is None
        assert results[2] is None

    def test_is_available(self, extractor):
        assert extractor.is_available is True

    def test_is_not_available_without_model(self, tmp_path):
        with patch("src.embedding.SpeakerEmbeddingExtractor._load_model"):
            ext = SpeakerEmbeddingExtractor(device="cpu", cache_dir=str(tmp_path))
            ext._model = None
        assert ext.is_available is False

    def test_l2_normalization(self, extractor):
        audio = np.random.randn(32000).astype(np.float32) * 0.1
        result = extractor.extract(audio, sample_rate=16000)
        assert result is not None
        # Verify L2 norm is ~1.0
        norm = np.linalg.norm(result.vector)
        assert abs(norm - 1.0) < 1e-5
