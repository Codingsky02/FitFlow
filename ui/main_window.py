
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QStackedWidget,
)
from PySide6.QtCore import Qt

from ui.styles.theme import APP_STYLE

from ui.pages.dashboard_page import DashboardPage
from ui.pages.members_page import MembersPage
from ui.pages.trainers_page import TrainersPage
from ui.pages.memberships_page import MembershipsPage
from ui.pages.payments_page import PaymentsPage
from ui.pages.attendance_page import AttendancePage
from ui.pages.personal_training_page import PersonalTrainingPage
from ui.pages.expenses_page import ExpensesPage
from ui.pages.settings_page import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("FitFlow - Gym Management")
        self.resize(1250, 780)
        self.setMinimumSize(950, 600)

        self.setStyleSheet(APP_STYLE)

        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        root_layout = QHBoxLayout(central_widget)

        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 20, 12, 20)
        sidebar_layout.setSpacing(8)

        brand = QLabel("FitFlow")
        brand.setObjectName("Brand")

        subtitle = QLabel("GYM MANAGEMENT SYSTEM")
        subtitle.setObjectName("SidebarSubtitle")

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(25)

        # Pages
        self.pages = QStackedWidget()

        self.page_widgets = [
            DashboardPage(),
            MembersPage(),
            TrainersPage(),
            MembershipsPage(),
            PaymentsPage(),
            AttendancePage(),
            PersonalTrainingPage(),
            ExpensesPage(),
            SettingsPage(),
        ]
        self.page_widgets[0].set_navigation_callback(
            self.navigate_to
        )

        self.navigation_buttons = []

        navigation_names = [
            "Dashboard",
            "Members",
            "Trainers",
            "Memberships",
            "Payments",
            "Attendance",
            "Personal Training",
            "Expenses",
            "Settings",
        ]

        for page in self.page_widgets:
            self.pages.addWidget(page)

        for index, name in enumerate(navigation_names):
            button = QPushButton(name)
            button.setObjectName("NavButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)

            button.clicked.connect(
                lambda checked=False, i=index:
                self.navigate_to(i)
            )

            sidebar_layout.addWidget(button)
            self.navigation_buttons.append(button)

        sidebar_layout.addStretch()

        footer = QLabel("FitFlow Desktop v1.0")
        footer.setStyleSheet(
            "color: #8996aa; padding: 12px;"
        )
        sidebar_layout.addWidget(footer)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.pages, 1)

        self.setCentralWidget(central_widget)

        self.navigate_to(0)

    def navigate_to(self, index):
        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(
            self.navigation_buttons
        ):
            button.setChecked(button_index == index)
