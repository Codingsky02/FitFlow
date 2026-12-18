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
    QInputDialog,
    QHeaderView,
    QAbstractItemView,
)
from PySide6.QtCore import Qt

from ui.dialogs.membership_dialog import MembershipDialog


class MembershipsPage(QWidget):

    STATUSES = [
        "pending",
        "active",
        "frozen",
        "expired",
        "cancelled",
    ]

    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.membership_rows = []

        self._build_ui()
        self.load_memberships()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        header = QHBoxLayout()
        title_layout = QVBoxLayout()

        title = QLabel("Membership Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Manage subscriptions, membership plans and renewals."
        )
        subtitle.setObjectName("PageSubtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        self.add_button = QPushButton("+ Create Membership")
        self.add_button.setObjectName("PrimaryButton")
        self.add_button.clicked.connect(self.open_create_dialog)

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.add_button)

        main_layout.addLayout(header)

        filters = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by member, plan or membership ID..."
        )
        self.search_input.textChanged.connect(self.apply_search)

        self.status_filter = QComboBox()
        self.status_filter.addItem("All Statuses", None)

        for status in self.STATUSES:
            self.status_filter.addItem(status.title(), status)

        self.status_filter.currentIndexChanged.connect(
            self.load_memberships
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.load_memberships)

        filters.addWidget(self.search_input, 1)
        filters.addWidget(self.status_filter)
        filters.addWidget(self.refresh_button)

        main_layout.addLayout(filters)

        self.table = QTableWidget()
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Member",
            "Plan",
            "Start Date",
            "End Date",
            "Final Price",
            "Status",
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

        self.count_label = QLabel("Memberships: 0")

        actions.addWidget(self.status_button)
        actions.addStretch()
        actions.addWidget(self.count_label)

        main_layout.addLayout(actions)

    def load_memberships(self, *args):
        try:
            status = self.status_filter.currentData()

            params = {
                "limit": 200,
                "offset": 0,
            }

            if status:
                params["status"] = status

            memberships = self.api_client.get(
                "/memberships/",
                params=params,
            ) or []

            # Fetch related names through APIs.
            members = self.api_client.get(
                "/members/",
                params={
                    "active_only": False,
                    "limit": 200,
                    "offset": 0,
                },
            ) or []

            plans = self.api_client.get(
                "/plans/",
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

            plan_names = {
                plan["id"]: plan["name"]
                for plan in plans
            }

            self.membership_rows = []

            for membership in memberships:
                self.membership_rows.append({
                    "membership": membership,
                    "member_name": member_names.get(
                        membership["member_id"],
                        "Unknown Member",
                    ),
                    "plan_name": plan_names.get(
                        membership["plan_id"],
                        "Unknown Plan",
                    ),
                })

            self._populate_table()

        except Exception as error:
            QMessageBox.critical(
                self,
                "API Loading Error",
                f"Could not load memberships:\n{error}",
            )

    @staticmethod
    def format_date(value):
        from datetime import date

        if isinstance(value, date):
            return value.strftime("%d %b %Y")

        try:
            return date.fromisoformat(str(value)).strftime(
                "%d %b %Y"
            )
        except (ValueError, TypeError):
            return str(value)

    def _populate_table(self):
        self.table.setRowCount(0)

        for row_data in self.membership_rows:
            membership = row_data["membership"]

            row = self.table.rowCount()
            self.table.insertRow(row)

            final_price = Decimal(
                str(membership["final_price"])
            )

            values = [
                str(membership["id"]),
                row_data["member_name"],
                row_data["plan_name"],
                self.format_date(membership["start_date"]),
                self.format_date(membership["end_date"]),
                f"₹{final_price:,.2f}",
                membership["status"].title(),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | Qt.AlignmentFlag.AlignLeft
                )

                self.table.setItem(row, column, item)

        self.apply_search()

    def apply_search(self):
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
            f"Showing: {visible_count} / "
            f"{len(self.membership_rows)}"
        )

    def open_create_dialog(self):
        dialog = MembershipDialog(
            self.api_client,
            self,
        )

        if dialog.exec():
            self.load_memberships()

    def update_selected_status(self):
        selected_rows = (
            self.table.selectionModel().selectedRows()
        )

        if not selected_rows:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a membership first.",
            )
            return

        row = selected_rows[0].row()

        membership_id = int(
            self.table.item(row, 0).text()
        )

        current_status = (
            self.table.item(row, 6).text().lower()
        )

        new_status, accepted = QInputDialog.getItem(
            self,
            "Update Membership Status",
            "Select the new status:",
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
            f"Change membership #{membership_id} "
            f"from {current_status} to {new_status}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.api_client.patch(
                f"/memberships/{membership_id}/status",
                json={"status": new_status},
            )

            QMessageBox.information(
                self,
                "Success",
                "Membership status updated successfully.",
            )

            self.load_memberships()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Update Failed",
                f"Could not update membership status:\n{error}",
            )