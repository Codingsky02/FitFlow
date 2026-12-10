
from datetime import datetime
from decimal import Decimal
from operator import index

from PySide6.QtCore import Qt, QDateTime
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDialog,
    QFormLayout,
    QDoubleSpinBox,
    QDateTimeEdit,
    QTextEdit,
    QMessageBox,
    QFrame,
    QAbstractItemView,
)

from services.expense_service import (
    create_expense,
    get_all_expenses,
    search_expenses,
    update_expense,
    get_total_expenses,
    get_category_expense_total,
)


# ============================================================
# EXPENSE DIALOG
# ============================================================

class ExpenseDialog(QDialog):

    def __init__(self, expense=None, parent=None):
        super().__init__(parent)

        self.expense = expense

        self.setWindowTitle(
            "Edit Expense" if expense else "Add New Expense"
        )
        self.setMinimumWidth(450)

        self._build_ui()

        if expense:
            self._load_expense()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        heading = QLabel(
            "Edit Expense" if self.expense else "Add Expense"
        )
        heading.setStyleSheet(
            "font-size: 20px; font-weight: bold;"
        )
        layout.addWidget(heading)

        form = QFormLayout()
        form.setSpacing(12)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(
            "e.g. Electricity Bill"
        )

        self.category_input = QLineEdit()
        self.category_input.setPlaceholderText(
            "e.g. Utilities, Maintenance"
        )

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0.01, 99999999.99)
        self.amount_input.setDecimals(2)
        self.amount_input.setPrefix("₹ ")
        self.amount_input.setValue(100)

        self.payment_input = QComboBox()
        self.payment_input.setEditable(True)
        self.payment_input.addItems([
            "cash",
            "upi",
            "card",
            "bank_transfer",
            "online",
        ])

        self.date_input = QDateTimeEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat(
            "dd MMM yyyy, hh:mm AP"
        )
        self.date_input.setDateTime(
            QDateTime.currentDateTime()
        )

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText(
            "Optional expense notes..."
        )
        self.notes_input.setMaximumHeight(90)

        form.addRow("Expense Title *", self.title_input)
        form.addRow("Category *", self.category_input)
        form.addRow("Amount *", self.amount_input)
        form.addRow("Payment Method *", self.payment_input)
        form.addRow("Expense Date", self.date_input)
        form.addRow("Notes", self.notes_input)

        layout.addLayout(form)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton(
            "Update Expense" if self.expense else "Save Expense"
        )
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self._save)

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def _load_expense(self):
        self.title_input.setText(self.expense.title or "")

        self.category_input.setText(
            self.expense.category or ""
        )

        self.amount_input.setValue(
            float(self.expense.amount or 0)
        )

        method = self.expense.payment_method or "cash"

        index = self.payment_input.findText(
            method,
            Qt.MatchFlag.MatchFixedString
        )

        if index >= 0:
            self.payment_input.setCurrentIndex(index)
        else:
            self.payment_input.setCurrentText(method)

        if self.expense.expense_date:
            expense_date = self.expense.expense_date

        self.date_input.setDateTime(
            QDateTime(
                expense_date.year,
                expense_date.month,
                expense_date.day,
                expense_date.hour,
                expense_date.minute,
                expense_date.second,
                expense_date.microsecond // 1000,
            )
        )

        self.notes_input.setPlainText(
            self.expense.notes or ""
        )

    def _save(self):
        title = self.title_input.text().strip()
        category = self.category_input.text().strip()
        payment_method = (
            self.payment_input.currentText().strip()
        )
        notes = self.notes_input.toPlainText().strip()

        if not title or not category or not payment_method:
            QMessageBox.warning(
                self,
                "Validation Error",
                "Please fill all required fields."
            )
            return

        if len(title) > 150:
            QMessageBox.warning(
                self, "Validation Error",
                "Title cannot exceed 150 characters."
            )
            return

        if len(category) > 50:
            QMessageBox.warning(
                self, "Validation Error",
                "Category cannot exceed 50 characters."
            )
            return

        if len(payment_method) > 30:
            QMessageBox.warning(
                self, "Validation Error",
                "Payment method cannot exceed 30 characters."
            )
            return

        if len(notes) > 500:
            QMessageBox.warning(
                self, "Validation Error",
                "Notes cannot exceed 500 characters."
            )
            return

        try:
            expense_date = self.date_input.dateTime().toPython()

            if self.expense:
                update_expense(
                    expense_id=self.expense.id,
                    title=title,
                    category=category,
                    amount=Decimal(
                        str(self.amount_input.value())
                    ),
                    payment_method=payment_method,
                    expense_date=expense_date,
                    notes=notes,
                )
            else:
                create_expense(
                    title=title,
                    category=category,
                    amount=Decimal(
                        str(self.amount_input.value())
                    ),
                    payment_method=payment_method,
                    expense_date=expense_date,
                    notes=notes or None,
                )

            self.accept()

        except (ValueError, TypeError) as error:
            QMessageBox.warning(
                self,
                "Could Not Save Expense",
                str(error)
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Database Error",
                f"Something went wrong:\n{error}"
            )


