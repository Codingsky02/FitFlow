from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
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
from services.settings_service import (
    get_gym_settings,
    save_gym_settings,
)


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

        self.owner_name = QLineEdit()
        self.owner_name.setPlaceholderText("Enter owner or manager name")

        self.gym_phone = QLineEdit()
        self.gym_phone.setPlaceholderText("Enter phone number")

        self.gym_email = QLineEdit()
        self.gym_email.setPlaceholderText("Enter email address")

        self.gym_address = QTextEdit()
        self.gym_address.setPlaceholderText("Enter gym address")
        self.gym_address.setMaximumHeight(90)

        self.currency = QLineEdit()
        self.currency.setPlaceholderText("INR")

        self.timezone = QLineEdit()
        self.timezone.setPlaceholderText("Asia/Kolkata")

        form.addWidget(title, 0, 0, 1, 2)

        form.addWidget(QLabel("Gym Name"), 1, 0)
        form.addWidget(self.gym_name, 1, 1)

        form.addWidget(QLabel("Owner / Manager"), 2, 0)
        form.addWidget(self.owner_name, 2, 1)

        form.addWidget(QLabel("Phone"), 3, 0)
        form.addWidget(self.gym_phone, 3, 1)

        form.addWidget(QLabel("Email"), 4, 0)
        form.addWidget(self.gym_email, 4, 1)

        form.addWidget(QLabel("Address"), 5, 0)
        form.addWidget(self.gym_address, 5, 1)

        form.addWidget(QLabel("Currency"), 6, 0)
        form.addWidget(self.currency, 6, 1)

        form.addWidget(QLabel("Timezone"), 7, 0)
        form.addWidget(self.timezone, 7, 1)

        layout.addWidget(card)

        info = QLabel("Your gym profile is saved permanently in the database.")
        info.setWordWrap(True)
        info.setStyleSheet("color: #16834a;")

        layout.addWidget(info)

        self.save_button = QPushButton("Save Gym Profile")
        self.save_button.setObjectName("primaryButton")
        self.save_button.clicked.connect(self.save_profile)

        layout.addWidget(self.save_button)
        layout.addStretch()

        self.tabs.addTab(page, "Gym Profile")

    def _load_profile(self):
        try:
            settings = get_gym_settings()

            self.gym_name.setText(settings["gym_name"])
            self.owner_name.setText(settings["owner_name"])
            self.gym_phone.setText(settings["phone"])
            self.gym_email.setText(settings["email"])
            self.gym_address.setPlainText(settings["address"])
            self.currency.setText(settings["currency"])
            self.timezone.setText(settings["timezone"])

        except Exception as error:
            QMessageBox.warning(
                self,
                "Settings Error",
                f"Could not load gym settings:\n{error}",
            )

    def save_profile(self):
        self.save_button.setEnabled(False)
        self.save_button.setText("Saving...")

        try:
            save_gym_settings(
                gym_name=self.gym_name.text(),
                owner_name=self.owner_name.text(),
                phone=self.gym_phone.text(),
                email=self.gym_email.text(),
                address=self.gym_address.toPlainText(),
                currency=self.currency.text(),
                timezone=self.timezone.text(),
            )

            QMessageBox.information(
                self,
                "Settings Saved",
                "Gym profile has been saved successfully.",
            )

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Validation Error",
                str(error),
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Save Error",
                f"Could not save gym settings:\n{error}",
            )

        finally:
            self.save_button.setEnabled(True)
            self.save_button.setText("Save Gym Profile")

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
            test_connection()

            self.database_status.setText("Connection successful")
            self.database_status.setStyleSheet(
                "color: #16834a; font-size: 16px; " "font-weight: bold;"
            )

            QMessageBox.information(
                self,
                "Database Connected",
                "FitFlow successfully connected to TiDB.",
            )

        except Exception as error:
            self.database_status.setText("Connection failed")
            self.database_status.setStyleSheet(
                "color: #c0392b; font-size: 16px; " "font-weight: bold;"
            )

            QMessageBox.critical(
                self,
                "Database Error",
                f"Could not connect to TiDB:\n{error}",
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
