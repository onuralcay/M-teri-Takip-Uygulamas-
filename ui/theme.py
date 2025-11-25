
PRIMARY_COLOR = "#1a2b4c"  # Dark Blue
ACCENT_COLOR = "#0d6efd"   # Bright Blue for buttons
BACKGROUND_COLOR = "#f4f6f8" # Light Gray for content area
TEXT_COLOR = "#212529"
SIDEBAR_WIDTH = 250

STYLESHEET = """
QMainWindow {
    background-color: #f4f6f9;
}

QDialog {
    background-color: white;
}

/* Sidebar Styling */
QWidget#sidebar {
    background-color: #2c3e50;
    color: white;
    border-right: 1px solid #2c3e50;
}

QPushButton#sidebar_btn {
    background-color: transparent;
    color: #ecf0f1;
    text-align: left;
    padding: 15px 25px;
    border: none;
    border-left: 4px solid transparent;
    font-size: 14px;
    font-weight: 500;
}

QPushButton#sidebar_btn:hover {
    background-color: #34495e;
    color: white;
    border-left: 4px solid #3498db;
}

QPushButton#sidebar_btn:checked {
    background-color: #34495e;
    color: white;
    border-left: 4px solid #3498db;
    font-weight: bold;
}

/* Top Bar Styling */
QWidget#top_bar {
    background-color: white;
    border-bottom: 1px solid #e0e0e0;
}

QLabel#page_title {
    font-size: 22px;
    font-weight: 600;
    color: #34495e;
    padding: 0px;
}

/* Content Area */
QWidget#content_area {
    background-color: #f4f6f9;
}

/* Table Styling */
QTableWidget {
    background-color: white;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
    gridline-color: #f0f0f0;
    selection-background-color: #e3f2fd;
    selection-color: #1565c0;
    outline: none;
}

QHeaderView::section {
    background-color: #f8f9fa;
    padding: 12px;
    border: none;
    border-bottom: 2px solid #e0e0e0;
    font-weight: 600;
    color: #5f6368;
    text-transform: uppercase;
    font-size: 12px;
}

QTableWidget::item {
    padding: 12px;
    border-bottom: 1px solid #f0f0f0;
    color: #333;
}

QTableWidget::item:selected {
    background-color: #e3f2fd;
    color: #1565c0;
}

/* Button Styling */
QPushButton {
    padding: 10px 20px;
    border-radius: 6px;
    font-weight: 600;
    font-size: 13px;
}

QPushButton#primary_btn {
    background-color: #3498db;
    color: white;
    border: 1px solid #2980b9;
}

QPushButton#primary_btn:hover {
    background-color: #2980b9;
}

QPushButton#primary_btn:pressed {
    background-color: #2573a7;
}

QPushButton#secondary_btn {
    background-color: #95a5a6;
    color: white;
    border: 1px solid #7f8c8d;
}

QPushButton#secondary_btn:hover {
    background-color: #7f8c8d;
}

QPushButton#secondary_btn:pressed {
    background-color: #707b7c;
}

QPushButton#danger_btn {
    background-color: #e74c3c;
    color: white;
    border: 1px solid #c0392b;
}

QPushButton#danger_btn:hover {
    background-color: #c0392b;
}

QPushButton#danger_btn:pressed {
    background-color: #a93226;
}

QPushButton#info_btn {
    background-color: #17a2b8;
    color: white;
    border: 1px solid #138496;
}

QPushButton#info_btn:hover {
    background-color: #138496;
}

QPushButton#info_btn:pressed {
    background-color: #117a8b;
}

/* Input Fields */
QLineEdit {
    padding: 10px;
    border: 1px solid #dce0e4;
    border-radius: 6px;
    background-color: white;
    selection-background-color: #3498db;
}

QLineEdit:focus {
    border: 1px solid #3498db;
}

QComboBox {
    padding: 10px;
    border: 1px solid #dce0e4;
    border-radius: 6px;
    background-color: white;
}

QComboBox:focus {
    border: 1px solid #3498db;
}

QComboBox::drop-down {
    border: none;
    padding-right: 10px;
}

QTextEdit, QDateEdit {
    padding: 10px;
    border: 1px solid #dce0e4;
    border-radius: 6px;
    background-color: white;
}

QTextEdit:focus, QDateEdit:focus {
    border: 1px solid #3498db;
}

/* Scrollbar */
QScrollBar:vertical {
    border: none;
    background: #f1f1f1;
    width: 10px;
    margin: 0px 0px 0px 0px;
}

QScrollBar::handle:vertical {
    background: #c1c1c1;
    min-height: 20px;
    border-radius: 5px;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""
