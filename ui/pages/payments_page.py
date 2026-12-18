
from decimal import Decimal

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView,
    QAbstractItemView,
    QInputDialog,
)
from PySide6.QtCore import Qt

from ui.dialogs.payment_dialog import PaymentDialog


class PaymentsPage(QWidget):

    STATUSES = [
        "pending",
        "completed",
        "failed",
        "refunded",
    ]

    METHODS = [
        "cash",
        "upi",
        "card",
        "bank_transfer",
        "online",
    ]

    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.payment_rows = []

        self._build_ui()
        self.load_payments()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        header = QHBoxLayout()
        title_layout = QVBoxLayout()

        title = QLabel("Payments Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Record payments and track gym transactions."
        )
        subtitle.setObjectName("PageSubtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        self.add_button = QPushButton("+ Record Payment")
        self.add_button.setObjectName("PrimaryButton")
        self.add_button.clicked.connect(self.open_payment_dialog)

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.add_button)

        main_layout.addLayout(header)

        summary_layout = QHBoxLayout()

        summary_card = QWidget()
        summary_card.setObjectName("Card")

        card_layout = QVBoxLayout(summary_card)

        card_title = QLabel("Total Received")
        card_title.setObjectName("CardTitle")

        self.total_received_label = QLabel("₹0.00")
        self.total_received_label.setObjectName("CardValue")

        card_layout.addWidget(card_title)
        card_layout.addWidget(self.total_received_label)

        summary_layout.addWidget(summary_card)
        summary_layout.addStretch()

        main_layout.addLayout(summary_layout)

        filters = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by payment ID, member or reference..."
        )
        self.search_input.textChanged.connect(self.apply_search)

        self.status_filter = QComboBox()
        self.status_filter.addItem("All Statuses", None)

        for status in self.STATUSES:
            self.status_filter.addItem(status.title(), status)

        self.status_filter.currentIndexChanged.connect(
            self.load_payments
        )

        self.method_filter = QComboBox()
        self.method_filter.addItem("All Methods", None)

        for method in self.METHODS:
            self.method_filter.addItem(
                method.replace("_", " ").title(),
                method,
            )

        self.method_filter.currentIndexChanged.connect(
            self.load_payments
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.load_payments)

        filters.addWidget(self.search_input, 1)
        filters.addWidget(self.status_filter)
        filters.addWidget(self.method_filter)
        filters.addWidget(self.refresh_button)

        main_layout.addLayout(filters)

        self.table = QTableWidget()
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "Payment ID",
            "Member",
            "Target",
            "Amount",
            "Method",
            "Status",
            "Reference",
        ])

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.setAlternatingRowColors(True)

        main_layout.addWidget(self.table)

        actions = QHBoxLayout()

        self.status_button = QPushButton("Update Selected Status")
        self.status_button.clicked.connect(
            self.update_selected_status
        )

        self.count_label = QLabel("Payments: 0")

        actions.addWidget(self.status_button)
        actions.addStretch()
        actions.addWidget(self.count_label)

        main_layout.addLayout(actions)

    def load_payments(self, *args):
        try:
            payments = self.api_client.get(
                "/payments/",
                params={
                    "limit": 200,
                    "offset": 0,
                },
            ) or []

            members = self.api_client.get(
                "/members/",
                params={
                    "active_only": False,
                    "limit": 200,
                    "offset": 0,
                },
            ) or []

            member_names = {
                member["id"]: member["full_name"]
                for member in members
            }

            status = self.status_filter.currentData()
            method = self.method_filter.currentData()

            self.payment_rows = []

            for payment in payments:
                if status and payment["payment_status"] != status:
                    continue

                if method and payment["payment_method"] != method:
                    continue

                member_name = member_names.get(
                    payment["member_id"],
                    f"Unknown Member (ID: {payment['member_id']})",
                )

                if payment.get("membership_id") is not None:
                    target = (
                        f"Membership #{payment['membership_id']}"
                    )
                elif payment.get(
                    "personal_training_subscription_id"
                ) is not None:
                    target = (
                        "PT Subscription #"
                        f"{payment['personal_training_subscription_id']}"
                    )
                else:
                    target = "Unlinked Payment"

                self.payment_rows.append({
                    "payment": payment,
                    "member_name": member_name,
                    "target": target,
                })

            self._populate_table()
            self._update_summary()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load payments:\n{error}",
            )

    def _populate_table(self):
        self.table.setRowCount(0)

        for row_data in self.payment_rows:
            payment = row_data["payment"]

            row = self.table.rowCount()
            self.table.insertRow(row)

            amount = Decimal(str(payment["amount"]))

            values = [
                str(payment["id"]),
                row_data["member_name"],
                row_data["target"],
                f"₹{amount:,.2f}",
                payment["payment_method"].replace(
                    "_", " "
                ).title(),
                payment["payment_status"].title(),
                payment.get("transaction_reference") or "-",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | Qt.AlignmentFlag.AlignLeft
                )
                self.table.setItem(row, column, item)

        self.apply_search()

    def _update_summary(self):
        try:
            result = self.api_client.get(
                "/payments/analytics/total-received"
            )

            total = Decimal(
                str(result.get("total_received", 0))
            )

            self.total_received_label.setText(
                f"₹{total:,.2f}"
            )

        except Exception as error:
            self.total_received_label.setText("Unavailable")
            print(f"Payment summary error: {error}")

    def apply_search(self, *args):
        search_text = self.search_input.text().strip().lower()
        visible_count = 0

        for row in range(self.table.rowCount()):
            row_text = " ".join(
                self.table.item(row, column).text().lower()
                for column in range(self.table.columnCount())
                if self.table.item(row, column) is not None
            )

            matches = search_text in row_text
            self.table.setRowHidden(row, not matches)

            if matches:
                visible_count += 1

        self.count_label.setText(
            f"Showing: {visible_count} / {len(self.payment_rows)}"
        )

    def open_payment_dialog(self):
        dialog = PaymentDialog(self.api_client, self)

        if dialog.exec() == PaymentDialog.DialogCode.Accepted:
            self.load_payments()

    def update_selected_status(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a payment first.",
            )
            return

        row = selected_rows[0].row()
        payment_id = int(self.table.item(row, 0).text())
        current_status = self.table.item(row, 5).text().lower()

        new_status, accepted = QInputDialog.getItem(
            self,
            "Update Payment Status",
            "Select new status:",
            self.STATUSES,
            self.STATUSES.index(current_status),
            False,
        )

        if not accepted or not new_status:
            return

        if new_status == current_status:
            return

        confirmation = QMessageBox.question(
            self,
            "Confirm Status Change",
            f"Change payment #{payment_id} "
            f"from {current_status} to {new_status}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.patch(
                f"/payments/{payment_id}/status",
                json={"payment_status": new_status},
            )

            QMessageBox.information(
                self,
                "Success",
                "Payment status updated successfully.",
            )

            self.load_payments()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Update Failed",
                f"Could not update payment:\n{error}",
            )
