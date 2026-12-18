
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QHBoxLayout,
    QMessageBox,
)

from ui.dialogs import payment_dialog as _payment_dialog_module


class PaymentDialog(QDialog):

    def __init__(self, api_client, parent=None):
        super().__init__(parent)

        self.api_client = api_client
        self.members = []

        self.setWindowTitle("Record Payment")
        self.setMinimumWidth(450)

        self._build_ui()
        self._load_members()

        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QLabel {
                color: #334155;
                font-size: 13px;
            }
            QLineEdit, QComboBox, QPlainTextEdit {
                background-color: #F8FAFC;
                color: #202938;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
            }
            QLineEdit:focus, QComboBox:focus,
            QPlainTextEdit:focus {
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
        self.member_combo.currentIndexChanged.connect(
            self._load_memberships
        )

        self.membership_combo = QComboBox()

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Example: 900.00")

        self.method_combo = QComboBox()
        self.method_combo.addItem("Cash", "cash")
        self.method_combo.addItem("UPI", "upi")
        self.method_combo.addItem("Card", "card")
        self.method_combo.addItem(
            "Bank Transfer", "bank_transfer"
        )
        self.method_combo.addItem("Online", "online")

        self.status_combo = QComboBox()
        self.status_combo.addItem("Completed", "completed")
        self.status_combo.addItem("Pending", "pending")
        self.status_combo.addItem("Failed", "failed")
        self.status_combo.addItem("Refunded", "refunded")

        self.reference_input = QLineEdit()
        self.reference_input.setPlaceholderText(
            "Optional transaction reference"
        )

        self.notes_input = QPlainTextEdit()
        self.notes_input.setPlaceholderText("Optional payment notes")
        self.notes_input.setMaximumHeight(85)

        form.addRow("Member:", self.member_combo)
        form.addRow("Membership:", self.membership_combo)
        form.addRow("Amount (₹):", self.amount_input)
        form.addRow("Payment Method:", self.method_combo)
        form.addRow("Payment Status:", self.status_combo)
        form.addRow("Transaction Reference:", self.reference_input)
        form.addRow("Notes:", self.notes_input)

        layout.addLayout(form)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        save_button = QPushButton("Record Payment")
        save_button.setObjectName("PrimaryButton")

        cancel_button.clicked.connect(self.reject)
        save_button.clicked.connect(self._save_payment)

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def _load_members(self):
        try:
            self.members = self.api_client.get(
                "/members/",
                params={
                    "active_only": True,
                    "limit": 200,
                    "offset": 0,
                },
            ) or []

            self.member_combo.blockSignals(True)
            self.member_combo.clear()

            for member in self.members:
                self.member_combo.addItem(
                    f"{member['full_name']} (ID: {member['id']})",
                    member["id"],
                )

            self.member_combo.blockSignals(False)

            if not self.members:
                self.member_combo.addItem(
                    "No active members available"
                )
                self.member_combo.setEnabled(False)
                self.membership_combo.setEnabled(False)
                return

            self._load_memberships()

        except Exception as error:
            self.member_combo.blockSignals(False)
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load members:\n{error}",
            )
            self.reject()

    def _load_memberships(self, *args):
        self.membership_combo.clear()

        member_id = self.member_combo.currentData()

        if member_id is None:
            self.membership_combo.addItem(
                "No membership available"
            )
            return

        try:
            memberships = self.api_client.get(
                f"/memberships/member/{member_id}"
            ) or []

            for membership in memberships:
                self.membership_combo.addItem(
                    f"Membership #{membership['id']} | "
                    f"₹{membership['final_price']} | "
                    f"{membership['status'].title()}",
                    membership["id"],
                )

            if not memberships:
                self.membership_combo.addItem(
                    "No memberships available"
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load memberships:\n{error}",
            )

    def _save_payment(self):
        member_id = self.member_combo.currentData()
        membership_id = self.membership_combo.currentData()

        if member_id is None or membership_id is None:
            QMessageBox.warning(
                self,
                "Missing Information",
                "Select a member and membership.",
            )
            return

        try:
            amount_text = self.amount_input.text().strip()
            amount = Decimal(amount_text)

            if not amount.is_finite() or amount <= 0:
                raise ValueError(
                    "Amount must be greater than zero."
                )

            if amount.as_tuple().exponent < -2:
                raise ValueError(
                    "Amount can have at most 2 decimal places."
                )

        except (InvalidOperation, ValueError) as error:
            QMessageBox.warning(
                self,
                "Invalid Amount",
                str(error) or "Enter a valid positive payment amount.",
            )
            return

        payload = {
            "member_id": member_id,
            "membership_id": membership_id,
            "amount": str(amount),
            "payment_method": self.method_combo.currentData(),
            "payment_status": self.status_combo.currentData(),
            "transaction_reference": (
                self.reference_input.text().strip() or None
            ),
            "notes": self.notes_input.toPlainText().strip() or None,
        }

        try:
            payment = self.api_client.post(
                "/payments/",
                json=payload,
            )

            QMessageBox.information(
                self,
                "Payment Recorded",
                f"Payment #{payment['id']} recorded successfully.",
            )

            self.accept()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Payment Failed",
                f"Could not record payment:\n{error}",
            )
