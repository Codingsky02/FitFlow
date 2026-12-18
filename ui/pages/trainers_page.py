from decimal import Decimal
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

from ui.dialogs.trainer_dialog import TrainerDialog


class TrainersPage(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.trainers = []

        self.setup_ui()
        self.load_trainers()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)

        title = QLabel("Trainers Management")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Register, search and manage gym trainers."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search name, phone, email or specialization..."
        )
        self.search_input.textChanged.connect(self.load_trainers)

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("Active Trainers", True)
        self.filter_combo.addItem("All Trainers", False)
        self.filter_combo.currentIndexChanged.connect(
            self.load_trainers
        )

        add_button = QPushButton("+ Add Trainer")
        add_button.setObjectName("PrimaryButton")
        add_button.clicked.connect(self.add_trainer)

        edit_button = QPushButton("Edit Selected")
        edit_button.clicked.connect(self.edit_trainer)

        deactivate_button = QPushButton("Deactivate")
        deactivate_button.clicked.connect(
            self.deactivate_selected_trainer
        )

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_trainers)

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
            "Specialization",
            "Salary",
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

    def load_trainers(self, *args):
        try:
            search_text = self.search_input.text().strip()
            active_only = self.filter_combo.currentData()

            if search_text:
                trainers = self.api_client.get(
                    "/trainers/search",
                    params={
                        "q": search_text,
                        "active_only": active_only,
                    },
                )
            else:
                trainers = self.api_client.get(
                    "/trainers/",
                    params={
                        "active_only": active_only,
                        "limit": 200,
                        "offset": 0,
                    },
                )

            self.trainers = trainers or []
            self.table.setRowCount(len(self.trainers))

            for row, trainer in enumerate(self.trainers):
                salary_value = trainer.get("salary")

                salary = (
                    f"₹{Decimal(str(salary_value)):,.2f}"
                    if salary_value is not None
                    else "-"
                )

                values = [
                    trainer["id"],
                    trainer["full_name"],
                    trainer["phone"],
                    trainer.get("email") or "-",
                    trainer.get("specialization") or "-",
                    salary,
                    "Active" if trainer["is_active"] else "Inactive",
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.table.setItem(row, column, item)

            self.count_label.setText(
                f"Showing {len(self.trainers)} trainer(s)"
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "API Error",
                str(error),
            )

    def get_selected_id(self):
        rows = self.table.selectionModel().selectedRows()

        if not rows:
            return None

        row = rows[0].row()
        return int(self.table.item(row, 0).text())

    @staticmethod
    def prepare_payload(data):
        payload = data.copy()

        if payload.get("salary") is not None:
            payload["salary"] = str(payload["salary"])

        return payload

    def add_trainer(self):
        dialog = TrainerDialog(self)

        if dialog.exec() != TrainerDialog.DialogCode.Accepted:
            return

        try:
            payload = self.prepare_payload(dialog.get_data())

            trainer = self.api_client.post(
                "/trainers/",
                json=payload,
            )

            QMessageBox.information(
                self,
                "Success",
                f"{trainer['full_name']} created successfully.",
            )

            self.search_input.clear()
            self.filter_combo.setCurrentIndex(0)
            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error),
            )

    def edit_trainer(self):
        trainer_id = self.get_selected_id()

        if trainer_id is None:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a trainer.",
            )
            return

        try:
            trainer_data = self.api_client.get(
                f"/trainers/{trainer_id}"
            )

            if trainer_data is None:
                raise ValueError("Trainer not found.")

            # TrainerDialog expects object attributes.
            trainer = SimpleNamespace(**trainer_data)

            dialog = TrainerDialog(self, trainer)

            if dialog.exec() != TrainerDialog.DialogCode.Accepted:
                return

            payload = self.prepare_payload(dialog.get_data())

            updated = self.api_client.patch(
                f"/trainers/{trainer_id}",
                json=payload,
            )

            QMessageBox.information(
                self,
                "Success",
                f"{updated['full_name']} updated successfully.",
            )

            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error),
            )

    def deactivate_selected_trainer(self):
        trainer_id = self.get_selected_id()

        if trainer_id is None:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a trainer.",
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this trainer?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            trainer = self.api_client.post(
                f"/trainers/{trainer_id}/deactivate"
            )

            QMessageBox.information(
                self,
                "Success",
                f"{trainer['full_name']} deactivated.",
            )

            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error),
            )