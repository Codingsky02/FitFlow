from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QTextEdit,
    QFrame,
    QMessageBox,
    QTabWidget,
)

from config.settings import APP_NAME, DEBUG
from database.connection import test_connection


class SettingsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setStyleSheet("""
        QWidget {
            background-color: #f4f6fa;
            color: #172033;
            font-family: "Segoe UI";
            font-size: 13px;
        }

        QFrame#summaryCard {
            background-color: #ffffff;
            border: 1px solid #e5e9f0;
            border-radius: 12px;
        }

        QLabel {
            background: transparent;
            color: #172033;
        }

        QLineEdit, QTextEdit {
            background-color: #ffffff;
            color: #172033;
            border: 1px solid #dce1ea;
            border-radius: 7px;
            padding: 9px;
            selection-background-color: #315efb;
        }

        QLineEdit:focus, QTextEdit:focus {
            border: 1px solid #315efb;
        }

        QPushButton {
            background-color: #ffffff;
            color: #172033;
            border: 1px solid #dce1ea;
            border-radius: 7px;
            padding: 9px 16px;
        }

        QPushButton:hover {
            background-color: #edf1ff;
            border-color: #315efb;
        }

        QPushButton#primaryButton {
            background-color: #315efb;
            color: #ffffff;
            border: none;
            font-weight: bold;
            padding: 10px 18px;
        }

        QPushButton#primaryButton:hover {
            background-color: #244bd4;
        }

        QTabWidget::pane {
            background-color: #f4f6fa;
            border: 1px solid #e5e9f0;
            border-radius: 8px;
            top: -1px;
        }

        QTabBar::tab {
            background-color: #e9edf5;
            color: #596579;
            padding: 10px 20px;
            margin-right: 4px;
            border-top-left-radius: 7px;
            border-top-right-radius: 7px;
        }

        QTabBar::tab:selected {
            background-color: #ffffff;
            color: #315efb;
            font-weight: bold;
            border-bottom: 2px solid #315efb;
        }
    """)

        self._build_ui()
        self._load_profile()

    # ========================================================
    # MAIN UI
    # ========================================================

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(18)

        heading = QLabel("Settings")
        heading.setStyleSheet("font-size: 25px; font-weight: bold;")

        subtitle = QLabel("Manage your FitFlow application preferences.")
        subtitle.setStyleSheet("color: #7b8494;")

        main_layout.addWidget(heading)
        main_layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        self._build_profile_tab()
        self._build_database_tab()
        self._build_about_tab()

        main_layout.addWidget(self.tabs)

    # ========================================================
    # GYM PROFILE
    # ========================================================

    def _build_profile_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        card = QFrame()
        card.setObjectName("summaryCard")

        form = QGridLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.setHorizontalSpacing(15)
        form.setVerticalSpacing(14)

        title = QLabel("Gym Profile")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")

        self.gym_name = QLineEdit()
        self.gym_name.setPlaceholderText("Enter gym name")

        self.gym_phone = QLineEdit()
        self.gym_phone.setPlaceholderText("Enter phone number")

        self.gym_email = QLineEdit()
        self.gym_email.setPlaceholderText("Enter email address")

        self.gym_address = QTextEdit()
        self.gym_address.setPlaceholderText("Enter gym address")
        self.gym_address.setMaximumHeight(90)

        form.addWidget(title, 0, 0, 1, 2)

        form.addWidget(QLabel("Gym Name"), 1, 0)
        form.addWidget(self.gym_name, 1, 1)

        form.addWidget(QLabel("Phone"), 2, 0)
        form.addWidget(self.gym_phone, 2, 1)

        form.addWidget(QLabel("Email"), 3, 0)
        form.addWidget(self.gym_email, 3, 1)

        form.addWidget(QLabel("Address"), 4, 0)
        form.addWidget(self.gym_address, 4, 1)

        layout.addWidget(card)

        info = QLabel(
            "Note: Profile details are currently temporary. "
            "They will not persist after restarting the application."
        )
        info.setWordWrap(True)
        info.setStyleSheet("color: #a16b18;")

        layout.addWidget(info)

        save_button = QPushButton("Save Profile for This Session")
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self.save_profile)

        layout.addWidget(save_button)
        layout.addStretch()

        self.tabs.addTab(page, "Gym Profile")

    def _load_profile(self):
        self.gym_name.setText("FitFlow Gym")

    def save_profile(self):
        if not self.gym_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "Gym name cannot be empty.")
            return

        if len(self.gym_name.text().strip()) > 150:
            QMessageBox.warning(
                self, "Validation Error", "Gym name cannot exceed 150 characters."
            )
            return

        QMessageBox.information(
            self,
            "Profile Updated",
            "Profile updated for this session. "
            "Permanent saving is not configured yet.",
        )

    # ========================================================
    # DATABASE
    # ========================================================

    def _build_database_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(15)

        card = QFrame()
        card.setObjectName("summaryCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        title = QLabel("Database Connection")
        title.setStyleSheet("font-size: 18px; font-weight: bold;")

        description = QLabel("Check whether FitFlow can connect to its TiDB database.")
        description.setWordWrap(True)

        self.database_status = QLabel("Not tested")
        self.database_status.setStyleSheet("font-size: 16px; font-weight: bold;")

        self.test_button = QPushButton("Test Database Connection")
        self.test_button.setObjectName("primaryButton")
        self.test_button.clicked.connect(self.check_database_connection)

        card_layout.addWidget(title)
        card_layout.addWidget(description)
        card_layout.addWidget(self.database_status)
        card_layout.addWidget(self.test_button)

        layout.addWidget(card)
        layout.addStretch()

        self.tabs.addTab(page, "Database")

    def check_database_connection(self):
        self.test_button.setEnabled(False)
        self.database_status.setText("Testing connection...")

        try:
            # Existing function prints its result to the terminal.
            test_connection()

            self.database_status.setText("Connection successful")
            self.database_status.setStyleSheet(
                "color: #16834a; font-size: 16px; " "font-weight: bold;"
            )

            QMessageBox.information(
                self, "Database Connected", "FitFlow successfully connected to TiDB."
            )

        except Exception as error:
            self.database_status.setText("Connection failed")
            self.database_status.setStyleSheet(
                "color: #c0392b; font-size: 16px; " "font-weight: bold;"
            )

            QMessageBox.critical(
                self, "Database Error", f"Could not connect to TiDB:\n{error}"
            )

        finally:
            self.test_button.setEnabled(True)

    # ========================================================
    # ABOUT
    # ========================================================

    def _build_about_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        card = QFrame()
        card.setObjectName("summaryCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(22, 22, 22, 22)
        card_layout.setSpacing(12)

        app_title = QLabel(APP_NAME)
        app_title.setStyleSheet("font-size: 26px; font-weight: bold;")

        version = QLabel("Version: 1.0.0")

        description = QLabel("Gym Management and Operations Intelligence System")
        description.setWordWrap(True)

        technologies = QLabel(
            "Technologies:\n"
            "• Python\n"
            "• PySide6\n"
            "• SQLAlchemy\n"
            "• TiDB Cloud\n"
            "• PyMySQL"
        )
        technologies.setStyleSheet("line-height: 1.5;")

        debug_status = QLabel(f"Debug Mode: {'Enabled' if DEBUG else 'Disabled'}")

        card_layout.addWidget(app_title)
        card_layout.addWidget(version)
        card_layout.addWidget(description)
        card_layout.addWidget(technologies)
        card_layout.addWidget(debug_status)

        layout.addWidget(card)
        layout.addStretch()

        self.tabs.addTab(page, "About")
