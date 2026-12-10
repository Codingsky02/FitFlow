
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QDialogButtonBox,
    QMessageBox,
)


class TrainerDialog(QDialog):
    def __init__(self, parent=None, trainer=None):
        super().__init__(parent)

        self.trainer = trainer

        self.setWindowTitle(
            "Edit Trainer" if trainer else "Add New Trainer"
        )
        self.setMinimumWidth(430)

        # Dialog styling - Light Theme
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }

            QDialog QLabel {
                color: #334155;
                font-size: 13px;
            }

            QDialog QLineEdit {
                background-color: #F8FAFC;
                color: #202938;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
                selection-background-color: #BFDBFE;
                selection-color: #172033;
            }

            QDialog QLineEdit:focus {
                border: 1px solid #2563EB;
                background-color: #FFFFFF;
            }

            QDialogButtonBox QPushButton {
                background-color: #E8EDF7;
                color: #334155;
                border: none;
                border-radius: 7px;
                padding: 9px 20px;
                min-width: 75px;
                font-weight: bold;
            }

            QDialogButtonBox QPushButton:hover {
                background-color: #DCE7FF;
            }
        """)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Full Name
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(100)
        self.name_input.setPlaceholderText("Enter full name")

        # Phone
        self.phone_input = QLineEdit()
        self.phone_input.setMaxLength(20)
        self.phone_input.setPlaceholderText("Enter phone number")

        # Email
        self.email_input = QLineEdit()
        self.email_input.setMaxLength(255)
        self.email_input.setPlaceholderText(
            "Enter email (optional)"
        )

        # Specialization
        self.specialization_input = QLineEdit()
        self.specialization_input.setMaxLength(150)
        self.specialization_input.setPlaceholderText(
            "e.g. Strength Training"
        )

        # Monthly Salary
        self.salary_input = QLineEdit()
        self.salary_input.setPlaceholderText(
            "e.g. 25000 (optional)"
        )

        # Form Layout
        form.addRow("Full Name *", self.name_input)
        form.addRow("Phone *", self.phone_input)
        form.addRow("Email", self.email_input)
        form.addRow("Specialization", self.specialization_input)
        form.addRow("Monthly Salary", self.salary_input)

        layout.addLayout(form)

        # Save and Cancel Buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        # Load existing trainer data
        if trainer:
            self.load_trainer()

    def load_trainer(self):
        self.name_input.setText(
            self.trainer.full_name or ""
        )

        self.phone_input.setText(
            self.trainer.phone or ""
        )

        self.email_input.setText(
            self.trainer.email or ""
        )

        self.specialization_input.setText(
            self.trainer.specialization or ""
        )

        if self.trainer.salary is not None:
            self.salary_input.setText(
                str(self.trainer.salary)
            )

    def get_data(self):
        salary_text = self.salary_input.text().strip()
        salary = Decimal(salary_text) if salary_text else None

        return {
            "full_name": self.name_input.text().strip(),
            "phone": self.phone_input.text().strip(),
            "email": self.email_input.text().strip() or None,
            "specialization": (
                self.specialization_input.text().strip() or None
            ),
            "salary": salary,
        }

    def validate_and_accept(self):
        # Validate Full Name
        if not self.name_input.text().strip():
            QMessageBox.warning(
                self,
                "Validation Error",
                "Full name is required."
            )
            return

        # Validate Phone
        if not self.phone_input.text().strip():
            QMessageBox.warning(
                self,
                "Validation Error",
                "Phone number is required."
            )
            return

        # Validate Salary
        salary_text = self.salary_input.text().strip()

        if salary_text:
            try:
                salary = Decimal(salary_text)

                if not salary.is_finite() or salary < 0:
                    raise InvalidOperation

            except (InvalidOperation, ValueError):
                QMessageBox.warning(
                    self,
                    "Validation Error",
                    "Salary must be a valid non-negative number."
                )
                return

        self.accept()
