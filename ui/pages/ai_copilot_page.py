
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QThread, Signal


# ============================================================
# BACKGROUND AI WORKER
# ============================================================

class AIWorker(QThread):

    response_ready = Signal(str)
    error_occurred = Signal(str)

    def __init__(self, api_client, question, history):
        super().__init__()

        self.api_client = api_client
        self.question = question
        self.history = history

    def run(self):

        try:
            result = self.api_client.post(
                "/ai/copilot",
                json={
                    "question": self.question,
                    "history": self.history,
                },
            )

            response = result.get("response", "")

            if not response:
                raise ValueError(
                    "AI returned an empty response."
                )

            self.response_ready.emit(response)

        except Exception:
            self.error_occurred.emit(
                "Unable to contact FitFlow AI. "
                "Please check your backend connection "
                "and AI configuration."
            )


# ============================================================
# CHAT PAGE
# ============================================================

class AICopilotPage(QWidget):

    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.worker = None

        # Conversation memory
        self.conversation_history = []
        self.current_question = None

        self.setObjectName("AICopilotPage")

        self.setStyleSheet("""
            QWidget#AICopilotPage {
                background-color: #0f172a;
                color: #f8fafc;
            }

            QLabel {
                color: #f8fafc;
            }

            QLineEdit {
                background-color: #1e293b;
                color: #ffffff;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 13px;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 1px solid #6366f1;
            }

            QPushButton {
                background-color: #334155;
                color: white;
                border: none;
                border-radius: 9px;
                padding: 10px 14px;
            }

            QPushButton:hover {
                background-color: #475569;
            }

            QPushButton:disabled {
                background-color: #1e293b;
                color: #64748b;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #0f172a;
                width: 8px;
                margin: 0px;
            }

            QScrollBar::handle:vertical {
                background: #475569;
                border-radius: 4px;
                min-height: 25px;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.setup_ui()
        self.show_welcome_message()

    # ========================================================
    # UI SETUP
    # ========================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            25, 20, 25, 20
        )

        main_layout.setSpacing(15)

        # HEADER
        header_layout = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("FitFlow AI Copilot")

        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #ffffff;
        """)

        subtitle = QLabel(
            "Your intelligent gym business assistant"
        )

        subtitle.setStyleSheet("""
            color: #94a3b8;
            font-size: 13px;
        """)

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        self.clear_button = QPushButton("Clear Chat")

        self.clear_button.clicked.connect(
            self.clear_chat
        )

        header_layout.addWidget(self.clear_button)

        main_layout.addLayout(header_layout)

        # CHAT AREA
        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.chat_container = QWidget()

        self.messages_layout = QVBoxLayout(
            self.chat_container
        )

        self.messages_layout.setContentsMargins(
            10, 15, 10, 15
        )

        self.messages_layout.setSpacing(15)

        self.messages_layout.setAlignment(
            Qt.AlignmentFlag.AlignTop
        )

        self.scroll_area.setWidget(
            self.chat_container
        )

        main_layout.addWidget(
            self.scroll_area, 1
        )

        # STATUS
        self.status_label = QLabel("Ready")

        self.status_label.setStyleSheet("""
            color: #94a3b8;
            font-size: 12px;
        """)

        main_layout.addWidget(self.status_label)

        # SUGGESTED QUESTIONS
        suggestions_label = QLabel("Try asking")

        suggestions_label.setStyleSheet("""
            color: #94a3b8;
            font-size: 12px;
            font-weight: bold;
        """)

        main_layout.addWidget(suggestions_label)

        suggestions_layout = QHBoxLayout()
        suggestions_layout.setSpacing(8)

        suggestions = [
            "Dashboard summary",
            "Monthly profit",
            "PT performance",
            "Membership status",
        ]

        for question in suggestions:

            button = QPushButton(question)

            button.setStyleSheet("""
                QPushButton {
                    background-color: #1e293b;
                    color: #cbd5e1;
                    border: 1px solid #334155;
                    border-radius: 15px;
                    padding: 8px 12px;
                    font-size: 11px;
                }

                QPushButton:hover {
                    background-color: #334155;
                    color: white;
                }
            """)

            button.clicked.connect(
                lambda checked=False, q=question:
                self.send_message(q)
            )

            suggestions_layout.addWidget(button)

        main_layout.addLayout(
            suggestions_layout
        )

        # INPUT AREA
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.message_input = QLineEdit()

        self.message_input.setPlaceholderText(
            "Ask anything about your gym..."
        )

        self.message_input.returnPressed.connect(
            self.send_from_input
        )

        self.send_button = QPushButton("Send")

        self.send_button.setMinimumWidth(85)

        self.send_button.clicked.connect(
            self.send_from_input
        )

        input_layout.addWidget(
            self.message_input, 1
        )

        input_layout.addWidget(
            self.send_button
        )

        main_layout.addLayout(input_layout)

    # ========================================================
    # MESSAGE BUBBLES
    # ========================================================

    def add_message(self, text, is_user=False):

        row = QHBoxLayout()

        row.setContentsMargins(0, 0, 0, 0)

        bubble = QFrame()
        bubble.setMaximumWidth(700)

        if is_user:

            bubble.setStyleSheet("""
                QFrame {
                    background-color: #4338ca;
                    border-radius: 14px;
                }
            """)

        else:

            bubble.setStyleSheet("""
                QFrame {
                    background-color: #1e293b;
                    border: 1px solid #334155;
                    border-radius: 14px;
                }
            """)

        bubble_layout = QVBoxLayout(bubble)

        bubble_layout.setContentsMargins(
            15, 12, 15, 12
        )

        message_label = QLabel(text)

        message_label.setWordWrap(True)

        message_label.setTextFormat(
            Qt.TextFormat.MarkdownText
        )

        message_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        message_label.setStyleSheet("""
            color: #f8fafc;
            font-size: 14px;
            border: none;
            background: transparent;
        """)

        message_label.setMaximumWidth(660)

        message_label.setSizePolicy(
            QSizePolicy.Policy.Preferred,
            QSizePolicy.Policy.Minimum,
        )

        bubble_layout.addWidget(
            message_label
        )

        if is_user:

            row.addStretch()
            row.addWidget(bubble)

        else:

            row.addWidget(bubble)
            row.addStretch()

        self.messages_layout.addLayout(row)

        self.scroll_to_bottom()

    # ========================================================
    # WELCOME MESSAGE
    # ========================================================

    def show_welcome_message(self):

        self.add_message(
            "## Welcome to FitFlow AI!\n\n"
            "I can help you understand your gym's:\n\n"
            "- Membership statistics\n"
            "- Monthly revenue and expenses\n"
            "- Gym attendance\n"
            "- Trainer performance\n"
            "- Personal training statistics\n\n"
            "Ask me anything about your gym!",
            is_user=False,
        )

    # ========================================================
    # SEND MESSAGE
    # ========================================================

    def send_from_input(self):

        question = self.message_input.text().strip()

        if question:
            self.send_message(question)

    def send_message(self, question):

        if self.worker is not None:
            return

        question = question.strip()

        if not question:
            return

        self.current_question = question

        self.add_message(
            question,
            is_user=True
        )

        self.message_input.clear()

        self.set_loading(True)

        # Pass previous conversation to AI.
        history_snapshot = (
            self.conversation_history.copy()
        )

        self.worker = AIWorker(
            self.api_client,
            question,
            history_snapshot,
        )

        self.worker.response_ready.connect(
            self.handle_response
        )

        self.worker.error_occurred.connect(
            self.handle_error
        )

        self.worker.finished.connect(
            self.worker_finished
        )

        self.worker.start()

    # ========================================================
    # RESPONSE HANDLING
    # ========================================================

    def handle_response(self, response):

        self.add_message(
            response,
            is_user=False
        )

        # Save conversation only after successful response.
        self.conversation_history.extend([
            {
                "role": "user",
                "text": self.current_question
            },
            {
                "role": "model",
                "text": response
            }
        ])

        self.status_label.setText("Ready")

    def handle_error(self, error):

        self.add_message(
            error,
            is_user=False
        )

        self.status_label.setText(
            "Request failed"
        )

    # ========================================================
    # LOADING STATE
    # ========================================================

    def set_loading(self, loading):

        self.send_button.setEnabled(
            not loading
        )

        self.message_input.setEnabled(
            not loading
        )

        self.clear_button.setEnabled(
            not loading
        )

        if loading:

            self.send_button.setText("...")

            self.status_label.setText(
                "FitFlow AI is thinking..."
            )

        else:

            self.send_button.setText("Send")

    def worker_finished(self):

        self.set_loading(False)

        self.worker = None

        self.current_question = None

    # ========================================================
    # CLEAR CHAT
    # ========================================================

    def clear_chat(self):

        if self.worker is not None:
            return

        # Clear AI conversation memory.
        self.conversation_history.clear()

        while self.messages_layout.count():

            item = self.messages_layout.takeAt(0)

            widget = item.widget()

            if widget:

                widget.deleteLater()

            elif item.layout():

                self.delete_layout(
                    item.layout()
                )

        self.show_welcome_message()

        self.status_label.setText(
            "Chat cleared"
        )

    def delete_layout(self, layout):

        while layout.count():

            item = layout.takeAt(0)

            if item.widget():

                item.widget().deleteLater()

            elif item.layout():

                self.delete_layout(
                    item.layout()
                )

    # ========================================================
    # AUTO SCROLL
    # ========================================================

    def scroll_to_bottom(self):

        scrollbar = (
            self.scroll_area.verticalScrollBar()
        )

        scrollbar.setValue(
            scrollbar.maximum()
        )
