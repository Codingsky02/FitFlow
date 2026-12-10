
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from PySide6.QtCore import Qt, QDateTime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTabWidget, QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QAbstractItemView, QInputDialog, QLineEdit,
    QComboBox, QFormLayout, QDialog, QDialogButtonBox,
    QSpinBox, QDoubleSpinBox, QTextEdit, QDateTimeEdit
)

from services.personal_training_service import (
    create_pt_package,
    get_all_pt_packages,
    update_pt_package,
    deactivate_pt_package,
    create_pt_subscription,
    get_all_pt_subscriptions,
    update_pt_subscription_status,
    schedule_pt_session,
    get_all_pt_sessions,
    update_pt_session_status,
    get_remaining_pt_sessions,
    get_completed_pt_session_count,
)

from services.member_service import get_all_members
from services.trainer_service import get_all_trainers


# ============================================================
# REUSABLE TABLE
# ============================================================

def create_table(headers):
    table = QTableWidget()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)

    table.setSelectionBehavior(
        QAbstractItemView.SelectionBehavior.SelectRows
    )
    table.setSelectionMode(
        QAbstractItemView.SelectionMode.SingleSelection
    )
    table.setEditTriggers(
        QAbstractItemView.EditTrigger.NoEditTriggers
    )
    table.verticalHeader().setVisible(False)
    table.horizontalHeader().setSectionResizeMode(
        QHeaderView.ResizeMode.Stretch
    )
    table.setAlternatingRowColors(True)

    table.setStyleSheet("""
        QTableWidget {
            background: white;
            alternate-background-color: #f7f9fc;
            border: 1px solid #e5e9f0;
            gridline-color: #edf0f5;
            color: #172033;
        }
        QHeaderView::section {
            background: #edf1f7;
            color: #263248;
            padding: 10px;
            border: none;
            font-weight: bold;
        }
        QTableWidget::item {
            padding: 7px;
        }
    """)

    return table


def add_table_item(table, row, column, value):
    item = QTableWidgetItem(
        "-" if value is None else str(value)
    )
    item.setFlags(
        item.flags() & ~Qt.ItemFlag.ItemIsEditable
    )
    table.setItem(row, column, item)


# ============================================================
# PACKAGE DIALOG
# ============================================================

class PackageDialog(QDialog):
    def __init__(self, parent=None, package=None):
        super().__init__(parent)

        self.package = package

        self.setWindowTitle(
            "Edit PT Package" if package else "Create PT Package"
        )
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setMaxLength(100)

        self.sessions_input = QSpinBox()
        self.sessions_input.setRange(1, 10000)

        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 99999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("₹ ")

        self.validity_input = QSpinBox()
        self.validity_input.setRange(1, 36500)

        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(85)

        form.addRow("Package Name:", self.name_input)
        form.addRow("Total Sessions:", self.sessions_input)
        form.addRow("Price:", self.price_input)
        form.addRow("Validity (days):", self.validity_input)
        form.addRow("Description:", self.description_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        if package:
            self.name_input.setText(package.name)
            self.sessions_input.setValue(package.total_sessions)
            self.price_input.setValue(float(package.price))
            self.validity_input.setValue(package.validity_days)
            self.description_input.setPlainText(
                package.description or ""
            )

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "total_sessions": self.sessions_input.value(),
            "price": Decimal(str(self.price_input.value())),
            "validity_days": self.validity_input.value(),
            "description": (
                self.description_input.toPlainText().strip() or None
            ),
        }


# ============================================================
# SUBSCRIPTION DIALOG
# ============================================================

class SubscriptionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Create PT Subscription")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.member_combo = QComboBox()
        self.trainer_combo = QComboBox()
        self.package_combo = QComboBox()

        self._load_dropdowns()

        form.addRow("Member:", self.member_combo)
        form.addRow("Trainer:", self.trainer_combo)
        form.addRow("PT Package:", self.package_combo)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def _load_dropdowns(self):
        members = get_all_members(active_only=True, limit=1000)
        trainers = get_all_trainers(active_only=True, limit=1000)
        packages = get_all_pt_packages(active_only=True)

        for member in members:
            self.member_combo.addItem(
                f"{member.full_name} (#{member.id})",
                member.id
            )

        for trainer in trainers:
            self.trainer_combo.addItem(
                f"{trainer.full_name} (#{trainer.id})",
                trainer.id
            )

        for package in packages:
            self.package_combo.addItem(
                f"{package.name} - ₹{package.price} "
                f"({package.total_sessions} sessions)",
                package.id
            )

    def get_data(self):
        return {
            "member_id": self.member_combo.currentData(),
            "trainer_id": self.trainer_combo.currentData(),
            "package_id": self.package_combo.currentData(),
        }


# ============================================================
# SESSION DIALOG
# ============================================================

class SessionDialog(QDialog):
    def __init__(self, subscriptions, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Schedule PT Session")
        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.subscription_combo = QComboBox()

        for subscription in subscriptions:
            self.subscription_combo.addItem(
                f"Subscription #{subscription.id} "
                f"(Member #{subscription.member_id})",
                subscription.id
            )

        self.datetime_input = QDateTimeEdit()
        self.datetime_input.setCalendarPopup(True)
        self.datetime_input.setDisplayFormat(
            "dd MMM yyyy, hh:mm AP"
        )
        self.datetime_input.setDateTime(QDateTime.currentDateTime())

        self.duration_input = QSpinBox()
        self.duration_input.setRange(1, 600)
        self.duration_input.setValue(60)
        self.duration_input.setSuffix(" minutes")

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)

        form.addRow("Subscription:", self.subscription_combo)
        form.addRow("Scheduled At:", self.datetime_input)
        form.addRow("Duration:", self.duration_input)
        form.addRow("Notes:", self.notes_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def get_data(self):
        return {
            "subscription_id": self.subscription_combo.currentData(),
            "scheduled_at": (
                self.datetime_input.dateTime().toPython()
            ),
            "duration_minutes": self.duration_input.value(),
            "notes": self.notes_input.toPlainText().strip() or None,
        }


# ============================================================
# MAIN PERSONAL TRAINING PAGE
# ============================================================

class PersonalTrainingPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.packages = []
        self.subscriptions = []
        self.sessions = []

        self._build_ui()
        self.refresh_all()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(16)

        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("Personal Training")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #172033;"
        )

        subtitle = QLabel(
            "Manage PT packages, subscriptions and sessions."
        )
        subtitle.setStyleSheet("color: #718096; font-size: 13px;")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header.addLayout(title_layout)
        header.addStretch()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(self.refresh_all)

        header.addWidget(self.refresh_button)
        main_layout.addLayout(header)

        self.tabs = QTabWidget()

        self._build_packages_tab()
        self._build_subscriptions_tab()
        self._build_sessions_tab()

        main_layout.addWidget(self.tabs)

    # --------------------------------------------------------
    # PACKAGES TAB
    # --------------------------------------------------------

    def _build_packages_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ Create Package")
        edit_button = QPushButton("Edit Selected")
        deactivate_button = QPushButton("Deactivate Selected")

        add_button.clicked.connect(self.create_package)
        edit_button.clicked.connect(self.edit_package)
        deactivate_button.clicked.connect(self.deactivate_package)

        buttons.addWidget(add_button)
        buttons.addWidget(edit_button)
        buttons.addWidget(deactivate_button)
        buttons.addStretch()

        layout.addLayout(buttons)

        self.package_table = create_table([
            "ID", "Package Name", "Sessions",
            "Price", "Validity", "Status"
        ])

        layout.addWidget(self.package_table)

        self.tabs.addTab(page, "PT Packages")

    def load_packages(self):
        self.packages = get_all_pt_packages(active_only=False)

        self.package_table.setRowCount(0)

        for package in self.packages:
            row = self.package_table.rowCount()
            self.package_table.insertRow(row)

            values = [
                package.id,
                package.name,
                package.total_sessions,
                f"₹{package.price}",
                f"{package.validity_days} days",
                "Active" if package.is_active else "Inactive",
            ]

            for column, value in enumerate(values):
                add_table_item(
                    self.package_table, row, column, value
                )

    def create_package(self):
        dialog = PackageDialog(self)

        if not dialog.exec():
            return

        try:
            create_pt_package(**dialog.get_data())
            QMessageBox.information(
                self, "Success", "PT package created successfully."
            )
            self.load_packages()

        except Exception as error:
            QMessageBox.warning(
                self, "Package Error", str(error)
            )

    def edit_package(self):
        package = self._selected_record(
            self.package_table, self.packages
        )

        if package is None:
            return

        if not package.is_active:
            QMessageBox.warning(
                self, "Inactive Package",
                "Inactive packages cannot be edited here."
            )
            return

        dialog = PackageDialog(self, package)

        if not dialog.exec():
            return

        try:
            update_pt_package(
                package.id,
                **dialog.get_data()
            )

            QMessageBox.information(
                self, "Success", "PT package updated."
            )
            self.load_packages()

        except Exception as error:
            QMessageBox.warning(
                self, "Update Error", str(error)
            )

    def deactivate_package(self):
        package = self._selected_record(
            self.package_table, self.packages
        )

        if package is None:
            return

        if not package.is_active:
            QMessageBox.information(
                self, "Already Inactive",
                "This package is already inactive."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            f"Deactivate package '{package.name}'?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            deactivate_pt_package(package.id)
            self.load_packages()

        except Exception as error:
            QMessageBox.warning(
                self, "Error", str(error)
            )

    # --------------------------------------------------------
    # SUBSCRIPTIONS TAB
    # --------------------------------------------------------

    def _build_subscriptions_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        buttons = QHBoxLayout()

        add_button = QPushButton("+ New Subscription")
        cancel_button = QPushButton("Cancel Selected Subscription")

        add_button.clicked.connect(self.create_subscription)
        cancel_button.clicked.connect(self.cancel_subscription)

        buttons.addWidget(add_button)
        buttons.addWidget(cancel_button)
        buttons.addStretch()

        layout.addLayout(buttons)

        self.subscription_table = create_table([
            "ID", "Member ID", "Trainer ID", "Package ID",
            "Total Sessions", "Completed", "Remaining",
            "Start Date", "Expiry Date", "Status"
        ])

        layout.addWidget(self.subscription_table)

        self.tabs.addTab(page, "Subscriptions")

    def load_subscriptions(self):
        self.subscriptions = get_all_pt_subscriptions(limit=500)

        self.subscription_table.setRowCount(0)

        for subscription in self.subscriptions:
            completed = get_completed_pt_session_count(
                subscription.id
            )
            remaining = get_remaining_pt_sessions(
                subscription.id
            )

            row = self.subscription_table.rowCount()
            self.subscription_table.insertRow(row)

            values = [
                subscription.id,
                subscription.member_id,
                subscription.trainer_id,
                subscription.package_id,
                subscription.total_sessions,
                completed,
                remaining,
                subscription.start_date,
                subscription.expiry_date,
                subscription.status.title(),
            ]

            for column, value in enumerate(values):
                add_table_item(
                    self.subscription_table, row, column, value
                )

    def create_subscription(self):
        dialog = SubscriptionDialog(self)

        if (
            dialog.member_combo.count() == 0
            or dialog.trainer_combo.count() == 0
            or dialog.package_combo.count() == 0
        ):
            QMessageBox.warning(
                self,
                "Missing Data",
                "Active members, trainers and PT packages "
                "are required before creating a subscription."
            )
            return

        if not dialog.exec():
            return

        try:
            create_pt_subscription(**dialog.get_data())

            QMessageBox.information(
                self, "Success",
                "PT subscription created successfully."
            )

            self.load_subscriptions()

        except Exception as error:
            QMessageBox.warning(
                self, "Subscription Error", str(error)
            )

    def cancel_subscription(self):
        subscription = self._selected_record(
            self.subscription_table, self.subscriptions
        )

        if subscription is None:
            return

        if subscription.status != "active":
            QMessageBox.warning(
                self, "Cannot Cancel",
                "Only active subscriptions can be cancelled."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Cancellation",
            f"Cancel subscription #{subscription.id}?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            update_pt_subscription_status(
                subscription.id, "cancelled"
            )
            self.load_subscriptions()

        except Exception as error:
            QMessageBox.warning(
                self, "Error", str(error)
            )

    # --------------------------------------------------------
    # SESSIONS TAB
    # --------------------------------------------------------

    def _build_sessions_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        buttons = QHBoxLayout()

        schedule_button = QPushButton("+ Schedule Session")
        complete_button = QPushButton("Mark Completed")
        cancel_button = QPushButton("Mark Cancelled")
        missed_button = QPushButton("Mark Missed")

        schedule_button.clicked.connect(self.schedule_session)
        complete_button.clicked.connect(
            lambda: self.change_session_status("completed")
        )
        cancel_button.clicked.connect(
            lambda: self.change_session_status("cancelled")
        )
        missed_button.clicked.connect(
            lambda: self.change_session_status("missed")
        )

        buttons.addWidget(schedule_button)
        buttons.addWidget(complete_button)
        buttons.addWidget(cancel_button)
        buttons.addWidget(missed_button)
        buttons.addStretch()

        layout.addLayout(buttons)

        self.session_table = create_table([
            "ID", "Subscription ID", "Trainer ID",
            "Scheduled At", "Duration", "Status", "Notes"
        ])

        layout.addWidget(self.session_table)

        self.tabs.addTab(page, "Sessions")

    def load_sessions(self):
        self.sessions = get_all_pt_sessions(limit=500)

        self.session_table.setRowCount(0)

        for training_session in self.sessions:
            row = self.session_table.rowCount()
            self.session_table.insertRow(row)

            values = [
                training_session.id,
                training_session.subscription_id,
                training_session.trainer_id,
                training_session.scheduled_at.strftime(
                    "%d %b %Y, %I:%M %p"
                ),
                f"{training_session.duration_minutes} min",
                training_session.status.title(),
                training_session.notes or "-",
            ]

            for column, value in enumerate(values):
                add_table_item(
                    self.session_table, row, column, value
                )

    def schedule_session(self):
        active_subscriptions = [
            subscription
            for subscription in self.subscriptions
            if subscription.status == "active"
        ]

        if not active_subscriptions:
            QMessageBox.warning(
                self,
                "No Active Subscriptions",
                "Create an active PT subscription first."
            )
            return

        dialog = SessionDialog(active_subscriptions, self)

        if not dialog.exec():
            return

        try:
            schedule_pt_session(**dialog.get_data())

            QMessageBox.information(
                self, "Success",
                "PT session scheduled successfully."
            )

            self.load_sessions()
            self.load_subscriptions()

        except Exception as error:
            QMessageBox.warning(
                self, "Scheduling Error", str(error)
            )

    def change_session_status(self, new_status):
        training_session = self._selected_record(
            self.session_table, self.sessions
        )

        if training_session is None:
            return

        if training_session.status != "scheduled":
            QMessageBox.warning(
                self,
                "Cannot Update",
                "Only scheduled sessions can change status."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Status Change",
            f"Mark session #{training_session.id} as "
            f"{new_status}?",
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            update_pt_session_status(
                training_session.id,
                new_status
            )

            QMessageBox.information(
                self, "Updated",
                f"Session marked as {new_status}."
            )

            self.load_sessions()
            self.load_subscriptions()

        except Exception as error:
            QMessageBox.warning(
                self, "Session Error", str(error)
            )

    # --------------------------------------------------------
    # COMMON HELPERS
    # --------------------------------------------------------

    def _selected_record(self, table, records):
        selected_rows = table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select a record first."
            )
            return None

        row = selected_rows[0].row()
        record_id = int(table.item(row, 0).text())

        for record in records:
            if record.id == record_id:
                return record

        return None

    def refresh_all(self):
        try:
            self.load_packages()
            self.load_subscriptions()
            self.load_sessions()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Personal Training Error",
                f"Could not load Personal Training data:\n{error}"
            )
