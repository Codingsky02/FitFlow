
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
)


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(35, 30, 35, 30)
        layout.setSpacing(22)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Welcome back! Here is your gym's overview."
        )
        subtitle.setObjectName("PageSubtitle")

        layout.addWidget(title)
        layout.addWidget(subtitle)

        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(15)

        cards = [
            ("Total Members", "1,250"),
            ("Active Trainers", "18"),
            ("Active Memberships", "940"),
            ("Today's Attendance", "86"),
        ]

        for card_title, value in cards:
            cards_layout.addWidget(
                self.create_card(card_title, value)
            )

        layout.addLayout(cards_layout)

        activity_card = QFrame()
        activity_card.setObjectName("Card")

        activity_layout = QVBoxLayout(activity_card)
        activity_layout.setContentsMargins(20, 20, 20, 20)

        activity_title = QLabel("Recent Activity")
        activity_title.setObjectName("SectionTitle")
        activity_layout.addWidget(activity_title)

        activities = [
            "New member registered",
            "Membership payment received",
            "Member checked in",
            "PT session completed",
        ]

        for activity in activities:
            label = QLabel(f"•  {activity}")
            label.setStyleSheet(
                "color: #536078; padding: 8px;"
            )
            activity_layout.addWidget(label)

        activity_layout.addStretch()
        layout.addWidget(activity_card)
        layout.addStretch()

    def create_card(self, title, value):
        card = QFrame()
        card.setObjectName("Card")
        card.setMinimumHeight(125)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")

        value_label = QLabel(value)
        value_label.setObjectName("CardValue")

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()

        return card
