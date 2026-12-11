
from datetime import date, datetime

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QMessageBox,
)

from services.member_service import get_all_members
from services.trainer_service import get_all_trainers
from services.membership_service import get_all_memberships
from services.attendance_service import get_daily_attendance_count


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_ui()
        self.load_dashboard_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(22)

        header_layout = QHBoxLayout()

        title_section = QVBoxLayout()

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Welcome back! Here is your gym's overview."
        )
        subtitle.setObjectName("PageSubtitle")

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        header_layout.addLayout(title_section)
        header_layout.addStretch()

        self.refresh_button = QPushButton("Refresh")
        self.refresh_button.setObjectName("PrimaryButton")
        self.refresh_button.clicked.connect(
            self.load_dashboard_data
        )

        header_layout.addWidget(self.refresh_button)
        layout.addLayout(header_layout)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        self.member_card, self.member_value = self.create_card(
            "Active Members"
        )

        self.trainer_card, self.trainer_value = self.create_card(
            "Active Trainers"
        )

        self.membership_card, self.membership_value = self.create_card(
            "Active Memberships"
        )

        self.attendance_card, self.attendance_value = self.create_card(
            "Today's Attendance"
        )

        cards_layout.addWidget(self.member_card)
        cards_layout.addWidget(self.trainer_card)
        cards_layout.addWidget(self.membership_card)
        cards_layout.addWidget(self.attendance_card)

        layout.addLayout(cards_layout)

        activity_card = QFrame()
        activity_card.setObjectName("Card")

        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(20, 20, 20, 20)
        activity_layout.setSpacing(12)

        activity_title = QLabel("Dashboard Information")
        activity_title.setObjectName("SectionTitle")

        activity_layout.addWidget(activity_title)

        self.info_label = QLabel(
            "Dashboard data will appear here."
        )
        self.info_label.setObjectName("PageSubtitle")
        self.info_label.setWordWrap(True)

        activity_layout.addWidget(self.info_label)

        self.last_updated_label = QLabel("Last updated: --")
        self.last_updated_label.setObjectName("PageSubtitle")

        activity_layout.addWidget(self.last_updated_label)
        activity_layout.addStretch()

        layout.addWidget(activity_card)
        layout.addStretch()

    def create_card(self, title):
        card = QFrame()
        card.setObjectName("Card")
        card.setMinimumHeight(125)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")

        value_label = QLabel("--")
        value_label.setObjectName("CardValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()

        return card, value_label

    def load_dashboard_data(self):
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Loading...")

        try:
            # Fetch active records from database.
            members = get_all_members(
                active_only=True,
                limit=100000,
                offset=0
            )

            trainers = get_all_trainers(
                active_only=True,
                limit=100000,
                offset=0
            )

            memberships = get_all_memberships(
                status="active",
                limit=100000,
                offset=0
            )

            today_attendance = get_daily_attendance_count(
                date.today()
            )

            # Update dashboard cards.
            self.member_value.setText(str(len(members)))
            self.trainer_value.setText(str(len(trainers)))
            self.membership_value.setText(str(len(memberships)))
            self.attendance_value.setText(str(today_attendance))

            self.info_label.setText(
                "All dashboard statistics were loaded successfully "
                "from the database."
            )

            self.last_updated_label.setText(
                "Last updated: "
                + datetime.now().strftime("%d %b %Y, %I:%M:%S %p")
            )

        except Exception as error:
            self.info_label.setText(
                "Could not load dashboard data. "
                "Check your database connection and try refreshing."
            )

            QMessageBox.critical(
                self,
                "Dashboard Error",
                f"Unable to load dashboard data:\n\n{error}"
            )

        finally:
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("Refresh")
