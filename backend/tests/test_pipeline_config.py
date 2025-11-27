"""Tests for PipelineConfig dataclass.

TDD: Write tests first, then implement PipelineConfig.
"""

import pytest
from src.types import PipelineConfig


class TestPipelineConfigDefaults:
    """Test that PipelineConfig has correct default values."""

    def test_default_vad_threshold(self):
        """VAD threshold should default to 0.5."""
        config = PipelineConfig()
        assert config.vad_threshold == 0.5

    def test_default_min_speech_duration_ms(self):
        """Minimum speech duration should default to 250ms."""
        config = PipelineConfig()
        assert config.min_speech_duration_ms == 250

    def test_default_min_silence_duration_ms(self):
        """Minimum silence duration should default to 200ms."""
        config = PipelineConfig()
        assert config.min_silence_duration_ms == 200

    def test_default_min_silence_to_segment(self):
        """Min silence to segment should default to 0.3s."""
        config = PipelineConfig()
        assert config.min_silence_to_segment == 0.3

    def test_default_min_speech_duration(self):
        """Min speech duration should default to 0.5s."""
        config = PipelineConfig()
        assert config.min_speech_duration == 0.5

    def test_default_max_segment_duration(self):
        """Max segment duration should default to 5.0s."""
        config = PipelineConfig()
        assert config.max_segment_duration == 5.0

    def test_default_inactivity_timeout(self):
        """Inactivity timeout should default to 3.0s."""
        config = PipelineConfig()
        assert config.inactivity_timeout == 3.0

    def test_default_interim_interval(self):
        """Interim interval should default to 1.5s."""
        config = PipelineConfig()
        assert config.interim_interval == 1.5

    def test_default_max_interim_duration(self):
        """Max interim duration should default to 3.0s."""
        config = PipelineConfig()
        assert config.max_interim_duration == 3.0

    def test_default_max_buffer_seconds(self):
        """Max buffer seconds should default to 30."""
        config = PipelineConfig()
        assert config.max_buffer_seconds == 30

    def test_default_overlap_threshold(self):
        """Overlap threshold should default to 0.3."""
        config = PipelineConfig()
        assert config.overlap_threshold == 0.3


