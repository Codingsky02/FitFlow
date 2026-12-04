
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QLabel,
    QVBoxLayout,
)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("FitFlow - Gym Management")
        self.resize(1100, 700)

        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        title = QLabel("Welcome to FitFlow")
        title.setStyleSheet("""
            font-size: 28px;
            font-weight: bold;
        """)

        subtitle = QLabel("Your gym management system is running.")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.setCentralWidget(central_widget)
