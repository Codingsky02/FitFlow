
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


class MainWindow(QMainWindow):

    def __init__(self, api_client=None, auth_manager=None):
        super().__init__()

        self.api_client = api_client
        self.auth_manager = auth_manager

        if self.api_client is None:
            raise ValueError(
                "An authenticated API client is required."
            )

        self.setWindowTitle("FitFlow - Gym Management")
        self.resize(1250, 780)
        self.setMinimumSize(950, 600)

        self.setStyleSheet(APP_STYLE)

        # Page instances are created only when required.
        self.page_widgets = [None] * 10

        self.page_factories = [
            self.create_dashboard_page,
            self.create_members_page,
            self.create_trainers_page,
            self.create_memberships_page,
            self.create_payments_page,
            self.create_attendance_page,
            self.create_personal_training_page,
            self.create_expenses_page,
            self.create_settings_page,
            self.create_ai_copilot_page,
        ]

        self.navigation_names = [
            "Dashboard",
            "Members",
            "Trainers",
            "Memberships",
            "Payments",
            "Attendance",
            "Personal Training",
            "Expenses",
            "Settings",
            "AI Copilot",
        ]

        self.navigation_buttons = []

        self.setup_ui()

    # ========================================================
    # UI SETUP
    # ========================================================

    def setup_ui(self):

        central_widget = QWidget()

        root_layout = QHBoxLayout(central_widget)

        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # SIDEBAR

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(sidebar)

        sidebar_layout.setContentsMargins(
            12, 20, 12, 20
        )

        sidebar_layout.setSpacing(8)

        brand = QLabel("FitFlow")
        brand.setObjectName("Brand")

        subtitle = QLabel(
            "GYM MANAGEMENT SYSTEM"
        )

        subtitle.setObjectName(
            "SidebarSubtitle"
        )

        sidebar_layout.addWidget(brand)
        sidebar_layout.addWidget(subtitle)
        sidebar_layout.addSpacing(25)

        # STACKED WIDGET

        self.pages = QStackedWidget()

        # NAVIGATION BUTTONS

        for index, name in enumerate(
            self.navigation_names
        ):

            button = QPushButton(name)

            button.setObjectName("NavButton")
            button.setCheckable(True)

            button.setCursor(
                Qt.CursorShape.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, i=index:
                    self.navigate_to(i)
            )

            sidebar_layout.addWidget(button)

            self.navigation_buttons.append(
                button
            )

        sidebar_layout.addStretch()

        # FOOTER

        footer = QLabel(
            "FitFlow Desktop v1.0"
        )

        footer.setStyleSheet(
            "color: #8996aa; padding: 12px;"
        )

        sidebar_layout.addWidget(footer)

        # ROOT LAYOUT

        root_layout.addWidget(sidebar)
        root_layout.addWidget(self.pages, 1)

        self.setCentralWidget(central_widget)

        # Only Dashboard is initialized at startup.
        self.navigate_to(0)

    # ========================================================
    # PAGE FACTORIES
    # ========================================================

    def create_dashboard_page(self):

        from ui.pages.dashboard_page import DashboardPage

        page = DashboardPage(self.api_client)

        page.set_navigation_callback(
            self.navigate_to
        )

        return page

    def create_members_page(self):

        from ui.pages.members_page import MembersPage

        return MembersPage(self.api_client)

    def create_trainers_page(self):

        from ui.pages.trainers_page import TrainersPage

        return TrainersPage(self.api_client)

    def create_memberships_page(self):

        from ui.pages.memberships_page import MembershipsPage

        return MembershipsPage(self.api_client)

    def create_payments_page(self):

        from ui.pages.payments_page import PaymentsPage

        return PaymentsPage(self.api_client)

    def create_attendance_page(self):

        from ui.pages.attendance_page import AttendancePage

        return AttendancePage(self.api_client)

    def create_personal_training_page(self):

        from ui.pages.personal_training_page import PersonalTrainingPage

        return PersonalTrainingPage(self.api_client )

    def create_expenses_page(self):

        from ui.pages.expenses_page import ExpensesPage

        return ExpensesPage(self.api_client)

    def create_settings_page(self):

        from ui.pages.settings_page import SettingsPage

        return SettingsPage(self.api_client)

    def create_ai_copilot_page(self):

        from ui.pages.ai_copilot_page import AICopilotPage

        return AICopilotPage(self.api_client)

    # ========================================================
    # LAZY PAGE INITIALIZATION
    # ========================================================

    def get_or_create_page(self, index):

        page = self.page_widgets[index]

        if page is not None:
            return page

        page = self.page_factories[index]()

        self.page_widgets[index] = page

        self.pages.addWidget(page)

        return page

    # ========================================================
    # NAVIGATION
    # ========================================================

    def navigate_to(self, index):

        if not 0 <= index < len(
            self.page_widgets
        ):
            return

        try:

            page = self.get_or_create_page(index)

            self.pages.setCurrentWidget(page)

            for button_index, button in enumerate(
                self.navigation_buttons
            ):

                button.setChecked(
                    button_index == index
                )

        except Exception as error:

            import traceback

            traceback.print_exc()

            from PySide6.QtWidgets import QMessageBox

            QMessageBox.critical(
                self,
                "Page Loading Error",
                f"Unable to open {self.navigation_names[index]}:\n\n"
                f"{error}",
            )

            # Keep the previous page selected.
