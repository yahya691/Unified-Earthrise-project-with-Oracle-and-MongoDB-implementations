# ui/signup_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class SignupPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB()
        self.db.connect()

        # Use global stylesheet
        self.setObjectName("signupPage")
        self.setWindowTitle("🌍 EarthRise - Volunteer Sign Up")
        self.setFixedSize(500, 480)
        
        # Glassmorphism background
        self.setStyleSheet("""
            QWidget#signupPage {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 #F0F8FC,
                                           stop:1 #E0F0F8);
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(40, 30, 40, 30)

        # TITLE - BIGGER AND BOLDER
        title = QLabel("🌱 Volunteer Sign Up")
        title.setFont(QFont("Segoe UI", 26, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        subtitle = QLabel("Join our community of changemakers")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #0099CC; font-size: 12px;")
        layout.addWidget(subtitle)

        # Inputs - with better styling
        self.name = QLineEdit()
        self.name.setPlaceholderText("👤 Full Name")
        self.name.setMinimumHeight(46)
        self.name.setFont(QFont("Segoe UI", 12))
        self.name.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)
        
        self.email = QLineEdit()
        self.email.setPlaceholderText("📧 Email")
        self.email.setMinimumHeight(46)
        self.email.setFont(QFont("Segoe UI", 12))
        self.email.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)
        
        self.phone = QLineEdit()
        self.phone.setPlaceholderText("📱 Phone")
        self.phone.setMinimumHeight(46)
        self.phone.setFont(QFont("Segoe UI", 12))
        self.phone.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)
        
        self.password = QLineEdit()
        self.password.setPlaceholderText("🔒 Password")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setMinimumHeight(46)
        self.password.setFont(QFont("Segoe UI", 12))
        self.password.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)

        layout.addWidget(self.name)
        layout.addWidget(self.email)
        layout.addWidget(self.phone)
        layout.addWidget(self.password)

        # Button - BIGGER AND BOLDER
        self.btn_create = QPushButton("✨ Create Account")
        self.btn_create.setFixedHeight(54)
        self.btn_create.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.btn_create.setCursor(Qt.PointingHandCursor)
        self.btn_create.setObjectName("primary")
        self.btn_create.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 rgba(100, 180, 220, 0.25),
                                           stop:1 rgba(80, 160, 200, 0.2));
                color: #0066B3;
                border: 2px solid rgba(100, 180, 220, 0.5);
                border-radius: 12px;
                font-weight: 900;
                font-size: 13px;
                padding: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 rgba(100, 180, 220, 0.4),
                                           stop:1 rgba(80, 160, 200, 0.3));
                border: 2px solid rgba(100, 180, 220, 0.8);
            }
            QPushButton:pressed {
                background: rgba(100, 180, 220, 0.5);
                border: 2px solid rgba(100, 180, 220, 0.9);
            }
        """)
        self.btn_create.clicked.connect(self.create_account)
        layout.addWidget(self.btn_create)

        self.setLayout(layout)

    def create_account(self):
        name = self.name.text().strip()
        email = self.email.text().strip()
        phone = self.phone.text().strip()
        password = self.password.text().strip()

        if not (name and email and phone and password):
            QMessageBox.warning(self, "Input Error", "All fields are required.")
            return

        try:
            new_id = self.db.add_volunteer(name, email, phone, password)
            if new_id:
                QMessageBox.information(self, "Success",
                    f"Account created!\nYour Volunteer ID: {new_id}")
                self.close()
            else:
                QMessageBox.warning(self, "Error", "Failed to create account.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error creating account: {e}")
