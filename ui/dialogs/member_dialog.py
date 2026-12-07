
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QDateEdit,
    QCheckBox,
    QPlainTextEdit,
    QDialogButtonBox,
)
from PySide6.QtCore import QDate


class MemberDialog(QDialog):
    def __init__(self, parent=None, member=None):
        super().__init__(parent)

        self.member = member

        self.setWindowTitle(
            "Edit Member" if member else "Add New Member"
        )
        self.setMinimumWidth(430)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setMaxLength(100)
        self.name_input.setPlaceholderText("Enter full name")

        self.phone_input = QLineEdit()
        self.phone_input.setMaxLength(20)
        self.phone_input.setPlaceholderText("Enter phone")

        self.email_input = QLineEdit()
        self.email_input.setMaxLength(255)
        self.email_input.setPlaceholderText("Enter email")

        self.gender_input = QComboBox()
        self.gender_input.setEditable(True)
        self.gender_input.addItems([
            "",
            "Male",
            "Female",
            "Other",
        ])

        self.dob_checkbox = QCheckBox("Set date of birth")

        self.dob_input = QDateEdit()
        self.dob_input.setCalendarPopup(True)
        self.dob_input.setDisplayFormat("dd MMM yyyy")
        self.dob_input.setDate(QDate.currentDate())
        self.dob_input.setMaximumDate(QDate.currentDate())
        self.dob_input.setEnabled(False)

        self.dob_checkbox.toggled.connect(
            self.dob_input.setEnabled
        )

        self.address_input = QPlainTextEdit()
        self.address_input.setMaximumHeight(85)

        form.addRow("Full Name *", self.name_input)
        form.addRow("Phone *", self.phone_input)
        form.addRow("Email", self.email_input)
        form.addRow("Gender", self.gender_input)
        form.addRow("Date of Birth", self.dob_checkbox)
        form.addRow("", self.dob_input)
        form.addRow("Address", self.address_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        if member:
            self.load_member()

    def load_member(self):
        self.name_input.setText(self.member.full_name or "")
        self.phone_input.setText(self.member.phone or "")
        self.email_input.setText(self.member.email or "")
        self.gender_input.setCurrentText(
            self.member.gender or ""
        )
        self.address_input.setPlainText(
            self.member.address or ""
        )

        if self.member.date_of_birth:
            self.dob_checkbox.setChecked(True)
            dob = self.member.date_of_birth

            self.dob_input.setDate(
                QDate(dob.year, dob.month, dob.day)
            )

    def get_data(self):
        dob = None

        if self.dob_checkbox.isChecked():
            dob = self.dob_input.date().toPython()

        return {
            "full_name": self.name_input.text().strip(),
            "phone": self.phone_input.text().strip(),
            "email": self.email_input.text().strip() or None,
            "gender": self.gender_input.currentText().strip() or None,
            "date_of_birth": dob,
            "address": self.address_input.toPlainText().strip() or None,
        }

