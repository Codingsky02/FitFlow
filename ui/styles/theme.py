
APP_STYLE = """
QMainWindow {
    background-color: #f4f6fa;
}

QWidget {
    font-family: 'Segoe UI';
    color: #202938;
}

#Sidebar {
    background-color: #172033;
}

#Brand {
    color: white;
    font-size: 25px;
    font-weight: bold;
    padding: 15px;
}

#SidebarSubtitle {
    color: #9ca9bd;
    font-size: 11px;
    padding-left: 18px;
}

QPushButton#NavButton {
    background-color: transparent;
    color: #c5cede;
    border: none;
    border-radius: 8px;
    padding: 13px 16px;
    text-align: left;
    font-size: 14px;
}

QPushButton#NavButton:hover {
    background-color: #29364e;
    color: white;
}

QPushButton#NavButton:checked {
    background-color: #315efb;
    color: white;
    font-weight: bold;
}

#MainContent {
    background-color: #f4f6fa;
}

#PageTitle {
    font-size: 26px;
    font-weight: bold;
    color: #172033;
}

#PageSubtitle {
    font-size: 13px;
    color: #778197;
}

#Card {
    background-color: white;
    border: 1px solid #e7eaf0;
    border-radius: 12px;
}

#CardTitle {
    color: #778197;
    font-size: 13px;
}

#CardValue {
    color: #172033;
    font-size: 27px;
    font-weight: bold;
}

#SectionTitle {
    color: #172033;
    font-size: 17px;
    font-weight: bold;
}

QPushButton {
    padding: 8px 14px;
    border-radius: 6px;
    background-color: #e8edf7;
}

QPushButton#PrimaryButton {
    background-color: #315efb;
    color: white;
    font-weight: bold;
}

QPushButton#PrimaryButton:hover {
    background-color: #244bd4;
}

QLineEdit, QComboBox, QDateEdit, QPlainTextEdit {
    background-color: white;
    color: #202938;
    border: 1px solid #dce1ea;
    border-radius: 6px;
    padding: 8px;
}

QTableWidget {
    background-color: white;
    color: #202938;
    border: 1px solid #e7eaf0;
    border-radius: 8px;
    gridline-color: #edf0f5;
    selection-background-color: #dce7ff;
    selection-color: #172033;
}

QHeaderView::section {
    background-color: #f0f3f8;
    color: #334155;
    padding: 10px;
    border: none;
    font-weight: bold;
}

/* Message Boxes */
QMessageBox {
    background-color: #FFFFFF;
}

QMessageBox QLabel {
    color: #334155;
    font-size: 14px;
    padding: 8px;
}

QMessageBox QPushButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 8px 22px;
    min-width: 65px;
    font-weight: bold;
}

QMessageBox QPushButton:hover {
    background-color: #1D4ED8;
}


/* Add/Edit Dialogs */
QDialog {
    background-color: #FFFFFF;
}

QDialog QLabel {
    color: #334155;
    font-size: 13px;
}

QDialog QLineEdit,
QDialog QComboBox,
QDialog QDateEdit,
QDialog QPlainTextEdit {
    background-color: #F8FAFC;
    color: #202938;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 9px;
    selection-background-color: #BFDBFE;
    selection-color: #172033;
}

QDialog QLineEdit:focus,
QDialog QComboBox:focus,
QDialog QDateEdit:focus,
QDialog QPlainTextEdit:focus {
    border: 1px solid #2563EB;
    background-color: #FFFFFF;
}

QDialog QCheckBox {
    color: #334155;
    spacing: 8px;
}

QDialog QCheckBox::indicator {
    width: 16px;
    height: 16px;
}

QDialogButtonBox QPushButton {
    background-color: #E8EDF7;
    color: #334155;
    border: none;
    border-radius: 7px;
    padding: 9px 20px;
    min-width: 75px;
    font-weight: bold;
}

QDialogButtonBox QPushButton:hover {
    background-color: #DCE7FF;
}

QDialogButtonBox QPushButton[text="Save"] {
    background-color: #2563EB;
    color: #FFFFFF;
}

QDialogButtonBox QPushButton[text="Save"]:hover {
    background-color: #1D4ED8;
}
"""