# ============================================================
# EXPENSE MANAGEMENT PAGE
# ============================================================

class ExpensesPage(QWidget):

    def __init__(self):
        super().__init__()

        self.expenses = []

        self._build_ui()
        self.refresh_data()

    # --------------------------------------------------------
    # UI
    # --------------------------------------------------------

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 20, 25, 20)
        main_layout.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        heading = QLabel("Expense Management")
        heading.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Track, organize and manage gym expenses."
        )
        subtitle.setStyleSheet("color: #7b8494;")

        title_layout.addWidget(heading)
        title_layout.addWidget(subtitle)

        self.add_button = QPushButton("+ Add Expense")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(self.add_expense)

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.add_button)

        main_layout.addLayout(header)

        # Summary cards
        summary_layout = QGridLayout()
        summary_layout.setSpacing(15)

        self.total_value = QLabel("₹ 0.00")
        self.records_value = QLabel("0")

        summary_layout.addWidget(
            self._create_summary_card(
                "Total Expenses",
                self.total_value,
                "All recorded expenses"
            ),
            0, 0
        )

        summary_layout.addWidget(
            self._create_summary_card(
                "Expense Records",
                self.records_value,
                "Loaded expense records"
            ),
            0, 1
        )

        main_layout.addLayout(summary_layout)

        # Search and filter
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search by expense title or category..."
        )
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(
            self.load_expenses
        )

        self.category_filter = QComboBox()
        self.category_filter.addItem("All Categories")
        self.category_filter.currentTextChanged.connect(
            self.apply_filters
        )

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.clicked.connect(
            self.refresh_data
        )

        filter_layout.addWidget(self.search_input, 3)
        filter_layout.addWidget(self.category_filter, 1)
        filter_layout.addWidget(self.refresh_button)

        main_layout.addLayout(filter_layout)

        # Expense table
        self.table = QTableWidget()

        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID",
            "Title",
            "Category",
            "Amount",
            "Payment Method",
            "Expense Date",
            "Notes",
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

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.doubleClicked.connect(
            lambda: self.edit_expense()
        )

        main_layout.addWidget(self.table)

        # Bottom actions
        bottom_layout = QHBoxLayout()

        self.edit_button = QPushButton("Edit Selected")
        self.edit_button.clicked.connect(self.edit_expense)

        self.details_label = QLabel(
            "Double-click a row to edit an expense."
        )
        self.details_label.setStyleSheet(
            "color: #7b8494;"
        )

        bottom_layout.addWidget(self.details_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.edit_button)

        main_layout.addLayout(bottom_layout)

    # --------------------------------------------------------
    # SUMMARY CARD
    # --------------------------------------------------------

    def _create_summary_card(self, title, value_label, subtitle):
        card = QFrame()
        card.setObjectName("summaryCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 15, 18, 15)
        card_layout.setSpacing(7)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "color: #7b8494; font-size: 13px;"
        )

        value_label.setStyleSheet(
            "font-size: 24px; font-weight: bold;"
        )

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet(
            "color: #9aa2af; font-size: 11px;"
        )

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(subtitle_label)

        return card

    # --------------------------------------------------------
    # REFRESH DATA
    # --------------------------------------------------------

    def refresh_data(self):
        try:
            self.expenses = get_all_expenses(
                limit=500,
                offset=0
            )

            total = get_total_expenses() or Decimal("0.00")

            self.total_value.setText(
                f"₹ {Decimal(str(total)):,.2f}"
            )

            self.records_value.setText(
                str(len(self.expenses))
            )

            self._load_categories()
            self.load_expenses()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load expenses:\n{error}"
            )

    # --------------------------------------------------------
    # CATEGORY FILTER
    # --------------------------------------------------------

    def _load_categories(self):
        current = self.category_filter.currentText()

        categories = sorted({
            expense.category
            for expense in self.expenses
            if expense.category
        }, key=str.lower)

        self.category_filter.blockSignals(True)
        self.category_filter.clear()
        self.category_filter.addItem("All Categories")
        self.category_filter.addItems(categories)

        index = self.category_filter.findText(current)

        if index >= 0:
            self.category_filter.setCurrentIndex(index)

        self.category_filter.blockSignals(False)

    # --------------------------------------------------------
    # LOAD EXPENSES
    # --------------------------------------------------------

    def load_expenses(self):
        query = self.search_input.text().strip()

        try:
            if query:
                rows = search_expenses(query)
            else:
                rows = self.expenses

            self._populate_table(rows)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Search Error",
                str(error)
            )

    # --------------------------------------------------------
    # FILTER
    # --------------------------------------------------------

    def apply_filters(self):
        query = self.search_input.text().strip()

        try:
            if query:
                rows = search_expenses(query)
            else:
                rows = self.expenses

            category = self.category_filter.currentText()

            if category != "All Categories":
                rows = [
                    expense for expense in rows
                    if expense.category == category
                ]

            self._populate_table(rows)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Filter Error",
                str(error)
            )

    # --------------------------------------------------------
    # POPULATE TABLE
    # --------------------------------------------------------

    def _populate_table(self, expenses):
        category = self.category_filter.currentText()

        if category == "All Categories":
            query = self.search_input.text().strip()

            if query:
                try:
                    rows = search_expenses(query)
                except Exception:
                    rows = []
            else:
                rows = self.expenses
        else:
            query = self.search_input.text().strip()

            if query:
                try:
                    rows = search_expenses(query)
                except Exception:
                    rows = []
            else:
                rows = self.expenses

            rows = [
                expense for expense in rows
                if expense.category == category
            ]

        self.table.setRowCount(len(rows))

        for row_index, expense in enumerate(rows):
            values = [
                expense.id,
                expense.title,
                expense.category,
                f"₹ {Decimal(str(expense.amount)):,.2f}",
                expense.payment_method,
                (
                    expense.expense_date.strftime(
                        "%d %b %Y, %I:%M %p"
                    )
                    if expense.expense_date else "-"
                ),
                expense.notes or "-",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))

                if column in (0, 3):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(
                    row_index,
                    column,
                    item
                )

        self.table.resizeRowsToContents()

        self.details_label.setText(
            f"Showing {len(rows)} expense record(s)."
        )

    # --------------------------------------------------------
    # ADD EXPENSE
    # --------------------------------------------------------

    def add_expense(self):
        dialog = ExpenseDialog(parent=self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

            QMessageBox.information(
                self,
                "Success",
                "Expense added successfully."
            )

    # --------------------------------------------------------
    # EDIT EXPENSE
    # --------------------------------------------------------

    def edit_expense(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.information(
                self,
                "Select Expense",
                "Please select an expense to edit."
            )
            return

        expense_id_item = self.table.item(selected_row, 0)

        if expense_id_item is None:
            return

        expense_id = int(expense_id_item.text())

        expense = next(
            (
                item for item in self.expenses
                if item.id == expense_id
            ),
            None
        )

        if expense is None:
            QMessageBox.warning(
                self,
                "Not Found",
                "Expense record could not be found. Refresh and try again."
            )
            return

        dialog = ExpenseDialog(
            expense=expense,
            parent=self
        )

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.refresh_data()

            QMessageBox.information(
                self,
                "Success",
                "Expense updated successfully."
            )
