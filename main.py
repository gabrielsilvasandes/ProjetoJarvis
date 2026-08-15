import sys

from PySide6.QtWidgets import QApplication
from app.ui.jarvis_window import MainWindow
from app.memory.database import init_db

def main():
    init_db()  # cria as tabelas ANTES de qualquer coisa que use o banco

    print("=== TESTE ====")
    print("Classe: ", MainWindow)
    print("Módulo: ", MainWindow.__module__)
    print("Tem __init__ próprio:", "__init__" in MainWindow.__dict__)

    app = QApplication(sys.argv)

    window = MainWindow()

    print("Tamanho: ", window.size())
    print("Título: ", window.windowTitle())

    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()