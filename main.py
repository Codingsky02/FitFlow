
import sys

from PySide6.QtWidgets import QApplication, QDialog

from api_client import APIClient, AuthManager
from ui.dialogs.login_dialog import LoginDialog
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FitFlow")

    api = APIClient()
    auth = AuthManager(api)

    try:
        login_dialog = LoginDialog(auth)

        if login_dialog.exec() != QDialog.DialogCode.Accepted:
            return

        window = MainWindow(
            api_client=api,
            auth_manager=auth,
        )

        window.show()

        sys.exit(app.exec())

    finally:
        auth.logout()
        api.close()


if __name__ == "__main__":
    main()
