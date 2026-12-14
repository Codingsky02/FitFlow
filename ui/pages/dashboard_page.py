
from datetime import date, datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QScrollArea,
    QComboBox,
    QProgressBar,
    QGridLayout,
    QSizePolicy,
)

from PySide6.QtCore import Qt, Signal, QThread
from PySide6.QtGui import QPainter

from PySide6.QtCharts import (
    QChart,
    QChartView,
    QBarSeries,
    QBarSet,
    QBarCategoryAxis,
    QValueAxis,
    QPieSeries,
)

from api_client import APIClient


# ============================================================
# BACKGROUND DASHBOARD WORKER
# ============================================================


class DashboardWorker(QThread):

    data_loaded = Signal(dict)

    def __init__(
        self,
        api_client,
        selected_month,
        full_load=True,
    ):
        super().__init__()

        self.base_url = api_client.base_url
        self.timeout = api_client.timeout

        self.auth_header = (
            api_client.session.headers.get("Authorization")
        )

        self.selected_month = selected_month
        self.full_load = full_load

    def fetch_endpoint(self, endpoint, params=None):

        client = APIClient(
            base_url=self.base_url,
            timeout=self.timeout,
        )

        try:

            if self.auth_header:
                client.session.headers["Authorization"] = (
                    self.auth_header
                )

            return client.get(
                endpoint,
                params=params,
            )

        finally:
            client.close()

    def run(self):

        jobs = {}

        if self.full_load:

            jobs.update({
                "dashboard": (
                    "/analytics/dashboard/summary",
                    None,
                ),
                "financial": (
                    "/analytics/financial/summary",
                    None,
                ),
                "health": (
                    "/analytics/dashboard/health",
                    None,
                ),
                "trend": (
                    "/analytics/financial/last-six-months",
                    None,
                ),
            })

        if self.selected_month:

            year_text, month_text = (
                self.selected_month.split("-")
            )

            params = {
                "year": int(year_text),
                "month": int(month_text),
            }

            jobs.update({
                "monthly": (
                    "/analytics/financial/monthly",
                    params,
                ),
                "breakdown": (
                    "/analytics/financial/expenses/breakdown",
                    params,
                ),
            })

        results = {}

        with ThreadPoolExecutor(max_workers=6) as executor:

            futures = {
                executor.submit(
                    self.fetch_endpoint,
                    endpoint,
                    params,
                ): key

                for key, (endpoint, params) in jobs.items()
            }

            for future in as_completed(futures):

                key = futures[future]

                try:
                    results[key] = future.result()

                except Exception as error:

                    results[key] = {
                        "_error": str(error)
                    }

        self.data_loaded.emit(results)


# ============================================================
# CLICKABLE KPI CARD
# ============================================================


class ClickableCard(QFrame):

    clicked = Signal()

    def __init__(self):
        super().__init__()

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.setToolTip("Click to open details")

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

        super().mousePressEvent(event)


# ============================================================
# DASHBOARD PAGE
# ============================================================


