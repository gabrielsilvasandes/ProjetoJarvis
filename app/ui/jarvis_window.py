from PySide6.QtWidgets import (
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QPushButton
)

from PySide6.QtGui import QPainter
from PySide6.QtCore import Qt, QUrl
from PySide6.QtMultimedia import (
    QMediaPlayer,
    QAudioOutput,
    QVideoSink
)

from app.core.input import InputHandler
from app.core.jarvis import Jarvis
from app.core.greeting import GreetingHandler
from app.core.alarm_manager import AlarmManager

from app.ui.widgets.input_box import InputBox
from app.ui.widgets.response_box import ResponseBox
from app.ui.widgets.mic_button import MicButton
from app.ui.workers.voice_worker import VoiceWorker
from app.ui.workers.tts_worker import TTSWorker

from app.voice.audio_recorder import AudioRecorder


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        # Configurações da janela
        self.setWindowTitle("Jarvis")
        self.resize(1000, 700)
        self.setMinimumSize(1080, 523)

        # Frame atual do vídeo de fundo
        self.current_frame = None
        self._setup_background_video("app/ui/assets/videos/background.mp4")

        # Core
        self.input_handler = InputHandler()

        self.alarm_manager = AlarmManager()
        self.alarm_manager.alarm_triggered.connect(self._speak_response)

        self.jarvis = Jarvis(alarm_manager=self.alarm_manager)
        self.greeting_handler = GreetingHandler()
        self.recorder = AudioRecorder()
        self.voice_worker = None
        self.tts_worker = None

        # Widget central
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.central_widget.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        # Layout principal
        self.main_layout = QVBoxLayout()
        self.central_widget.setLayout(self.main_layout)

        # Caixa de resposta
        self.response_box = ResponseBox()
        self.main_layout.addWidget(self.response_box)

        # Botão
        self.button = QPushButton("Limpar conversa")
        self.button.clicked.connect(
            self.on_button_click
        )

        self.main_layout.addWidget(self.button)

        # Espaço flexível
        self.main_layout.addStretch()

        # Campo de entrada
        self.text_input = InputBox()

        self.text_input.text_submitted.connect(
            self.on_text_submitted
        )

        # Botão de microfone
        self.mic_button = MicButton()

        self.mic_button.clicked.connect(
            self.on_mic_click
        )

        input_layout = QHBoxLayout()

        input_layout.addStretch()
        input_layout.addWidget(self.text_input)
        input_layout.addWidget(self.mic_button)
        input_layout.addStretch()

        self.main_layout.addLayout(input_layout)
        self.main_layout.addSpacing(20)

        # Toca a saudação ao abrir
        self._play_greeting()

        # Coloca a janela em tela cheia
        self.showFullScreen()

    # Permite sair da tela cheia pressionando Esc
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.showNormal()
        super().keyPressEvent(event)

    # Configura o player de vídeo de fundo, em loop infinito
    def _setup_background_video(self, video_path: str):
        self.video_sink = QVideoSink()

        self.video_audio_output = QAudioOutput()
        self.video_audio_output.setVolume(0.80)

        self.video_player = QMediaPlayer()
        self.video_player.setAudioOutput(self.video_audio_output)
        self.video_player.setVideoSink(self.video_sink)
        self.video_player.setLoops(QMediaPlayer.Loops.Infinite)

        self.video_sink.videoFrameChanged.connect(
            self._on_video_frame
        )

        self.video_player.setSource(QUrl.fromLocalFile(video_path))
        self.video_player.play()

    # Chamado a cada novo frame decodificado do vídeo
    def _on_video_frame(self, frame):
        if frame.isValid():
            self.current_frame = frame.toImage()
            self.update()  # dispara o paintEvent

    # Desenha o background (vídeo)
    def paintEvent(self, event):
        painter = QPainter(self)

        if self.current_frame is not None:
            scaled = self.current_frame.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            )
            painter.drawImage(self.rect(), scaled)

        super().paintEvent(event)

    # Toca a saudação ao abrir, gerada por voz (Fish Audio)
    def _play_greeting(self):
        greeting_text = self.greeting_handler.get_greeting_text()
        self._speak_response(greeting_text)

    # Toca um arquivo de áudio de resposta (usado por texto e por voz)
    def _play_response_audio(self, audio_path: str):
        self.response_audio_output = QAudioOutput()
        self.response_player = QMediaPlayer()
        self.response_player.setAudioOutput(self.response_audio_output)
        self.response_player.setSource(QUrl.fromLocalFile(audio_path))
        self.response_audio_output.setVolume(1.0)
        self.response_player.setPlaybackRate(1.15)  # acelera a fala em 15%
        self.response_player.play()

    # Gera e toca a resposta em voz, a partir de um texto já processado
    def _speak_response(self, text: str):
        self.tts_worker = TTSWorker(text)

        self.tts_worker.finished.connect(
            self.on_tts_finished
        )
        self.tts_worker.error.connect(
            self.on_voice_error
        )
        self.tts_worker.start()

    # Toca o áudio gerado a partir de uma resposta em texto
    def on_tts_finished(self, audio_path: str):
        self._play_response_audio(audio_path)

    # Inicia ou finaliza a gravação de voz do usuário
    def on_mic_click(self):
        if not self.recorder.is_recording:
            self.recorder.start()
            self.mic_button.set_recording(True)
        else:
            self.mic_button.set_recording(False)
            audio_path = self.recorder.stop()

            # Processa a gravação em uma thread separada
            self.voice_worker = VoiceWorker(
                audio_path,
                self.input_handler,
                self.jarvis
            )

            self.voice_worker.finished.connect(
                self.on_voice_finished
            )
            self.voice_worker.error.connect(
                self.on_voice_error
            )
            self.voice_worker.start()

    # Exibe a conversa e toca a resposta em áudio
    def on_voice_finished(self, user_text: str, response_text: str, audio_path: str):
        self.response_box.add_message(user_text, response_text)
        self._play_response_audio(audio_path)

    # Trata erros do processamento de voz
    def on_voice_error(self, message: str):
        print(f"Erro no processamento de voz: {message}")

    # Limpa as mensagens da tela
    def on_button_click(self):
        self.response_box.clear()

    # Processa a entrada do usuário via texto
    def on_text_submitted(self, text: str):
        processed = self.input_handler.process(text)

        response = self.jarvis.process(processed)

        self.response_box.add_message(
            processed,
            response
        )

        # Gera e toca a resposta em voz
        self._speak_response(response)