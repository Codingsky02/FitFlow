
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
)

from api_client import AuthManager, APIError


class LoginDialog(QDialog):
    def __init__(self, auth_manager: AuthManager, parent=None):
        super().__init__(parent)

        self.auth_manager = auth_manager

        self.setWindowTitle("FitFlow - Admin Login")
        self.setMinimumWidth(380)
        self.setModal(True)

        layout = QVBoxLayout(self)

        title = QLabel("Welcome to FitFlow")
        title.setStyleSheet(
            "font-size: 22px; font-weight: bold; padding-bottom: 10px;"
        )

        subtitle = QLabel("Sign in with your administrator account.")

        form = QFormLayout()

        self.identifier_input = QLineEdit()
        self.identifier_input.setPlaceholderText("Username or email")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.password_input.returnPressed.connect(self.handle_login)

        form.addRow("Username / Email:", self.identifier_input)
        form.addRow("Password:", self.password_input)

        self.login_button = QPushButton("Sign In")
        self.login_button.clicked.connect(self.handle_login)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(12)
        layout.addLayout(form)
        layout.addSpacing(12)
        layout.addWidget(self.login_button)

    def handle_login(self):
        identifier = self.identifier_input.text().strip()
        password = self.password_input.text()

        if not identifier or not password:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Please enter both username/email and password.",
            )
            return

        self.login_button.setEnabled(False)
        self.login_button.setText("Signing in...")

        try:
            self.auth_manager.login(identifier, password)

        except APIError as error:
            QMessageBox.warning(
                self,
                "Login Failed",
                str(error),
            )
            self.password_input.clear()
            self.password_input.setFocus()

        except Exception:
            QMessageBox.critical(
                self,
                "Error",
                "An unexpected error occurred during login.",
            )

        else:
            self.accept()

        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText("Sign In")