class DashboardPage(QWidget):

    def __init__(self, api_client):
        super().__init__()

        self.api_client = api_client
        self.navigation_callback = None

        # Keep worker references alive.
        self._workers = []

        self.setObjectName("DashboardPage")

        self.setStyleSheet("""
            QWidget#DashboardPage {
                background-color: #F4F6FA;
                color: #1E293B;
                font-family: "Segoe UI";
            }

            QScrollArea {
                background-color: #F4F6FA;
                border: none;
            }

            QWidget#DashboardContent {
                background-color: #F4F6FA;
            }

            QLabel#PageTitle {
                color: #172033;
                font-size: 27px;
                font-weight: 700;
            }

            QLabel#PageSubtitle {
                color: #64748B;
                font-size: 13px;
            }

            QFrame#Card {
                background-color: #FFFFFF;
                border: 1px solid #E5EAF2;
                border-radius: 12px;
            }

            QFrame#Card:hover {
                background-color: #F8FAFF;
                border: 1px solid #B8C8FF;
            }

            QLabel#CardTitle {
                color: #64748B;
                font-size: 13px;
                font-weight: 600;
                background: transparent;
            }

            QLabel#CardValue {
                color: #172033;
                font-size: 25px;
                font-weight: 700;
                background: transparent;
            }

            QLabel#SectionTitle {
                color: #172033;
                font-size: 17px;
                font-weight: 700;
                background: transparent;
            }

            QPushButton#PrimaryButton {
                background-color: #315EFB;
                color: #FFFFFF;
                border: none;
                border-radius: 7px;
                padding: 10px 20px;
                font-weight: 600;
            }

            QPushButton#PrimaryButton:hover {
                background-color: #244BD1;
            }

            QPushButton#PrimaryButton:disabled {
                background-color: #94A3B8;
                color: #FFFFFF;
            }

            QComboBox {
                background: #FFFFFF;
                color: #172033;
                border: 1px solid #DCE3ED;
                border-radius: 6px;
                padding: 7px 10px;
            }

            QComboBox QAbstractItemView {
                background: #FFFFFF;
                color: #172033;
                selection-background-color: #E8EEFF;
                selection-color: #172033;
            }

            QChartView {
                background: transparent;
                border: none;
            }

            QProgressBar {
                background-color: #E9EEF5;
                border: none;
                border-radius: 5px;
                height: 8px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #315EFB;
                border-radius: 5px;
            }
        """)

        self.setup_ui()
        self.load_dashboard_data()

    # ========================================================
    # NAVIGATION
    # ========================================================

    def set_navigation_callback(self, callback):
        self.navigation_callback = callback

    def navigate_to(self, index):

        if self.navigation_callback:
            self.navigation_callback(index)

    # ========================================================
    # BACKGROUND WORKER MANAGEMENT
    # ========================================================

    def start_dashboard_worker(self, full_load=True):

        selected_month = self.month_selector.currentData()

        worker = DashboardWorker(
            self.api_client,
            selected_month,
            full_load,
        )

        worker.data_loaded.connect(
            lambda data,
            month=selected_month,
            full=full_load:
                self.handle_dashboard_data(
                    data,
                    month,
                    full,
                )
        )

        self._workers.append(worker)

        worker.finished.connect(
            lambda w=worker:
                self._workers.remove(w)
                if w in self._workers
                else None
        )

        worker.start()

    # ========================================================
    # UI SETUP
    # ========================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            0, 0, 0, 0
        )

        main_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        scroll_area.setFrameShape(
            QFrame.Shape.NoFrame
        )

        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        content = QWidget()
        content.setObjectName("DashboardContent")

        layout = QVBoxLayout(content)

        layout.setContentsMargins(
            24, 20, 24, 20
        )

        layout.setSpacing(14)

        # HEADER

        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        title_section = QVBoxLayout()
        title_section.setSpacing(3)

        title = QLabel("Dashboard")
        title.setObjectName("PageTitle")

        subtitle = QLabel(
            "Your gym's performance at a glance."
        )

        subtitle.setObjectName("PageSubtitle")

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        header_layout.addLayout(title_section)
        header_layout.addStretch()

        self.refresh_button = QPushButton("Refresh")

        self.refresh_button.setObjectName(
            "PrimaryButton"
        )

        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.refresh_button.clicked.connect(
            self.load_dashboard_data
        )

        header_layout.addWidget(
            self.refresh_button
        )

        layout.addLayout(header_layout)

        # KPI CARDS

        cards_layout = QGridLayout()
        cards_layout.setSpacing(12)

        self.member_card, self.member_value = (
            self.create_card("Active Members")
        )

        self.trainer_card, self.trainer_value = (
            self.create_card("Active Trainers")
        )

        self.membership_card, self.membership_value = (
            self.create_card("Active Memberships")
        )

        self.attendance_card, self.attendance_value = (
            self.create_card("Today's Attendance")
        )

        self.member_card.clicked.connect(
            lambda: self.navigate_to(1)
        )

        self.trainer_card.clicked.connect(
            lambda: self.navigate_to(2)
        )

        self.membership_card.clicked.connect(
            lambda: self.navigate_to(3)
        )

        self.attendance_card.clicked.connect(
            lambda: self.navigate_to(5)
        )

        cards_layout.addWidget(
            self.member_card, 0, 0
        )

        cards_layout.addWidget(
            self.trainer_card, 0, 1
        )

        cards_layout.addWidget(
            self.membership_card, 0, 2
        )

        cards_layout.addWidget(
            self.attendance_card, 0, 3
        )

        for column in range(4):
            cards_layout.setColumnStretch(
                column, 1
            )

        layout.addLayout(cards_layout)

        # GYM HEALTH SCORE

        self.create_health_score_card(layout)

        # LIFETIME FINANCIAL OVERVIEW

        financial_card = QFrame()
        financial_card.setObjectName("Card")

        financial_layout = QVBoxLayout(
            financial_card
        )

        financial_layout.setContentsMargins(
            18, 15, 18, 15
        )

        financial_layout.setSpacing(10)

        financial_title = QLabel(
            "Financial Overview"
        )

        financial_title.setObjectName(
            "SectionTitle"
        )

        financial_layout.addWidget(
            financial_title
        )

        financial_values = QGridLayout()

        financial_values.setHorizontalSpacing(24)
        financial_values.setVerticalSpacing(8)

        self.revenue_value = (
            self.create_financial_item(
                financial_values,
                "Total Revenue",
                0,
                0,
            )
        )

        self.expense_value = (
            self.create_financial_item(
                financial_values,
                "Total Expenses",
                0,
                1,
            )
        )

        self.profit_value = (
            self.create_financial_item(
                financial_values,
                "Net Profit",
                0,
                2,
            )
        )

        for column in range(3):
            financial_values.setColumnStretch(
                column, 1
            )

        financial_layout.addLayout(
            financial_values
        )

        layout.addWidget(financial_card)

        # MONTHLY FINANCIAL ANALYTICS

        monthly_card = QFrame()
        monthly_card.setObjectName("Card")

        monthly_layout = QVBoxLayout(
            monthly_card
        )

        monthly_layout.setContentsMargins(
            18, 15, 18, 15
        )

        monthly_layout.setSpacing(10)

        monthly_header = QHBoxLayout()
        monthly_header.setSpacing(10)

        monthly_title = QLabel(
            "Monthly Financial Analytics"
        )

        monthly_title.setObjectName(
            "SectionTitle"
        )

        self.month_selector = QComboBox()
        self.month_selector.setMinimumWidth(145)

        today = date.today()

        for offset in range(12):

            month_index = today.month - offset
            year = today.year

            while month_index <= 0:
                month_index += 12
                year -= 1

            selected_date = date(
                year,
                month_index,
                1,
            )

            self.month_selector.addItem(
                selected_date.strftime("%B %Y"),
                f"{year}-{month_index:02d}",
            )

        self.month_selector.currentIndexChanged.connect(
            self.load_monthly_financial_data
        )

        monthly_header.addWidget(monthly_title)
        monthly_header.addStretch()

        monthly_header.addWidget(
            QLabel("Month:")
        )

        monthly_header.addWidget(
            self.month_selector
        )

        monthly_layout.addLayout(
            monthly_header
        )

        monthly_values = QGridLayout()

        monthly_values.setHorizontalSpacing(24)
        monthly_values.setVerticalSpacing(8)

        self.monthly_revenue_value = (
            self.create_financial_item(
                monthly_values,
                "Monthly Revenue",
                0,
                0,
            )
        )

        self.monthly_expense_value = (
            self.create_financial_item(
                monthly_values,
                "Monthly Expenses",
                0,
                1,
            )
        )

        self.monthly_profit_value = (
            self.create_financial_item(
                monthly_values,
                "Monthly Net Profit",
                0,
                2,
            )
        )

        for column in range(3):
            monthly_values.setColumnStretch(
                column, 1
            )

        monthly_layout.addLayout(
            monthly_values
        )

        self.monthly_status_label = QLabel(
            "Select a month to view its financial summary."
        )

        self.monthly_status_label.setObjectName(
            "PageSubtitle"
        )

        self.monthly_status_label.setWordWrap(
            True
        )

        monthly_layout.addWidget(
            self.monthly_status_label
        )

        layout.addWidget(monthly_card)

        # FINANCIAL CHARTS

        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(12)

        trend_card = QFrame()
        trend_card.setObjectName("Card")

        trend_layout = QVBoxLayout(trend_card)

        trend_layout.setContentsMargins(
            14, 13, 14, 13
        )

        trend_layout.setSpacing(8)

        trend_title = QLabel(
            "Revenue vs Expenses"
        )

        trend_title.setObjectName(
            "SectionTitle"
        )

        trend_layout.addWidget(trend_title)

        self.trend_chart = QChart()

        self.trend_chart.setBackgroundVisible(
            False
        )

        self.trend_chart.setTitle(
            "Last 6 Months"
        )

        self.trend_chart.setAnimationOptions(
            QChart.AnimationOption.SeriesAnimations
        )

        self.trend_chart.legend().setVisible(
            True
        )

        self.trend_chart_view = QChartView(
            self.trend_chart
        )

        self.trend_chart_view.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        self.trend_chart_view.setMinimumHeight(
            245
        )

        self.trend_chart_view.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        trend_layout.addWidget(
            self.trend_chart_view
        )

        pie_card = QFrame()
        pie_card.setObjectName("Card")

        pie_layout = QVBoxLayout(pie_card)

        pie_layout.setContentsMargins(
            14, 13, 14, 13
        )

        pie_layout.setSpacing(8)

        pie_title = QLabel(
            "Expense Breakdown"
        )

        pie_title.setObjectName(
            "SectionTitle"
        )

        pie_layout.addWidget(pie_title)

        self.pie_chart = QChart()

        self.pie_chart.setBackgroundVisible(
            False
        )

        self.pie_chart.setTitle(
            "Selected Month"
        )

        self.pie_chart.legend().setVisible(
            True
        )

        self.pie_chart_view = QChartView(
            self.pie_chart
        )

        self.pie_chart_view.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        self.pie_chart_view.setMinimumHeight(
            245
        )

        self.pie_chart_view.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        pie_layout.addWidget(
            self.pie_chart_view
        )

        charts_layout.addWidget(
            trend_card, 2
        )

        charts_layout.addWidget(
            pie_card, 1
        )

        layout.addLayout(charts_layout)

        # DASHBOARD INFORMATION

        activity_card = QFrame()
        activity_card.setObjectName("Card")

        activity_layout = QHBoxLayout(
            activity_card
        )

        activity_layout.setContentsMargins(
            16, 11, 16, 11
        )

        activity_layout.setSpacing(15)

        self.info_label = QLabel(
            "Dashboard data will appear here."
        )

        self.info_label.setObjectName(
            "PageSubtitle"
        )

        self.info_label.setWordWrap(True)

        self.last_updated_label = QLabel(
            "Last updated: --"
        )

        self.last_updated_label.setObjectName(
            "PageSubtitle"
        )

        self.last_updated_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        activity_layout.addWidget(
            self.info_label, 1
        )

        activity_layout.addWidget(
            self.last_updated_label
        )

        layout.addWidget(activity_card)
        layout.addStretch()

        scroll_area.setWidget(content)

        main_layout.addWidget(scroll_area)

    # ========================================================
    # KPI CARD
    # ========================================================

    def create_card(self, title):

        card = ClickableCard()
        card.setObjectName("Card")

        card.setMinimumHeight(105)

        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        card_layout = QVBoxLayout(card)

        card_layout.setContentsMargins(
            15, 12, 15, 12
        )

        card_layout.setSpacing(5)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")
        title_label.setWordWrap(True)

        title_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        value_label = QLabel("--")
        value_label.setObjectName("CardValue")

        value_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        hint_label = QLabel("View details →")

        hint_label.setStyleSheet(
            "color: #315efb; font-size: 11px;"
        )

        hint_label.setAttribute(
            Qt.WidgetAttribute.WA_TransparentForMouseEvents
        )

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()
        card_layout.addWidget(hint_label)

        return card, value_label

    # ========================================================
    # FINANCIAL ITEM
    # ========================================================

    def create_financial_item(
        self,
        layout,
        title,
        row,
        column,
    ):

        item = QVBoxLayout()
        item.setSpacing(4)

        title_label = QLabel(title)
        title_label.setObjectName("CardTitle")

        value_label = QLabel("₹0.00")
        value_label.setObjectName("CardValue")
        value_label.setWordWrap(True)

        item.addWidget(title_label)
        item.addWidget(value_label)

        layout.addLayout(
            item,
            row,
            column,
        )

        return value_label

    # ========================================================
    # GYM HEALTH SCORE CARD
    # ========================================================

    def create_health_score_card(self, layout):

        card = QFrame()
        card.setObjectName("Card")

        card_layout = QVBoxLayout(card)

        card_layout.setContentsMargins(
            18, 14, 18, 14
        )

        card_layout.setSpacing(10)

        header = QHBoxLayout()

        title = QLabel(
            "FitFlow Gym Health Score"
        )

        title.setObjectName(
            "SectionTitle"
        )

        self.health_status_label = QLabel(
            "CALCULATING"
        )

        self.health_status_label.setStyleSheet("""
            color: #64748B;
            font-weight: 700;
            padding: 5px 9px;
            border-radius: 6px;
            background-color: #F1F5F9;
        """)

        header.addWidget(title)
        header.addStretch()
        header.addWidget(
            self.health_status_label
        )

        card_layout.addLayout(header)

        score_layout = QHBoxLayout()
        score_layout.setSpacing(8)

        self.health_score_label = QLabel("--")

        self.health_score_label.setStyleSheet("""
            font-size: 42px;
            font-weight: 800;
            color: #172033;
        """)

        score_suffix = QLabel("/ 100")

        score_suffix.setStyleSheet("""
            font-size: 16px;
            color: #64748B;
        """)

        score_layout.addWidget(
            self.health_score_label
        )

        score_layout.addWidget(score_suffix)
        score_layout.addStretch()

        card_layout.addLayout(score_layout)

        self.health_progress = QProgressBar()

        self.health_progress.setRange(0, 100)
        self.health_progress.setValue(0)
        self.health_progress.setTextVisible(False)
        self.health_progress.setFixedHeight(9)

        card_layout.addWidget(
            self.health_progress
        )

        component_grid = QGridLayout()

        component_grid.setHorizontalSpacing(22)
        component_grid.setVerticalSpacing(9)

        self.health_component_bars = {}

        component_names = {
            "financial": "Financial Health",
            "membership": "Membership Health",
            "attendance": "Attendance Health",
            "personal_training": "Personal Training",
        }

        positions = {
            "financial": (0, 0),
            "membership": (0, 1),
            "attendance": (1, 0),
            "personal_training": (1, 1),
        }

        for key, name in component_names.items():

            component_layout = QVBoxLayout()
            component_layout.setSpacing(4)

            component_header = QHBoxLayout()

            name_label = QLabel(name)

            name_label.setStyleSheet(
                "color: #64748B; font-size: 12px;"
                "font-weight: 600;"
            )

            score_label = QLabel("--")

            score_label.setStyleSheet(
                "color: #172033; font-size: 12px;"
                "font-weight: 700;"
            )

            component_header.addWidget(name_label)
            component_header.addStretch()
            component_header.addWidget(score_label)

            progress = QProgressBar()

            progress.setRange(0, 100)
            progress.setValue(0)
            progress.setTextVisible(False)
            progress.setFixedHeight(7)

            component_layout.addLayout(
                component_header
            )

            component_layout.addWidget(progress)

            row, column = positions[key]

            component_grid.addLayout(
                component_layout,
                row,
                column,
            )

            self.health_component_bars[key] = {
                "score_label": score_label,
                "progress": progress,
            }

        component_grid.setColumnStretch(0, 1)
        component_grid.setColumnStretch(1, 1)

        card_layout.addLayout(component_grid)

        self.health_message_label = QLabel(
            "Health insights will appear here."
        )

        self.health_message_label.setWordWrap(
            True
        )

        self.health_message_label.setStyleSheet(
            "color: #64748B; font-size: 12px;"
        )

        card_layout.addWidget(
            self.health_message_label
        )

        layout.addWidget(card)

    # ========================================================
    # HEALTH SCORE COLORS
    # ========================================================

    def get_health_color(self, score):

        if score >= 80:
            return "#16A34A"

        if score >= 65:
            return "#2563EB"

        if score >= 45:
            return "#D97706"

        return "#DC2626"

    # ========================================================
    # APPLY GYM HEALTH SCORE
    # ========================================================

    def apply_gym_health_score(self, result):

        score = result.get("overall_score")

        status = result.get(
            "status",
            "insufficient_data",
        )

        components = result.get(
            "components", {}
        )

        if score is None:

            self.health_score_label.setText("--")

            self.health_status_label.setText(
                "INSUFFICIENT DATA"
            )

            self.health_progress.setValue(0)

            self.health_message_label.setText(
                result.get(
                    "message",
                    "Not enough data to calculate gym health.",
                )
            )

            for item in self.health_component_bars.values():

                item["score_label"].setText("N/A")
                item["progress"].setValue(0)

            return

        score = float(score)

        color = self.get_health_color(score)

        self.health_score_label.setText(
            f"{score:.1f}"
        )

        self.health_score_label.setStyleSheet(
            f"font-size: 42px;"
            f"font-weight: 800;"
            f"color: {color};"
        )

        self.health_status_label.setText(
            status.replace("_", " ").upper()
        )

        self.health_status_label.setStyleSheet(
            f"color: {color};"
            "font-weight: 700;"
            "padding: 5px 9px;"
            "border-radius: 6px;"
            "background-color: #F1F5F9;"
        )

        self.health_progress.setValue(
            max(0, min(100, round(score)))
        )

        self.health_progress.setStyleSheet(f"""
            QProgressBar {{
                background-color: #E9EEF5;
                border: none;
                border-radius: 5px;
            }}

            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 5px;
            }}
        """)

        for key, item in self.health_component_bars.items():

            component = components.get(key, {})

            component_score = component.get("score")

            available = component.get(
                "available", False
            )

            if not available or component_score is None:

                item["score_label"].setText("N/A")
                item["progress"].setValue(0)
                item["progress"].setStyleSheet("")

                continue

            component_score = float(component_score)

            component_color = self.get_health_color(
                component_score
            )

            item["score_label"].setText(
                f"{component_score:.1f}/100"
            )

            item["score_label"].setStyleSheet(
                f"color: {component_color};"
                "font-size: 12px;"
                "font-weight: 700;"
            )

            item["progress"].setValue(
                max(
                    0,
                    min(100, round(component_score)),
                )
            )

            item["progress"].setStyleSheet(f"""
                QProgressBar {{
                    background-color: #E9EEF5;
                    border: none;
                    border-radius: 4px;
                }}

                QProgressBar::chunk {{
                    background-color: {component_color};
                    border-radius: 4px;
                }}
            """)

        self.health_message_label.setText(
            result.get(
                "message",
                "Gym health score calculated successfully.",
            )
        )

    # ========================================================
    # MONTHLY FINANCIAL DATA
    # ========================================================

    def load_monthly_financial_data(self):

        selected_month = (
            self.month_selector.currentData()
        )

        if not selected_month:
            return

        self.monthly_status_label.setText(
            "Loading monthly financial data..."
        )

        self.start_dashboard_worker(
            full_load=False
        )

    def apply_monthly_financial_data(
        self,
        summary,
        breakdown,
        selected_month,
    ):

        if (
            selected_month
            != self.month_selector.currentData()
        ):
            return

        if "_error" in summary:

            self.monthly_status_label.setText(
                "Could not load monthly financial data."
            )

            return

        try:

            revenue = float(summary["revenue"])
            expenses = float(summary["expenses"])
            profit = float(summary["net_profit"])

            self.monthly_revenue_value.setText(
                f"₹{revenue:,.2f}"
            )

            self.monthly_expense_value.setText(
                f"₹{expenses:,.2f}"
            )

            self.monthly_profit_value.setText(
                f"₹{profit:,.2f}"
            )

            self.monthly_status_label.setText(
                "Showing completed payments and recorded expenses "
                f"for {self.month_selector.currentText()}."
            )

            if "_error" not in breakdown:

                self.apply_expense_pie_chart(
                    breakdown,
                    selected_month,
                )

        except (
            KeyError,
            TypeError,
            ValueError,
        ) as error:

            self.monthly_status_label.setText(
                "Invalid monthly financial data received."
            )

            print(
                f"Monthly analytics error: {error}"
            )

    # ========================================================
    # REVENUE VS EXPENSES BAR CHART
    # ========================================================

    def apply_revenue_expense_chart(self, data):

        self.trend_chart.removeAllSeries()

        for axis in self.trend_chart.axes():
            self.trend_chart.removeAxis(axis)

        self.trend_chart.setTitle(
            "Last 6 Months"
        )

        revenue_set = QBarSet("Revenue")
        expense_set = QBarSet("Expenses")

        categories = []

        for item in data:

            categories.append(item["label"])

            revenue_set.append(
                float(item["revenue"])
            )

            expense_set.append(
                float(item["expenses"])
            )

        if not categories:

            self.trend_chart.setTitle(
                "No financial data available"
            )

            return

        bar_series = QBarSeries()

        bar_series.append(revenue_set)
        bar_series.append(expense_set)

        self.trend_chart.addSeries(
            bar_series
        )

        axis_x = QBarCategoryAxis()
        axis_x.append(categories)

        axis_y = QValueAxis()

        axis_y.setTitleText("Amount (₹)")
        axis_y.setLabelFormat("%.0f")
        axis_y.setMin(0)

        max_value = max(
            [
                float(item["revenue"])
                for item in data
            ]
            +
            [
                float(item["expenses"])
                for item in data
            ]
            +
            [1]
        )

        axis_y.setMax(
            max_value * 1.2
        )

        self.trend_chart.addAxis(
            axis_x,
            Qt.AlignmentFlag.AlignBottom,
        )

        self.trend_chart.addAxis(
            axis_y,
            Qt.AlignmentFlag.AlignLeft,
        )

        bar_series.attachAxis(axis_x)
        bar_series.attachAxis(axis_y)

    # ========================================================
    # EXPENSE PIE CHART
    # ========================================================

    def apply_expense_pie_chart(
        self,
        breakdown,
        selected_month,
    ):

        if (
            selected_month
            != self.month_selector.currentData()
        ):
            return

        self.pie_chart.removeAllSeries()

        self.pie_chart.setTitle(
            f"Expenses - {self.month_selector.currentText()}"
        )

        if not breakdown:

            self.pie_chart.setTitle(
                "No expense data for this month"
            )

            return

        series = QPieSeries()

        for item in breakdown:

            amount = float(item["amount"])

            if amount <= 0:
                continue

            slice_item = series.append(
                item["category"],
                amount,
            )

            slice_item.setLabel(
                f'{item["category"]}: ₹{amount:,.2f}'
            )

            slice_item.setLabelVisible(True)

        if series.count() > 0:
            self.pie_chart.addSeries(series)
        else:
            self.pie_chart.setTitle(
                "No expense data for this month"
            )

    # ========================================================
    # LOAD DASHBOARD DATA
    # ========================================================

    def load_dashboard_data(self):

        self.refresh_button.setEnabled(False)

        self.refresh_button.setText(
            "Loading..."
        )

        self.info_label.setText(
            "Fetching latest dashboard data..."
        )

        self.start_dashboard_worker(
            full_load=True
        )

    # ========================================================
    # HANDLE BACKGROUND RESULTS
    # ========================================================

    def handle_dashboard_data(
        self,
        data,
        selected_month,
        full_load,
    ):

        errors = []

        # ----------------------------------------------------
        # MAIN DASHBOARD DATA
        # ----------------------------------------------------

        if full_load:

            summary = data.get(
                "dashboard", {}
            )

            financial = data.get(
                "financial", {}
            )

            if "_error" not in summary:

                today_attendance = summary.get(
                    "today_attendance", {}
                )

                self.member_value.setText(
                    str(
                        summary.get(
                            "active_members", 0
                        )
                    )
                )

                self.trainer_value.setText(
                    str(
                        summary.get(
                            "active_trainers", 0
                        )
                    )
                )

                self.membership_value.setText(
                    str(
                        summary.get(
                            "active_memberships", 0
                        )
                    )
                )

                self.attendance_value.setText(
                    str(
                        today_attendance.get(
                            "total_check_ins", 0
                        )
                    )
                )

            else:
                errors.append(
                    "Dashboard summary"
                )

            if "_error" not in financial:

                revenue = float(
                    financial.get(
                        "total_revenue", 0
                    )
                )

                expenses = float(
                    financial.get(
                        "total_expenses", 0
                    )
                )

                profit = float(
                    financial.get(
                        "net_profit", 0
                    )
                )

                self.revenue_value.setText(
                    f"₹{revenue:,.2f}"
                )

                self.expense_value.setText(
                    f"₹{expenses:,.2f}"
                )

                self.profit_value.setText(
                    f"₹{profit:,.2f}"
                )

            else:
                errors.append(
                    "Financial summary"
                )

            # HEALTH SCORE

            health = data.get(
                "health", {}
            )

            if "_error" not in health:

                self.apply_gym_health_score(
                    health
                )

            else:
                errors.append(
                    "Gym health"
                )

            # REVENUE CHART

            trend = data.get(
                "trend", {}
            )

            if "_error" not in trend:

                self.apply_revenue_expense_chart(
                    trend
                )

            else:
                errors.append(
                    "Financial chart"
                )

        # ----------------------------------------------------
        # MONTHLY DATA
        # ----------------------------------------------------

        if (
            selected_month
            == self.month_selector.currentData()
        ):

            monthly = data.get(
                "monthly", {}
            )

            breakdown = data.get(
                "breakdown", {}
            )

            if "_error" not in monthly:

                self.apply_monthly_financial_data(
                    monthly,
                    breakdown,
                    selected_month,
                )

            else:
                errors.append(
                    "Monthly financial data"
                )

        # ----------------------------------------------------
        # FINISH MAIN LOAD
        # ----------------------------------------------------

        if full_load:

            self.refresh_button.setEnabled(
                True
            )

            self.refresh_button.setText(
                "Refresh"
            )

            if not errors:

                self.info_label.setText(
                    "Dashboard data loaded successfully from FitFlow API."
                )

            else:

                self.info_label.setText(
                    "Some dashboard data could not be loaded: "
                    + ", ".join(errors)
                )

            self.last_updated_label.setText(
                "Last updated: "
                + datetime.now().strftime(
                    "%d %b %Y, %I:%M:%S %p"
                )
            )