class TestPipelineConfigValidation:
    """Test that PipelineConfig validates values correctly."""

    def test_vad_threshold_too_low(self):
        """VAD threshold below 0.0 should raise ValueError."""
        with pytest.raises(ValueError, match="vad_threshold"):
            PipelineConfig(vad_threshold=-0.1)

    def test_vad_threshold_too_high(self):
        """VAD threshold above 1.0 should raise ValueError."""
        with pytest.raises(ValueError, match="vad_threshold"):
            PipelineConfig(vad_threshold=1.1)

    def test_vad_threshold_boundary_low(self):
        """VAD threshold of 0.0 should be valid."""
        config = PipelineConfig(vad_threshold=0.0)
        assert config.vad_threshold == 0.0

    def test_vad_threshold_boundary_high(self):
        """VAD threshold of 1.0 should be valid."""
        config = PipelineConfig(vad_threshold=1.0)
        assert config.vad_threshold == 1.0

    def test_min_speech_duration_ms_too_low(self):
        """Min speech duration ms below 50 should raise ValueError."""
        with pytest.raises(ValueError, match="min_speech_duration_ms"):
            PipelineConfig(min_speech_duration_ms=49)

    def test_min_speech_duration_ms_too_high(self):
        """Min speech duration ms above 1000 should raise ValueError."""
        with pytest.raises(ValueError, match="min_speech_duration_ms"):
            PipelineConfig(min_speech_duration_ms=1001)

    def test_min_silence_duration_ms_too_low(self):
        """Min silence duration ms below 50 should raise ValueError."""
        with pytest.raises(ValueError, match="min_silence_duration_ms"):
            PipelineConfig(min_silence_duration_ms=49)

    def test_min_silence_duration_ms_too_high(self):
        """Min silence duration ms above 500 should raise ValueError."""
        with pytest.raises(ValueError, match="min_silence_duration_ms"):
            PipelineConfig(min_silence_duration_ms=501)

    def test_min_silence_to_segment_too_low(self):
        """Min silence to segment below 0.1 should raise ValueError."""
        with pytest.raises(ValueError, match="min_silence_to_segment"):
            PipelineConfig(min_silence_to_segment=0.09)

    def test_min_silence_to_segment_too_high(self):
        """Min silence to segment above 2.0 should raise ValueError."""
        with pytest.raises(ValueError, match="min_silence_to_segment"):
            PipelineConfig(min_silence_to_segment=2.1)

    def test_min_speech_duration_too_low(self):
        """Min speech duration below 0.1 should raise ValueError."""
        with pytest.raises(ValueError, match="min_speech_duration"):
            PipelineConfig(min_speech_duration=0.09)

    def test_min_speech_duration_too_high(self):
        """Min speech duration above 3.0 should raise ValueError."""
        with pytest.raises(ValueError, match="min_speech_duration"):
            PipelineConfig(min_speech_duration=3.1)

    def test_max_segment_duration_too_low(self):
        """Max segment duration below 2.0 should raise ValueError."""
        with pytest.raises(ValueError, match="max_segment_duration"):
            PipelineConfig(max_segment_duration=1.9)

    def test_max_segment_duration_too_high(self):
        """Max segment duration above 30.0 should raise ValueError."""
        with pytest.raises(ValueError, match="max_segment_duration"):
            PipelineConfig(max_segment_duration=30.1)

    def test_inactivity_timeout_too_low(self):
        """Inactivity timeout below 1.0 should raise ValueError."""
        with pytest.raises(ValueError, match="inactivity_timeout"):
            PipelineConfig(inactivity_timeout=0.9)

    def test_inactivity_timeout_too_high(self):
        """Inactivity timeout above 10.0 should raise ValueError."""
        with pytest.raises(ValueError, match="inactivity_timeout"):
            PipelineConfig(inactivity_timeout=10.1)

    def test_interim_interval_too_low(self):
        """Interim interval below 0.5 should raise ValueError."""
        with pytest.raises(ValueError, match="interim_interval"):
            PipelineConfig(interim_interval=0.4)

    def test_interim_interval_too_high(self):
        """Interim interval above 5.0 should raise ValueError."""
        with pytest.raises(ValueError, match="interim_interval"):
            PipelineConfig(interim_interval=5.1)

    def test_max_interim_duration_too_low(self):
        """Max interim duration below 1.0 should raise ValueError."""
        with pytest.raises(ValueError, match="max_interim_duration"):
            PipelineConfig(max_interim_duration=0.9)

    def test_max_interim_duration_too_high(self):
        """Max interim duration above 10.0 should raise ValueError."""
        with pytest.raises(ValueError, match="max_interim_duration"):
            PipelineConfig(max_interim_duration=10.1)

    def test_max_buffer_seconds_too_low(self):
        """Max buffer seconds below 10 should raise ValueError."""
        with pytest.raises(ValueError, match="max_buffer_seconds"):
            PipelineConfig(max_buffer_seconds=9)

    def test_max_buffer_seconds_too_high(self):
        """Max buffer seconds above 60 should raise ValueError."""
        with pytest.raises(ValueError, match="max_buffer_seconds"):
            PipelineConfig(max_buffer_seconds=61)

    def test_overlap_threshold_too_low(self):
        """Overlap threshold below 0.1 should raise ValueError."""
        with pytest.raises(ValueError, match="overlap_threshold"):
            PipelineConfig(overlap_threshold=0.09)

    def test_overlap_threshold_too_high(self):
        """Overlap threshold above 0.9 should raise ValueError."""
        with pytest.raises(ValueError, match="overlap_threshold"):
            PipelineConfig(overlap_threshold=0.91)


