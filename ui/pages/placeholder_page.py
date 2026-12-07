
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout


class PlaceholderPage(QWidget):
    def __init__(self, page_name, description=None):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)

        title = QLabel(page_name)
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            description or f"{page_name} module is coming soon."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
