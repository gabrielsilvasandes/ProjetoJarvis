import queue
import tempfile
import sounddevice as sd
import soundfile as sf
import numpy as np


class AudioRecorder:
    """Grava áudio do microfone enquanto ativo, e salva em um arquivo .wav."""

    def __init__(self, samplerate: int = 16000, channels: int = 1):
        self.samplerate = samplerate
        self.channels = channels
        self._queue = queue.Queue()
        self._stream = None
        self._is_recording = False

    def _callback(self, indata, frames, time_info, status):
        self._queue.put(indata.copy())

    def start(self):
        self._queue = queue.Queue()
        self._is_recording = True
        self._stream = sd.InputStream(
            samplerate=self.samplerate,
            channels=self.channels,
            callback=self._callback
        )
        self._stream.start()

    def stop(self) -> str:
        """Para a gravação e retorna o caminho do arquivo .wav gerado."""
        self._is_recording = False
        self._stream.stop()
        self._stream.close()

        frames = []
        while not self._queue.empty():
            frames.append(self._queue.get())

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False
        )

        audio_data = np.concatenate(frames, axis=0) if frames else np.zeros((1, self.channels))
        sf.write(temp_file.name, audio_data, self.samplerate)
        return temp_file.name

    @property
    def is_recording(self) -> bool:
        return self._is_recording