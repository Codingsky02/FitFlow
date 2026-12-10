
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

from services.trainer_service import (
    create_trainer,
    get_trainer_by_id,
    get_all_trainers,
    search_trainers,
    update_trainer,
    deactivate_trainer,
)

from ui.dialogs.trainer_dialog import TrainerDialog


class TrainersPage(QWidget):
    def __init__(self):
        super().__init__()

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
        self.search_input.textChanged.connect(
            self.load_trainers
        )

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
                trainers = search_trainers(
                    search_text,
                    active_only=active_only
                )
            else:
                trainers = get_all_trainers(
                    active_only=active_only,
                    limit=500,
                    offset=0
                )

            self.trainers = trainers
            self.table.setRowCount(len(trainers))

            for row, trainer in enumerate(trainers):
                salary = (
                    f"₹{trainer.salary:,.2f}"
                    if trainer.salary is not None
                    else "-"
                )

                values = [
                    trainer.id,
                    trainer.full_name,
                    trainer.phone,
                    trainer.email or "-",
                    trainer.specialization or "-",
                    salary,
                    "Active" if trainer.is_active else "Inactive",
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))

                    if column == 0:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignCenter
                        )

                    self.table.setItem(row, column, item)

            self.count_label.setText(
                f"Showing {len(trainers)} trainer(s)"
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

    def add_trainer(self):
        dialog = TrainerDialog(self)

        if dialog.exec() != TrainerDialog.DialogCode.Accepted:
            return

        try:
            trainer = create_trainer(**dialog.get_data())

            QMessageBox.information(
                self,
                "Success",
                f"{trainer.full_name} created successfully."
            )

            self.search_input.clear()
            self.filter_combo.setCurrentIndex(0)
            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error)
            )

    def edit_trainer(self):
        trainer_id = self.get_selected_id()

        if trainer_id is None:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a trainer."
            )
            return

        try:
            trainer = get_trainer_by_id(trainer_id)

            if trainer is None:
                raise ValueError("Trainer not found.")

            dialog = TrainerDialog(self, trainer)

            if dialog.exec() != TrainerDialog.DialogCode.Accepted:
                return

            updated = update_trainer(
                trainer_id,
                **dialog.get_data()
            )

            QMessageBox.information(
                self,
                "Success",
                f"{updated.full_name} updated successfully."
            )

            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error)
            )

    def deactivate_selected_trainer(self):
        trainer_id = self.get_selected_id()

        if trainer_id is None:
            QMessageBox.warning(
                self,
                "Selection Required",
                "Please select a trainer."
            )
            return

        answer = QMessageBox.question(
            self,
            "Confirm Deactivation",
            "Are you sure you want to deactivate this trainer?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            trainer = deactivate_trainer(trainer_id)

            QMessageBox.information(
                self,
                "Success",
                f"{trainer.full_name} deactivated."
            )

            self.load_trainers()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Error",
                str(error)
            )