class TestPipelineConfigSerialization:
    """Test PipelineConfig serialization and deserialization."""

    def test_to_dict(self):
        """to_dict should return all config values."""
        config = PipelineConfig(vad_threshold=0.6, interim_interval=2.0)
        d = config.to_dict()

        assert d["vad_threshold"] == 0.6
        assert d["interim_interval"] == 2.0
        # Check all keys present
        assert "min_speech_duration_ms" in d
        assert "min_silence_duration_ms" in d
        assert "min_silence_to_segment" in d
        assert "min_speech_duration" in d
        assert "max_segment_duration" in d
        assert "inactivity_timeout" in d
        assert "max_interim_duration" in d
        assert "max_buffer_seconds" in d
        assert "overlap_threshold" in d

    def test_from_dict_full(self):
        """from_dict should create PipelineConfig from complete dict."""
        d = {
            "vad_threshold": 0.7,
            "min_speech_duration_ms": 300,
            "min_silence_duration_ms": 150,
            "min_silence_to_segment": 0.5,
            "min_speech_duration": 0.8,
            "max_segment_duration": 10.0,
            "inactivity_timeout": 5.0,
            "interim_interval": 2.0,
            "max_interim_duration": 5.0,
            "max_buffer_seconds": 45,
            "overlap_threshold": 0.5,
        }
        config = PipelineConfig.from_dict(d)

        assert config.vad_threshold == 0.7
        assert config.min_speech_duration_ms == 300
        assert config.min_silence_duration_ms == 150
        assert config.min_silence_to_segment == 0.5
        assert config.min_speech_duration == 0.8
        assert config.max_segment_duration == 10.0
        assert config.inactivity_timeout == 5.0
        assert config.interim_interval == 2.0
        assert config.max_interim_duration == 5.0
        assert config.max_buffer_seconds == 45
        assert config.overlap_threshold == 0.5

    def test_from_dict_partial(self):
        """from_dict with partial dict should use defaults for missing keys."""
        d = {"vad_threshold": 0.8}
        config = PipelineConfig.from_dict(d)

        assert config.vad_threshold == 0.8
        # Other values should be defaults
        assert config.min_speech_duration_ms == 250
        assert config.interim_interval == 1.5

    def test_from_dict_empty(self):
        """from_dict with empty dict should return defaults."""
        config = PipelineConfig.from_dict({})

        assert config.vad_threshold == 0.5
        assert config.min_speech_duration_ms == 250

    def test_from_dict_ignores_unknown_keys(self):
        """from_dict should ignore unknown keys for forward compatibility."""
        d = {
            "vad_threshold": 0.6,
            "unknown_future_key": "some_value",
        }
        config = PipelineConfig.from_dict(d)
        assert config.vad_threshold == 0.6

    def test_round_trip_serialization(self):
        """to_dict -> from_dict should produce equal config."""
        original = PipelineConfig(
            vad_threshold=0.65,
            min_speech_duration_ms=400,
            interim_interval=1.0,
        )
        d = original.to_dict()
        restored = PipelineConfig.from_dict(d)

        assert restored.vad_threshold == original.vad_threshold
        assert restored.min_speech_duration_ms == original.min_speech_duration_ms
        assert restored.interim_interval == original.interim_interval


class TestPipelineConfigCustomValues:
    """Test creating PipelineConfig with custom values."""

    def test_custom_vad_config(self):
        """Should accept custom VAD configuration."""
        config = PipelineConfig(
            vad_threshold=0.7,
            min_speech_duration_ms=400,
            min_silence_duration_ms=100,
        )
        assert config.vad_threshold == 0.7
        assert config.min_speech_duration_ms == 400
        assert config.min_silence_duration_ms == 100

    def test_custom_timing_config(self):
        """Should accept custom timing configuration."""
        config = PipelineConfig(
            min_silence_to_segment=0.5,
            min_speech_duration=1.0,
            max_segment_duration=15.0,
        )
        assert config.min_silence_to_segment == 0.5
        assert config.min_speech_duration == 1.0
        assert config.max_segment_duration == 15.0

    def test_custom_interim_config(self):
        """Should accept custom interim update configuration."""
        config = PipelineConfig(
            inactivity_timeout=5.0,
            interim_interval=0.5,
            max_interim_duration=5.0,
        )
        assert config.inactivity_timeout == 5.0
        assert config.interim_interval == 0.5
        assert config.max_interim_duration == 5.0


