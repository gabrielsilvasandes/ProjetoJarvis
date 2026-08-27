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
from app.ui.widgets.thinking_indicator import ThinkingIndicator
from app.ui.widgets.stop_speech_button import StopSpeechButton
from app.ui.workers.voice_worker import VoiceWorker
from app.ui.workers.tts_worker import TTSWorker
from app.ui.workers.text_worker import TextWorker

from app.voice.audio_recorder import AudioRecorder
from app.ui.widgets.camera_view import CameraView

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.camera_view = None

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
        self.text_worker = None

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

        # Indicador de processamento
        self.thinking_indicator = ThinkingIndicator()
        self.main_layout.addWidget(
            self.thinking_indicator, alignment=Qt.AlignmentFlag.AlignHCenter
        )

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

        # Botão de parar fala
        self.stop_speech_button = StopSpeechButton()

        self.stop_speech_button.clicked.connect(
            self.on_stop_speech_click
        )

        # Botão de câmera (visão computacional)
        self.camera_button = QPushButton("📷")
        self.camera_button.setFixedSize(48, 48)

        self.camera_button.clicked.connect(
            self.on_camera_click
        )

        input_layout = QHBoxLayout()

        input_layout.addStretch()
        input_layout.addWidget(self.text_input)
        input_layout.addWidget(self.mic_button)
        input_layout.addWidget(self.stop_speech_button)
        input_layout.addWidget(self.camera_button)
        input_layout.addStretch()

        self.main_layout.addLayout(input_layout)
        self.main_layout.addSpacing(20)

        # Toca a saudação ao abrir
        self._play_greeting()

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

    # Interrompe a fala do Jarvis imediatamente
    def on_stop_speech_click(self):
        if hasattr(self, "response_player") and self.response_player is not None:
            self.response_player.stop()

    # Toca o áudio gerado a partir de uma resposta em texto
    def on_tts_finished(self, audio_path: str):
        self._play_response_audio(audio_path)

    # Bloqueia os controles de entrada enquanto processa
    def _set_inputs_enabled(self, enabled: bool):
        self.text_input.setEnabled(enabled)
        self.mic_button.setEnabled(enabled)

    # Abre a janela de visão computacional (câmera + reconhecimento de gestos)
    def on_camera_click(self):
        self.camera_view = CameraView(self)
        self.camera_view.start()
        self.camera_view.show()

    # Inicia ou finaliza a gravação de voz do usuário
    def on_mic_click(self):
        if not self.recorder.is_recording:
            self.recorder.start()
            self.mic_button.set_recording(True)
        else:
            self.mic_button.set_recording(False)
            audio_path = self.recorder.stop()

            self.thinking_indicator.start()
            self._set_inputs_enabled(False)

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
        self.thinking_indicator.stop()
        self._set_inputs_enabled(True)

        self.response_box.add_message(user_text, response_text)
        self._play_response_audio(audio_path)

    # Trata erros do processamento de voz, exibindo no chat
    def on_voice_error(self, message: str):
        self.thinking_indicator.stop()
        self._set_inputs_enabled(True)

        print(f"Erro no processamento de voz: {message}")
        self.response_box.add_message(
            "⚠️ Sistema",
            f"Desculpe, senhor. Ocorreu um erro: {message}"
        )

    # Limpa as mensagens da tela
    def on_button_click(self):
        self.response_box.clear()

    # Processa a entrada do usuário via texto, em uma thread separada
    def on_text_submitted(self, text: str):
        self.thinking_indicator.start()
        self._set_inputs_enabled(False)

        self.text_worker = TextWorker(text, self.input_handler, self.jarvis)

        self.text_worker.finished.connect(
            self.on_text_finished
        )
        self.text_worker.error.connect(
            self.on_text_error
        )
        self.text_worker.start()

    # Exibe a conversa e dispara a fala da resposta em texto
    def on_text_finished(self, processed_text: str, response: str):
        self.thinking_indicator.stop()
        self._set_inputs_enabled(True)

        self.response_box.add_message(processed_text, response)
        self._speak_response(response)

    # Trata erros do processamento de texto, exibindo no chat
    def on_text_error(self, message: str):
        self.thinking_indicator.stop()
        self._set_inputs_enabled(True)

        print(f"Erro no processamento de texto: {message}")
        self.response_box.add_message(
            "⚠️ Sistema",
            f"Desculpe, senhor. Ocorreu um erro: {message}"
        )