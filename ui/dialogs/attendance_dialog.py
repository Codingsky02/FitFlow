
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QComboBox,
    QTextEdit, QPushButton, QHBoxLayout, QMessageBox,
    QLabel,
)

class AttendanceDialog(QDialog):
    def __init__(self, api_client, parent=None):
        super().__init__(parent)

        self.api_client = api_client

        self.setWindowTitle("Member Check-in")
        self.setMinimumWidth(420)

        self._build_ui()
        self._load_members()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("Check-in Member")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #172033;"
        )
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)

        self.member_combo = QComboBox()
        self.member_combo.setMinimumHeight(38)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
            "Optional attendance notes..."
        )
        self.notes_input.setMaximumHeight(90)

        form.addRow("Select Member:", self.member_combo)
        form.addRow("Notes:", self.notes_input)
        layout.addLayout(form)

        buttons = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel")
        self.save_button = QPushButton("Check In")

        self.save_button.setStyleSheet(
            "background-color: #315efb; color: white; "
            "font-weight: bold; padding: 9px 18px; border-radius: 6px;"
        )

        self.cancel_button.clicked.connect(self.reject)
        self.save_button.clicked.connect(self._check_in)

        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.save_button)
        layout.addLayout(buttons)

    def _load_members(self):
        try:
            members = self.api_client.get(
                "/members/",
                params={
                    "active_only": True,
                    "limit": 200,
                    "offset": 0,
                },
            ) or []

            self.member_combo.clear()

            for member in members:
                self.member_combo.addItem(
                    f"{member['full_name']} (ID: {member['id']})",
                    member["id"],
                )

            if not members:
                self.member_combo.addItem(
                    "No active members found", None
                )
                self.save_button.setEnabled(False)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load members:\n{error}",
            )
            self.save_button.setEnabled(False)

    def _check_in(self):
        member_id = self.member_combo.currentData()

        if member_id is None:
            QMessageBox.warning(
                self,
                "No Member",
                "Please select an active member.",
            )
            return

        notes = self.notes_input.toPlainText().strip()

        try:
            attendance = self.api_client.post(
                "/attendance/check-in",
                json={
                    "member_id": member_id,
                    "notes": notes or None,
                },
            )

            QMessageBox.information(
                self,
                "Check-in Successful",
                "Member checked in successfully.\n"
                f"Attendance ID: {attendance['id']}",
            )

            self.accept()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Check-in Failed",
                str(error),
            )
