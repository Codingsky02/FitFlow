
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

from services.member_service import (
    create_member,
    get_member_by_id,
    get_all_members,
    search_members,
    update_member,
    deactivate_member,
)

from ui.dialogs.member_dialog import MemberDialog


class MembersPage(QWidget):
    def __init__(self):
        super().__init__()

        self.members = []
        self.setup_ui()
        self.load_members()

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

    def load_members(self, *args):
        try:
            search = self.search_input.text().strip()
            active_only = self.filter_combo.currentData()

            if search:
                members = search_members(
                    search,
                    active_only=active_only
                )
            else:
                members = get_all_members(
                    active_only=active_only,
                    limit=500,
                    offset=0
                )

            self.members = members
            self.table.setRowCount(len(members))

            for row, member in enumerate(members):
                dob = (
                    member.date_of_birth.strftime("%d %b %Y")
                    if member.date_of_birth
                    else "-"
                )

                values = [
                    member.id,
                    member.full_name,
                    member.phone,
                    member.email or "-",
                    member.gender or "-",
                    dob,
                    "Active" if member.is_active else "Inactive",
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.table.setItem(row, column, item)

            self.count_label.setText(
                f"Showing {len(members)} member(s)"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Database Error",
                str(error)
            )

    def get_selected_id(self):
        rows = self.table.selectionModel().selectedRows()

        if not rows:
            return None

        row = rows[0].row()
        return int(self.table.item(row, 0).text())

    def add_member(self):
        dialog = MemberDialog(self)

        if dialog.exec() != MemberDialog.DialogCode.Accepted:
            return

        try:
            member = create_member(**dialog.get_data())

            QMessageBox.information(
                self,
                "Success",
                f"{member.full_name} created successfully."
            )

            self.search_input.clear()
            self.filter_combo.setCurrentIndex(0)
            self.load_members()

        except Exception as error:
            QMessageBox.warning(self, "Error", str(error))

    def edit_member(self):
        member_id = self.get_selected_id()

        if member_id is None:
            QMessageBox.warning(
                self, "Selection Required",
                "Please select a member."
            )
            return

        try:
            member = get_member_by_id(member_id)

            if member is None:
                raise ValueError("Member not found.")

            dialog = MemberDialog(self, member)

            if dialog.exec() != MemberDialog.DialogCode.Accepted:
                return

            updated = update_member(
                member_id,
                **dialog.get_data()
            )

            QMessageBox.information(
                self,
                "Success",
                f"{updated.full_name} updated successfully."
            )

            self.load_members()

        except Exception as error:
            QMessageBox.warning(self, "Error", str(error))

    def deactivate_member(self):
        member_id = self.get_selected_id()

        if member_id is None:
            QMessageBox.warning(
                self, "Selection Required",
                "Please select a member."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this member?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            member = deactivate_member(member_id)

            QMessageBox.information(
                self,
                "Success",
                f"{member.full_name} deactivated."
            )

            self.load_members()

        except Exception as error:
            QMessageBox.warning(self, "Error", str(error))