class TestPipelineConfigure:
    """Test InferencePipeline.configure() method."""

    @pytest.fixture
    def mock_pipeline(self):
        """Create a mock pipeline for testing configure()."""
        # Import here to avoid circular imports and loading heavy ML models
        from unittest.mock import MagicMock, patch

        with patch("src.pipeline.SileroVAD") as mock_vad_class, \
             patch("src.pipeline.WhisperASR") as mock_asr_class, \
             patch("src.pipeline.StreamingDiarizer") as mock_diar_class:

            # Create mock instances
            mock_vad = MagicMock()
            mock_vad.threshold = 0.5
            mock_vad_class.return_value = mock_vad

            mock_asr = MagicMock()
            mock_asr_class.return_value = mock_asr

            mock_diar = MagicMock()
            mock_diar_class.return_value = mock_diar

            from src.pipeline import InferencePipeline
            pipeline = InferencePipeline(enable_vad=True, enable_diarization=True)

            yield pipeline

    def test_configure_updates_vad_threshold(self, mock_pipeline):
        """configure() should update VAD threshold."""
        config = PipelineConfig(vad_threshold=0.7)
        mock_pipeline.configure(config)

        # Verify VAD threshold was updated
        mock_pipeline.vad.set_threshold.assert_called_with(0.7)

    def test_configure_updates_timing_params(self, mock_pipeline):
        """configure() should update timing parameters."""
        config = PipelineConfig(
            min_silence_to_segment=0.5,
            min_speech_duration=0.8,
            max_segment_duration=10.0,
        )
        mock_pipeline.configure(config)

        assert mock_pipeline.min_silence_to_segment == 0.5
        assert mock_pipeline.min_speech_duration == 0.8
        assert mock_pipeline.max_segment_duration == 10.0

    def test_configure_updates_interim_params(self, mock_pipeline):
        """configure() should update interim update parameters."""
        config = PipelineConfig(
            inactivity_timeout=5.0,
            interim_interval=1.0,
            max_interim_duration=5.0,
        )
        mock_pipeline.configure(config)

        assert mock_pipeline.inactivity_timeout == 5.0
        assert mock_pipeline.interim_interval == 1.0
        assert mock_pipeline.max_interim_duration == 5.0

    def test_configure_updates_buffer_size(self, mock_pipeline):
        """configure() should update max buffer size."""
        config = PipelineConfig(max_buffer_seconds=45)
        mock_pipeline.configure(config)

        # Buffer is stored as samples (seconds * 16000)
        assert mock_pipeline.max_buffer_samples == 45 * 16000

    def test_configure_updates_overlap_threshold(self, mock_pipeline):
        """configure() should update overlap threshold in config."""
        from src.config import Config
        original_threshold = Config.OVERLAP_THRESHOLD

        config = PipelineConfig(overlap_threshold=0.5)
        mock_pipeline.configure(config)

        # Overlap threshold is stored on the Config class
        assert Config.OVERLAP_THRESHOLD == 0.5

        # Restore original
        Config.OVERLAP_THRESHOLD = original_threshold

    def test_configure_skips_vad_if_disabled(self, mock_pipeline):
        """configure() should not touch VAD if VAD is disabled."""
        mock_pipeline.vad = None
        mock_pipeline.enable_vad = False

        config = PipelineConfig(vad_threshold=0.7)
        # Should not raise even though VAD is None
        mock_pipeline.configure(config)

    def test_configure_returns_self(self, mock_pipeline):
        """configure() should return self for method chaining."""
        config = PipelineConfig()
        result = mock_pipeline.configure(config)
        assert result is mock_pipeline

    def test_configure_accepts_dict(self, mock_pipeline):
        """configure() should accept a dict and convert to PipelineConfig."""
        config_dict = {"vad_threshold": 0.6, "interim_interval": 1.0}
        mock_pipeline.configure(config_dict)

        mock_pipeline.vad.set_threshold.assert_called_with(0.6)
        assert mock_pipeline.interim_interval == 1.0
