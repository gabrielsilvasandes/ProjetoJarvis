import os
import subprocess
import webbrowser
import ctypes
from datetime import datetime

from PIL import ImageGrab
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume


class SystemControlTool:
    """Executa ações no Windows, restritas a uma whitelist fixa. Nunca executa
    comando arbitrário — apenas as funções abaixo, pré-definidas e seguras."""

    # Whitelist de aplicativos que podem ser abertos (nome falado -> executável)
    ALLOWED_APPS = {
        "bloco de notas": "notepad.exe",
        "calculadora": "calc.exe",
        "explorador de arquivos": "explorer.exe",
        "paint": "mspaint.exe",
        "chrome": "chrome.exe",
        "navegador": "chrome.exe",
    }

    # --- Abrir aplicativos ---
    def open_application(self, app_name: str) -> dict:
        app_name = app_name.lower().strip()

        if app_name not in self.ALLOWED_APPS:
            return {
                "error": f"'{app_name}' não está na lista de aplicativos permitidos.",
                "allowed": list(self.ALLOWED_APPS.keys())
            }

        try:
            subprocess.Popen(self.ALLOWED_APPS[app_name])
            return {"confirmation": f"Abrindo {app_name}, senhor."}
        except Exception as error:
            return {"error": f"Não consegui abrir {app_name}: {error}"}

    # --- Volume do sistema (0 a 100) ---
    def set_volume(self, level: int) -> dict:
        level = max(0, min(100, level))
        try:
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))
            volume.SetMasterVolumeLevelScalar(level / 100, None)
            return {"confirmation": f"Volume ajustado para {level} por cento, senhor."}
        except Exception as error:
            return {"error": f"Não consegui ajustar o volume: {error}"}

    # --- Captura de tela ---
    def take_screenshot(self) -> dict:
        try:
            folder = "app/ui/assets/screenshots"
            os.makedirs(folder, exist_ok=True)

            filename = f"{folder}/screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            screenshot = ImageGrab.grab()
            screenshot.save(filename)

            return {"confirmation": "Captura de tela realizada, senhor.", "path": filename}
        except Exception as error:
            return {"error": f"Não consegui capturar a tela: {error}"}

    # --- Bloquear a tela (ação segura, não precisa confirmação) ---
    def lock_computer(self) -> dict:
        try:
            ctypes.windll.user32.LockWorkStation()
            return {"confirmation": "Bloqueando a tela, senhor."}
        except Exception as error:
            return {"error": f"Não consegui bloquear a tela: {error}"}

    # --- Abrir site ---
    def open_website(self, url: str) -> dict:
        try:
            if not url.startswith("http"):
                url = f"https://{url}"
            webbrowser.open(url)
            return {"confirmation": f"Abrindo {url}, senhor."}
        except Exception as error:
            return {"error": f"Não consegui abrir o site: {error}"}

    # --- Ações destrutivas: NUNCA executadas direto, sempre via confirmação (ver jarvis.py) ---
    def shutdown_computer(self) -> dict:
        try:
            os.system("shutdown /s /t 30")
            return {"confirmation": "Desligando o computador em 30 segundos, senhor."}
        except Exception as error:
            return {"error": f"Não consegui desligar o computador: {error}"}

    def restart_computer(self) -> dict:
        try:
            os.system("shutdown /r /t 30")
            return {"confirmation": "Reiniciando o computador em 30 segundos, senhor."}
        except Exception as error:
            return {"error": f"Não consegui reiniciar o computador: {error}"}

    def cancel_shutdown(self) -> dict:
        try:
            os.system("shutdown /a")
            return {"confirmation": "Desligamento cancelado, senhor."}
        except Exception as error:
            return {"error": f"Não consegui cancelar: {error}"}