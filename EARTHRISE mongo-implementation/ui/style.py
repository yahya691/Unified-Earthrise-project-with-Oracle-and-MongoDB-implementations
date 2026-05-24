# style.py
"""
EarthRise Application Stylesheet - GLASSMORPHISM OCEAN BLUE THEME
Colors unified with Oracle project's theme
"""

APP_STYLE = r"""
/* ============================================================
   GLASSMORPHISM - OCEAN BLUE (Unified with Oracle style)
   ============================================================ */

/* ---------- Base App Background ---------- */
QWidget {
    background-color: #F0F8FC;        /* Light cyan-white base */
    color: #1A3A4A;                   /* Dark blue-gray text */
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 12px;
}

/* ---------- Background behind TABLE (content area) ---------- */
QWidget#contentArea,
QFrame#contentArea {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(100, 180, 220, 0.08),
                                stop:1 rgba(80, 160, 200, 0.06));
    border: 1px solid rgba(100, 180, 220, 0.15);
    border-radius: 20px;
}

/* ---------- Left-panel boxes (Role box + lower box) ----------- */
QFrame.leftBox,
QWidget.leftBox,
#leftBox, .leftBox {
    background: rgba(100, 180, 220, 0.12);
    border: 1px solid rgba(100, 180, 220, 0.3);
    border-radius: 15px;
    color: #1A3A4A;
    padding: 12px;
    backdrop-filter: blur(10px);
}

/* ---------- Sidebar white separator FIX ---------- */
QFrame.sidebarSpacer,
QWidget.sidebarSpacer {
    background: rgba(100, 180, 220, 0.08);
    border: 1px solid rgba(100, 180, 220, 0.15);
    border-radius: 8px;
}

/* ---------- Sidebar ---------- */
QFrame#sidebar, QWidget#sidebar {
    background: rgba(224, 240, 248, 0.8); /* match Oracle sidebar base */
    border-radius: 20px;
    border: 1px solid rgba(100, 180, 220, 0.3);
    color: #1A3A4A;
}

QFrame#sidebar.dark,
QWidget#sidebar.dark {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                stop:0 rgba(100, 180, 220, 0.12),
                                stop:1 rgba(70, 140, 180, 0.1));
    border: 1px solid rgba(100, 180, 220, 0.18);
}

/* ---------- Cards (keep white) ---------- */
#contentFrame {
    background: rgba(245, 252, 255, 0.95);
    border-radius: 20px;
    border: 1px solid rgba(100, 180, 220, 0.2);
    color: #1A3A4A;
}

/* ---------- Global Panels ---------- */
QFrame.panel,
QWidget.panel,
QWidget#mainPanel,
QFrame#secondaryPanel,
QStackedWidget > QWidget {
    background: rgba(100, 180, 220, 0.12);
    color: #1A3A4A;
    border-radius: 15px;
    border: 1px solid rgba(100, 180, 220, 0.2);
}

/* ---------- Modal Panels ---------- */
QDialog,
QFrame.modalPanel,
QWidget.modalPanel,
QGroupBox.modal {
    background: rgba(100, 180, 220, 0.12);
    color: #1A3A4A;
    border-radius: 15px;
    border: 1px solid rgba(100, 180, 220, 0.25);
}

/* ---------- Accent Panels ---------- */
QFrame.accent,
QWidget.accent,
QLabel.accent {
    background: rgba(100, 180, 220, 0.15);
    color: #1A3A4A;
    border-radius: 12px;
    border: 1px solid rgba(100, 180, 220, 0.25);
}

/* ---------- Tabs ---------- */
QTabWidget::pane {
    background: rgba(100, 180, 220, 0.1);
    border-radius: 15px;
    border: 1px solid rgba(100, 180, 220, 0.2);
}
QTabWidget::pane QFrame {
    background-color: transparent;
}

/* ---------- GroupBoxes ---------- */
QGroupBox.panel,
QFrame.panelSection,
QWidget.panelSection {
    background: rgba(100, 180, 220, 0.08);
    border: 1px solid rgba(100, 180, 220, 0.18);
    padding: 10px;
    border-radius: 12px;
}

/* ---------- In-panel small cards ---------- */
QFrame.panel small,
QWidget.panel small {
    background: rgba(245, 252, 255, 0.95);
    color: #1A3A4A;
    border-radius: 10px;
    padding: 8px;
    border: 1px solid rgba(100, 180, 220, 0.2);
}

/* ---------- Message / Notification panels ---------- */
QMessageBox#notice,
QWidget#noticePanel {
    background: rgba(100, 180, 220, 0.15);
    color: #1A3A4A;
    border-radius: 12px;
    border: 1px solid rgba(100, 180, 220, 0.25);
}

/* ---------- Top Bars / Toolbars ---------- */
QToolBar,
QFrame.topBar,
QWidget.topBar {
    background: rgba(100, 180, 220, 0.1);
    color: #1A3A4A;
    border: 1px solid rgba(100, 180, 220, 0.15);
    border-radius: 10px;
}

/* ===========================
   BUTTONS — match Oracle theme
   Primary: ocean blue (0,102,179)
   Secondary / accents: rgba(100,180,220)
   Danger: rgba(220,100,100)
   =========================== */

/* Sidebar buttons */
QPushButton#sidebarBtn {
    background-color: rgba(0, 102, 179, 0.85); /* ocean blue */
    color: white;
    border-radius: 12px;
    padding: 14px 18px;
    font-weight: 700;
    font-size: 13px;
}
QPushButton#sidebarBtn:hover {
    background-color: rgba(0, 102, 179, 1.0);
    border: 1px solid rgba(100, 180, 220, 0.5);
}
QPushButton#sidebarBtn:pressed {
    background-color: rgba(0, 85, 153, 1.0);
}

/* Danger button */
QPushButton#danger,
QPushButton#delete {
    background-color: rgba(220, 100, 100, 0.85);
    color: white;
    border-radius: 12px;
    padding: 12px 16px;
    font-weight: 700;
    border: 1px solid rgba(200, 80, 80, 0.6);
}
QPushButton#danger:hover,
QPushButton#delete:hover {
    background-color: rgba(220, 100, 100, 1.0);
}
QPushButton#danger:pressed,
QPushButton#delete:pressed {
    background-color: rgba(200, 80, 80, 1.0);
}

/* Primary buttons (general) */
QPushButton#primary,
QPushButton {
    background-color: rgba(0, 102, 179, 0.9);
    color: white;
    border-radius: 12px;
    padding: 12px 16px;
    font-weight: 700;
    font-size: 13px;
    border: 1px solid rgba(100, 180, 220, 0.4);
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

/* Secondary Button (lighter ocean) */
QPushButton#secondaryBtn {
    background-color: rgba(100, 180, 220, 0.6);
    color: #1A3A4A;
    height: 54px;
    font-weight: 600;
    font-size: 14px;
    border-radius: 12px;
}
QPushButton#secondaryBtn:hover {
    background-color: rgba(100, 180, 220, 0.8);
}

/* Logout */
QPushButton#logout {
    background-color: rgba(220, 100, 100, 0.9);
    color: white;
    border-radius: 12px;
    font-weight: 700;
    height: 48px;
}
QPushButton#logout:hover {
    background-color: rgba(220, 100, 100, 1.0);
}

/* ---------- Inputs ---------- */
QLineEdit, QTextEdit, QPlainTextEdit, QComboBox {
    background: rgba(245, 252, 255, 0.95);
    color: #1A3A4A;
    border: 2px solid rgba(100, 180, 220, 0.3);
    padding: 10px;
    border-radius: 10px;
    font-size: 12px;
    height: 42px;
}
QLineEdit:focus,
QComboBox:focus,
QTextEdit:focus {
    border: 2px solid rgba(100, 180, 220, 0.6);
    background-color: rgba(240, 248, 252, 1.0);
}

/* ---------- Table ---------- */
QTableWidget {
    background: rgba(245, 252, 255, 0.95);
    color: #1A3A4A;
    gridline-color: rgba(100, 180, 220, 0.2);
    border: 1px solid rgba(100, 180, 220, 0.25);
    alternate-background-color: rgba(100, 180, 220, 0.08);
    border-radius: 10px;
}

/* Table header */
QHeaderView::section {
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                stop:0 rgba(100, 180, 220, 0.25),
                                stop:1 rgba(100, 180, 220, 0.15));
    color: #0066B3;
    padding: 10px;
    border: 1px solid rgba(100, 180, 220, 0.3);
    font-weight: bold;
    font-size: 13px;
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

/* ---------- Scrollbars ---------- */
QScrollBar:vertical {
    background: transparent;
    width: 12px;
    margin: 8px 0;
}
QScrollBar::handle:vertical {
    background: rgba(100, 180, 220, 0.5);
    border-radius: 6px;
}
QScrollBar::handle:vertical:hover {
    background: rgba(100, 180, 220, 0.7);
}
QScrollBar::add-line,
QScrollBar::sub-line {
    height: 0px;
}

/* ---------- Message Boxes ---------- */
QMessageBox {
    background-color: #F0F8FC;
    color: #1A3A4A;
}

/* Label styling for headings */
QLabel.pageTitle,
QLabel#appTitle {
    color: #0066B3;
    font-size: 24px;
    font-weight: 900;
    margin-bottom: 12px;
}

/* Utility Classes (kept for convenience) */
.panel--teal { background: rgba(100, 180, 220, 0.1); }
.panel--deep { background: rgba(100, 180, 220, 0.12); }
.panel--accent { background: rgba(100, 180, 220, 0.15); }

"""
# END OF STYLESHEET
