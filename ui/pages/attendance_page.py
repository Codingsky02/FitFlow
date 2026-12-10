from datetime import date, datetime, timezone

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QComboBox, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView,
    QFrame, QAbstractItemView
)
from PySide6.QtCore import Qt

from services.attendance_service import (
    get_all_attendance,
    get_daily_attendance,
    get_open_attendance,
    get_daily_attendance_count,
    check_out_member
)
from services.member_service import get_member_by_id

from ui.dialogs.attendance_dialog import AttendanceDialog


class AttendancePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.attendance_records = []
        self.member_cache = {}

        self._build_ui()
        self.load_attendance()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(18)

        # Header
        header = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("Attendance Management")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold; color: #172033;"
        )

        subtitle = QLabel("Manage member check-ins and check-outs.")
        subtitle.setStyleSheet("color: #718096; font-size: 13px;")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header.addLayout(title_layout)
        header.addStretch()

        self.checkin_button = QPushButton("+  Member Check-in")
        self.checkin_button.setMinimumHeight(40)
        self.checkin_button.setStyleSheet(
            "background-color: #315efb; color: white; "
            "font-weight: bold; padding: 9px 16px; border-radius: 7px;"
        )
        self.checkin_button.clicked.connect(self.open_checkin_dialog)

        header.addWidget(self.checkin_button)
        main_layout.addLayout(header)

        # Summary cards
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(14)

        self.today_value = self._create_summary_card(
            summary_layout, "Today's Check-ins"
        )
        self.open_value = self._create_summary_card(
            summary_layout, "Currently Checked-in"
        )
        self.total_value = self._create_summary_card(
            summary_layout, "Records Loaded"
        )

        main_layout.addLayout(summary_layout)

        # Filters
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by member name or ID...")
        self.search_input.setMinimumHeight(38)
        self.search_input.textChanged.connect(self.apply_filters)

        self.filter_combo = QComboBox()
        self.filter_combo.addItem("All Records", "all")
        self.filter_combo.addItem("Today's Attendance", "today")
        self.filter_combo.addItem("Currently Checked-in", "open")
        self.filter_combo.setMinimumHeight(38)
        self.filter_combo.currentIndexChanged.connect(self.load_attendance)

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setMinimumHeight(38)
        self.refresh_button.clicked.connect(self.load_attendance)

        self.checkout_button = QPushButton("Check-out Selected")
        self.checkout_button.setMinimumHeight(38)
        self.checkout_button.setStyleSheet(
            "background-color: #16a36a; color: white; "
            "font-weight: bold; padding: 8px 14px; border-radius: 6px;"
        )
        self.checkout_button.clicked.connect(self.checkout_selected)

        filter_layout.addWidget(self.search_input, 1)
        filter_layout.addWidget(self.filter_combo)
        filter_layout.addWidget(self.refresh_button)
        filter_layout.addWidget(self.checkout_button)

        main_layout.addLayout(filter_layout)

        # Attendance table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID",
            "Member",
            "Check-in",
            "Check-out",
            "Duration",
            "Status",
            "Notes"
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
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )

        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background: white;
                alternate-background-color: #f7f9fc;
                border: 1px solid #e4e8ef;
                border-radius: 8px;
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

        main_layout.addWidget(self.table)

        self.footer_label = QLabel("Ready")
        self.footer_label.setStyleSheet("color: #718096;")
        main_layout.addWidget(self.footer_label)

    def _create_summary_card(self, parent_layout, heading):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border: 1px solid #e5e9f0;
                border-radius: 9px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 12)

        heading_label = QLabel(heading)
        heading_label.setStyleSheet(
            "color: #718096; font-size: 12px; border: none;"
        )

        value_label = QLabel("0")
        value_label.setStyleSheet(
            "color: #172033; font-size: 25px; "
            "font-weight: bold; border: none;"
        )

        card_layout.addWidget(heading_label)
        card_layout.addWidget(value_label)

        parent_layout.addWidget(card)
        return value_label

    def load_attendance(self):
        try:
            today = date.today()

            self.today_value.setText(
                str(get_daily_attendance_count(today))
            )

            open_records = get_open_attendance()
            self.open_value.setText(str(len(open_records)))

            selected_filter = self.filter_combo.currentData()

            if selected_filter == "today":
                records = get_daily_attendance(today)
            elif selected_filter == "open":
                records = open_records
            else:
                records = get_all_attendance(limit=500)

            self.attendance_records = records
            self.total_value.setText(str(len(records)))

            self.member_cache.clear()

            for record in records:
                if record.member_id not in self.member_cache:
                    member = get_member_by_id(record.member_id)
                    self.member_cache[record.member_id] = (
                        member.full_name if member else "Unknown Member"
                    )

            self.apply_filters()

            self.footer_label.setText(
                f"Showing {len(records)} attendance records."
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Attendance Error",
                f"Could not load attendance:\n{error}"
            )

    def apply_filters(self):
        search_text = self.search_input.text().strip().lower()

        filtered_records = []

        for record in self.attendance_records:
            member_name = self.member_cache.get(
                record.member_id, "Unknown Member"
            )

            searchable = (
                f"{record.id} {record.member_id} {member_name}"
            ).lower()

            if search_text and search_text not in searchable:
                continue

            filtered_records.append(record)

        self._populate_table(filtered_records)

    def _format_datetime(self, value):
        if value is None:
            return "-"

        return value.strftime("%d %b %Y, %I:%M %p")

    def _format_duration(self, checkin, checkout):
        if checkout is None:
            return "In progress"

        start = checkin
        end = checkout

        if start.tzinfo is None and end.tzinfo is not None:
            end = end.replace(tzinfo=None)
        elif start.tzinfo is not None and end.tzinfo is None:
            end = end.replace(tzinfo=timezone.utc)

        seconds = max(0, int((end - start).total_seconds()))

        hours, remainder = divmod(seconds, 3600)
        minutes = remainder // 60

        return f"{hours}h {minutes}m"

    def _populate_table(self, records):
        self.table.setRowCount(0)

        for record in records:
            row = self.table.rowCount()
            self.table.insertRow(row)

            member_name = self.member_cache.get(
                record.member_id, "Unknown Member"
            )

            duration = self._format_duration(
                record.check_in, record.check_out
            )

            status = (
                "Checked-in"
                if record.check_out is None
                else "Completed"
            )

            values = [
                record.id,
                f"{member_name} (#{record.member_id})",
                self._format_datetime(record.check_in),
                self._format_datetime(record.check_out),
                duration,
                status,
                record.notes or "-"
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setFlags(
                    item.flags()
                    & ~Qt.ItemFlag.ItemIsEditable
                )

                if column in (0, 4, 5):
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(row, column, item)

        self.footer_label.setText(
            f"Displaying {len(records)} matching records."
        )

    def open_checkin_dialog(self):
        dialog = AttendanceDialog(self)

        if dialog.exec():
            self.load_attendance()

    def checkout_selected(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "No Selection",
                "Please select an attendance record first."
            )
            return

        row = selected_rows[0].row()
        attendance_id = int(
            self.table.item(row, 0).text()
        )

        status = self.table.item(row, 5).text()

        if status != "Checked-in":
            QMessageBox.information(
                self,
                "Already Checked-out",
                "This member has already checked out."
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Confirm Check-out",
            f"Are you sure you want to check out attendance "
            f"record #{attendance_id}?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            check_out_member(attendance_id)

            QMessageBox.information(
                self,
                "Success",
                "Member checked out successfully."
            )

            self.load_attendance()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Check-out Failed",
                str(error)
            )