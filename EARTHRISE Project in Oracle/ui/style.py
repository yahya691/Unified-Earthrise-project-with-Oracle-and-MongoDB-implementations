APP_STYLE = """
/* ===========================
   GLASSMORPHISM THEME - OCEAN BLUE
   =========================== */

QWidget {
    background-color: #F0F8FC;        /* Light cyan-white base */
    color: #1A3A4A;                    /* Dark blue-gray text */
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}


/* ===========================
         TITLES
   =========================== */

QLabel#appTitle, QLabel.pageTitle {
    font-size: 28px;
    font-weight: bold;
    color: #0066B3;                   /* Ocean Blue */
}

QLabel {
    color: #1A3A4A;
}


/* ===========================
         SIDEBAR
   =========================== */

QFrame#sidebar {
    background-color: rgba(224, 240, 248, 0.8);
    border-radius: 12px;
    border: 1px solid rgba(100, 180, 220, 0.3);
}

QPushButton#sidebarBtn {
    background-color: rgba(0, 102, 179, 0.85);
    color: white;
    border-radius: 8px;
    padding: 10px 14px;
    font-weight: 600;
}

QPushButton#sidebarBtn:hover {
    background-color: rgba(0, 102, 179, 1.0);
    border: 1px solid rgba(100, 180, 220, 0.5);
}

QPushButton#sidebarBtn:pressed {
    background-color: rgba(0, 85, 153, 1.0);
}


/* ===========================
        MAIN BUTTONS
   =========================== */

QPushButton {
    background-color: rgba(0, 102, 179, 0.9);
    color: white;
    border-radius: 8px;
    padding: 12px 16px;
    border: 1px solid rgba(100, 180, 220, 0.4);
    font-weight: 600;
    height: 48px;
}

QPushButton:hover {
    background-color: rgba(0, 102, 179, 1.0);
    border: 1px solid rgba(100, 180, 220, 0.6);
    opacity: 0.95;
}

QPushButton:pressed {
    background-color: rgba(0, 85, 153, 1.0);
}

/* Primary Action Button */
QPushButton#primary, QPushButton#primaryBtn {
    background-color: rgba(0, 102, 179, 0.9);
    color: white;
    height: 54px;
    font-weight: bold;
    font-size: 14px;
}

QPushButton#primary:hover,
QPushButton#primaryBtn:hover {
    background-color: rgba(0, 102, 179, 1.0);
}

/* Secondary Button */
QPushButton#secondaryBtn {
    background-color: rgba(100, 180, 220, 0.6);
    color: #1A3A4A;
    height: 54px;
    font-weight: 600;
    font-size: 14px;
}

QPushButton#secondaryBtn:hover {
    background-color: rgba(100, 180, 220, 0.8);
}

/* Delete Button */
QPushButton#delete, QPushButton#danger {
    background-color: rgba(220, 100, 100, 0.85);
    color: white;
    border-radius: 8px;
    height: 48px;
}

QPushButton#delete:hover,
QPushButton#danger:hover {
    background-color: rgba(220, 100, 100, 1.0);
    border: 1px solid rgba(200, 80, 80, 0.6);
}

/* Logout Button */
QPushButton#logout {
    background-color: rgba(220, 100, 100, 0.9);
    color: white;
    border-radius: 8px;
    font-weight: 700;
    height: 48px;
}

QPushButton#logout:hover {
    background-color: rgba(220, 100, 100, 1.0);
}

QPushButton#logout:pressed {
    background-color: rgba(200, 80, 80, 1.0);
}


/* ===========================
         INPUT FIELDS
   =========================== */

QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    background-color: rgba(245, 252, 255, 0.95);
    border: 2px solid rgba(100, 180, 220, 0.3);
    padding: 10px;
    border-radius: 8px;
    color: #1A3A4A;
    height: 42px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
    border: 2px solid rgba(100, 180, 220, 0.6);
    background-color: rgba(240, 248, 252, 1.0);
}


/* ===========================
         TABLES
   =========================== */

QTableWidget {
    background-color: rgba(245, 252, 255, 0.95);
    alternate-background-color: rgba(100, 180, 220, 0.08);
    color: #1A3A4A;
    border: 1px solid rgba(100, 180, 220, 0.2);
    gridline-color: rgba(100, 180, 220, 0.2);
}

QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                                stop:0 rgba(100, 180, 220, 0.25), 
                                stop:1 rgba(100, 180, 220, 0.15));
    color: #0066B3;
    padding: 8px;
    border: 1px solid rgba(100, 180, 220, 0.3);
    font-size: 13px;
    font-weight: bold;
    border-radius: 10px;
}

QTableWidget::item {
    padding: 4px;
    border-radius: 8px;
}

QTableWidget::item:selected {
    background-color: rgba(100, 180, 220, 0.3);
    color: #1A3A4A;
}


/* ===========================
       CARDS & FRAMES
   =========================== */

QFrame#card {
    background-color: rgba(100, 180, 220, 0.12);
    border: 1px solid rgba(100, 180, 220, 0.3);
    border-radius: 12px;
    padding: 16px;
}

QFrame#contentFrame {
    background-color: #F0F8FC;
}


/* ===========================
       SCROLLBARS
   =========================== */

QScrollBar:vertical {
    background: transparent;
    width: 12px;
}

QScrollBar::handle:vertical {
    background: rgba(100, 180, 220, 0.5);
    border-radius: 6px;
}

QScrollBar::handle:vertical:hover {
    background: rgba(100, 180, 220, 0.7);
}

QScrollBar::add-line, QScrollBar::sub-line {
    height: 0px;
}


/* ===========================
        MESSAGE BOX
   =========================== */

QMessageBox {
    background-color: #F0F8FC;
    color: #1A3A4A;
}
"""
