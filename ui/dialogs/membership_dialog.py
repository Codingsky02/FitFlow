
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QDateEdit,
    QLineEdit,
    QLabel,
    QPushButton,
    QHBoxLayout,
    QMessageBox,
)
from PySide6.QtCore import QDate

from services.member_service import get_all_members
from services.plan_service import get_all_plans
from services.membership_service import create_membership


class MembershipDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Create Membership")
        self.setMinimumWidth(430)

        self.members = []
        self.plans = []

        self._build_ui()
        self._load_options()

        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QLabel {
                color: #334155;
                font-size: 13px;
            }
            QLineEdit, QComboBox, QDateEdit {
                background-color: #F8FAFC;
                color: #202938;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #2563EB;
            }
            QPushButton {
                background-color: #E8EDF7;
                color: #334155;
                border: none;
                border-radius: 7px;
                padding: 9px 18px;
            }
            QPushButton#PrimaryButton {
                background-color: #2563EB;
                color: white;
                font-weight: bold;
            }
        """)

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.member_combo = QComboBox()
        self.plan_combo = QComboBox()

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd MMM yyyy")
        self.start_date.setDate(QDate.currentDate())

        self.discount_input = QLineEdit()
        self.discount_input.setPlaceholderText(
            "Leave blank to use plan discount"
        )

        self.discount_hint = QLabel(
            "Optional: Enter a fixed discount amount in ₹."
        )
        self.discount_hint.setWordWrap(True)

        form.addRow("Member:", self.member_combo)
        form.addRow("Membership Plan:", self.plan_combo)
        form.addRow("Start Date:", self.start_date)
        form.addRow("Discount Amount (₹):", self.discount_input)
        form.addRow("", self.discount_hint)

        layout.addLayout(form)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        save_button = QPushButton("Create Membership")
        save_button.setObjectName("PrimaryButton")

        cancel_button.clicked.connect(self.reject)
        save_button.clicked.connect(self._create)

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def _load_options(self):
        try:
            self.members = get_all_members(active_only=True)
            self.plans = get_all_plans(active_only=True)

            for member in self.members:
                self.member_combo.addItem(
                    f"{member.full_name} (ID: {member.id})",
                    member.id
                )

            for plan in self.plans:
                self.plan_combo.addItem(
                    f"{plan.name} - ₹{plan.price} "
                    f"({plan.duration_days} days)",
                    plan.id
                )

            if not self.members:
                self.member_combo.addItem("No active members available")

            if not self.plans:
                self.plan_combo.addItem("No active plans available")

        except Exception as error:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load members and plans:\n{error}"
            )

    def _create(self):
        member_id = self.member_combo.currentData()
        plan_id = self.plan_combo.currentData()

        if member_id is None or plan_id is None:
            QMessageBox.warning(
                self,
                "Missing Information",
                "An active member and an active plan are required."
            )
            return

        discount_text = self.discount_input.text().strip()
        discount_amount = None

        if discount_text:
            try:
                discount_amount = Decimal(discount_text)

                if not discount_amount.is_finite() or discount_amount < 0:
                    raise ValueError("Discount must be a valid non-negative amount.")

            except (InvalidOperation, ValueError) as error:
                QMessageBox.warning(
                    self,
                    "Invalid Discount",
                    str(error) or "Enter a valid discount amount."
                )
                return

        try:
            start_date = self.start_date.date().toPython()

            create_membership(
                member_id=member_id,
                plan_id=plan_id,
                start_date=start_date,
                discount_amount=discount_amount,
            )

            QMessageBox.information(
                self,
                "Success",
                "Membership created successfully."
            )

            self.accept()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Creation Failed",
                f"Could not create membership:\n{error}"
            )
