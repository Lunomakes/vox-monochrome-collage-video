import sys
import wave
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from mix_audio import RATE, write_pcm


@pytest.mark.parametrize("length", [0, RATE, RATE * 2 + 11])
@pytest.mark.parametrize("dtype", [np.float32, np.float64])
def test_write_pcm_matches_whole_track_conversion(tmp_path, length, dtype):
    signal = np.linspace(-1.5, 1.5, length * 2, dtype=dtype).reshape(-1, 2)
    expected = (signal.clip(-1, 1) * 32767).astype("<i2").tobytes()
    path = tmp_path / "track.wav"
    write_pcm(path, signal)
    with wave.open(str(path), "rb") as track:
        assert track.getparams()[:4] == (2, 2, RATE, length)
        assert track.readframes(length + 1) == expected
