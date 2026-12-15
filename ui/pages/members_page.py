
from datetime import date
from types import SimpleNamespace

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QComboBox,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)

from PySide6.QtCore import Qt

from api_client import APIClient, APIError
from ui.dialogs.member_dialog import MemberDialog


class MembersPage(QWidget):

    def __init__(self, api_client: APIClient):
        super().__init__()

        self.api_client = api_client
        self.members = []

        self.setup_ui()
        self.load_members()

    # ========================================================
    # UI
    # ========================================================

    def setup_ui(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        title = QLabel("Members Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Register, search and manage gym members."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search name, phone or email..."
        )
        self.search_input.textChanged.connect(
            self.load_members
        )

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("Active Members", True)
        self.filter_combo.addItem("All Members", False)
        self.filter_combo.currentIndexChanged.connect(
            self.load_members
        )

        add_button = QPushButton("+ Add Member")
        add_button.setObjectName("PrimaryButton")
        add_button.clicked.connect(self.add_member)

        edit_button = QPushButton("Edit Selected")
        edit_button.clicked.connect(self.edit_member)

        deactivate_button = QPushButton("Deactivate")
        deactivate_button.clicked.connect(
            self.deactivate_member
        )

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_members)

        toolbar.addWidget(self.search_input, 3)
        toolbar.addWidget(self.filter_combo)
        toolbar.addWidget(add_button)
        toolbar.addWidget(edit_button)
        toolbar.addWidget(deactivate_button)
        toolbar.addWidget(refresh_button)

        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(7)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Full Name",
            "Phone",
            "Email",
            "Gender",
            "Date of Birth",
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

        layout.addWidget(self.table)

        self.count_label = QLabel()
        self.count_label.setObjectName("PageSubtitle")

        layout.addWidget(self.count_label)

    # ========================================================
    # HELPERS
    # ========================================================

    @staticmethod
    def format_date(value):

        if not value:
            return "-"

        try:
            parsed = date.fromisoformat(str(value)[:10])
            return parsed.strftime("%d %b %Y")
        except (ValueError, TypeError):
            return str(value)

    @staticmethod
    def dialog_member(member_data):

        data = dict(member_data)

        dob = data.get("date_of_birth")

        if dob:
            data["date_of_birth"] = date.fromisoformat(
                str(dob)[:10]
            )

        return SimpleNamespace(**data)

    def get_selected_id(self):

        rows = self.table.selectionModel().selectedRows()

        if not rows:
            return None

        row = rows[0].row()

        item = self.table.item(row, 0)

        if item is None:
            return None

        return int(item.text())

    def show_api_error(self, title, error):

        QMessageBox.warning(
            self,
            title,
            str(error),
        )

    # ========================================================
    # LOAD MEMBERS
    # ========================================================

    def load_members(self, *args):

        try:

            search = self.search_input.text().strip()
            active_only = self.filter_combo.currentData()

            if search:

                members = self.api_client.get(
                    "/members/search",
                    params={
                        "q": search,
                        "active_only": active_only,
                    },
                )

            else:

                members = self.api_client.get(
                    "/members/",
                    params={
                        "active_only": active_only,
                        "limit": 200,
                        "offset": 0,
                    },
                )

            self.members = members or []

            self.table.setRowCount(len(self.members))

            for row, member in enumerate(self.members):

                values = [
                    member.get("id", ""),
                    member.get("full_name", ""),
                    member.get("phone", ""),
                    member.get("email") or "-",
                    member.get("gender") or "-",
                    self.format_date(
                        member.get("date_of_birth")
                    ),
                    (
                        "Active"
                        if member.get("is_active")
                        else "Inactive"
                    ),
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.table.setItem(row, column, item)

            self.count_label.setText(
                f"Showing {len(self.members)} member(s)"
            )

        except APIError as error:

            self.show_api_error(
                "Unable to Load Members",
                error,
            )

        except Exception as error:

            self.show_api_error(
                "Unexpected Error",
                error,
            )

    # ========================================================
    # ADD MEMBER
    # ========================================================

    def add_member(self):

        dialog = MemberDialog(self)

        if dialog.exec() != MemberDialog.DialogCode.Accepted:
            return

        try:

            data = dialog.get_data()

            if data.get("date_of_birth"):
                data["date_of_birth"] = (
                    data["date_of_birth"].isoformat()
                )

            member = self.api_client.post(
                "/members/",
                json=data,
            )

            QMessageBox.information(
                self,
                "Success",
                f"{member['full_name']} created successfully.",
            )

            self.search_input.clear()
            self.filter_combo.setCurrentIndex(0)
            self.load_members()

        except APIError as error:

            self.show_api_error("Create Failed", error)

        except Exception as error:

            self.show_api_error("Error", error)

    # ========================================================
    # EDIT MEMBER
    # ========================================================

    def edit_member(self):

        member_id = self.get_selected_id()

        if member_id is None:

            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a member.",
            )
            return

        try:

            member_data = self.api_client.get(
                f"/members/{member_id}"
            )

            member = self.dialog_member(member_data)

            dialog = MemberDialog(self, member)

            if dialog.exec() != MemberDialog.DialogCode.Accepted:
                return

            data = dialog.get_data()

            if data.get("date_of_birth"):
                data["date_of_birth"] = (
                    data["date_of_birth"].isoformat()
                )

            updated = self.api_client.patch(
                f"/members/{member_id}",
                json=data,
            )

            QMessageBox.information(
                self,
                "Success",
                f"{updated['full_name']} updated successfully.",
            )

            self.load_members()

        except APIError as error:

            self.show_api_error("Update Failed", error)

        except Exception as error:

            self.show_api_error("Error", error)

    # ========================================================
    # DEACTIVATE MEMBER
    # ========================================================

    def deactivate_member(self):

        member_id = self.get_selected_id()

        if member_id is None:

            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a member.",
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this member?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:

            member = self.api_client.post(
                f"/members/{member_id}/deactivate"
            )

            QMessageBox.information(
                self,
                "Success",
                f"{member['full_name']} deactivated.",
            )

            self.load_members()

        except APIError as error:

            self.show_api_error(
                "Deactivation Failed",
                error,
            )

        except Exception as error:

            self.show_api_error("Error", error)
