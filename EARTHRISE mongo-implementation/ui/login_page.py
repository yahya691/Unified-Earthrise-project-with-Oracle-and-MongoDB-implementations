# ui/login_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QSizePolicy, QSpacerItem
)
from PyQt5.QtGui import QFont, QPixmap
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB   # still imports OracleDB class name


class LoginPage(QWidget):
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.db = OracleDB()
        self.db.connect()

        # Window setup (kept small and centered)
        self.setWindowTitle("🌍 EarthRise - Login")
        self.setFixedSize(580, 480)
        self.setObjectName("loginPage")  # for stylesheet targeting
        
        # Glassmorphism background
        self.setStyleSheet("""
            QWidget#loginPage {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 #F0F8FC,
                                           stop:1 #E0F0F8);
            }
        """)

        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 30, 40, 30)
        main_layout.setSpacing(14)
        main_layout.setAlignment(Qt.AlignCenter)

        # Optional logo (use 'assets/logos/earthrise_logo.png' if present)
        logo_label = QLabel()
        logo_label.setFixedHeight(90)
        logo_label.setAlignment(Qt.AlignCenter)
        try:
            pix = QPixmap("assets/logos/earthrise_logo.png")
            if not pix.isNull():
                logo_label.setPixmap(pix.scaledToHeight(80, Qt.SmoothTransformation))
        except Exception:
            pass
        main_layout.addWidget(logo_label)

        # Title - BIGGER AND BOLDER
        title = QLabel("🌍 EarthRise")
        title.setProperty("class", "pageTitle")   # matches ui/style.py QLabel.pageTitle
        title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #0066B3; margin-bottom: 8px;")
        main_layout.addWidget(title)

        subtitle = QLabel("Volunteer Management Portal")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #0099CC; margin-bottom: 12px; font-size: 13px;")
        subtitle.setFont(QFont("Segoe UI", 11))
        main_layout.addWidget(subtitle)

        # Inputs
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("📧 Email Address")
        self.input_email.setFixedHeight(48)
        self.input_email.setClearButtonEnabled(True)
        self.input_email.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 500;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)
        main_layout.addWidget(self.input_email)

        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("🔒 Password")
        self.input_password.setEchoMode(QLineEdit.Password)
        self.input_password.setFixedHeight(48)
        self.input_password.setClearButtonEnabled(True)
        self.input_password.setStyleSheet("""
            QLineEdit {
                background: rgba(245, 252, 255, 0.95);
                color: #1A3A4A;
                border: 2px solid rgba(100, 180, 220, 0.3);
                border-radius: 12px;
                padding: 10px 14px;
                font-size: 13px;
                font-weight: 500;
            }
            QLineEdit:focus {
                border: 2px solid rgba(100, 180, 220, 0.7);
                background: rgba(245, 252, 255, 0.98);
            }
        """)
        main_layout.addWidget(self.input_password)

        # Buttons row (Login big, Admin small)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        # Primary login button - BIGGER AND BOLDER
        self.btn_login = QPushButton("🔓 Sign In")
        self.btn_login.setFixedHeight(54)
        self.btn_login.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.btn_login.setCursor(Qt.PointingHandCursor)
        self.btn_login.setObjectName("primary")
        self.btn_login.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                           stop:0 rgba(100, 180, 220, 0.25),
                                           stop:1 rgba(80, 160, 200, 0.2));
                color: #0066B3;
                border: 2px solid rgba(100, 180, 220, 0.5);
                border-radius: 12px;
                font-weight: 900;
                font-size: 14px;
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
        self.btn_login.clicked.connect(self.login)
        btn_row.addWidget(self.btn_login, 3)

        # Admin login button (secondary) - BIGGER
        self.btn_admin = QPushButton("👨‍💼 Admin")
        self.btn_admin.setFixedHeight(54)
        self.btn_admin.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_admin.setCursor(Qt.PointingHandCursor)
        self.btn_admin.setStyleSheet("""
            QPushButton {
                background: rgba(100, 180, 220, 0.15);
                color: #0066B3;
                border: 2px solid rgba(100, 180, 220, 0.4);
                border-radius: 12px;
                font-weight: 700;
                font-size: 12px;
                padding: 12px;
            }
            QPushButton:hover {
                background: rgba(100, 180, 220, 0.25);
                border: 2px solid rgba(100, 180, 220, 0.6);
            }
            QPushButton:pressed {
                background: rgba(100, 180, 220, 0.3);
            }
        """)
        self.btn_admin.clicked.connect(self.admin_login)
        btn_row.addWidget(self.btn_admin, 1)

        main_layout.addLayout(btn_row)

        # Small row: Sign up left, Forgot right
        bottom_row = QHBoxLayout()
        bottom_row.setContentsMargins(6, 12, 6, 0)

        self.btn_signup = QPushButton("📝 Create account")
        self.btn_signup.setFlat(True)
        self.btn_signup.setCursor(Qt.PointingHandCursor)
        self.btn_signup.setFont(QFont("Segoe UI", 11))
        self.btn_signup.clicked.connect(self.open_signup)
        # link-like look
        self.btn_signup.setStyleSheet("text-decoration: underline; color: #0066B3; background: transparent; border: none; font-weight: 600;")
        bottom_row.addWidget(self.btn_signup, alignment=Qt.AlignLeft)

        bottom_row.addStretch(1)

        self.btn_forgot = QPushButton("Forgot password?")
        self.btn_forgot.setFlat(True)
        self.btn_forgot.setCursor(Qt.PointingHandCursor)
        self.btn_forgot.setFont(QFont("Segoe UI", 11))
        self.btn_forgot.setStyleSheet("color: #0099CC; background: transparent; border: none; text-decoration: underline; font-weight: 500;")
        bottom_row.addWidget(self.btn_forgot, alignment=Qt.AlignRight)

        main_layout.addLayout(bottom_row)

        # Footer / version
        version = QLabel("🌱 EarthRise • Making a difference together")
        version.setAlignment(Qt.AlignCenter)
        version.setFont(QFont("Segoe UI", 11))
        version.setStyleSheet("color: #0099CC; font-style: italic;")
        main_layout.addWidget(version)

        # finalize
        main_layout.addSpacerItem(QSpacerItem(10, 8))
        self.setLayout(main_layout)

    def login(self):
        email = self.input_email.text().strip()
        password = self.input_password.text().strip()

        if not email or not password:
            QMessageBox.warning(self, "Input Error", "Please enter both email and password.")
            return

        try:
            user = self.db.authenticate_user(email, password)
            if not user:
                QMessageBox.warning(self, "Login Failed", "Invalid email or password.")
                return

            volunteer_id = user.get('volunteer_id')
            full_name = user.get('full_name')
            status = user.get('status')

            if str(status).upper() != "ACTIVE":
                QMessageBox.warning(self, "Access Denied", "Your account is inactive. Contact admin.")
                return

            # success: call main window callback
            self.on_login_success("user", full_name, volunteer_id)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Login error: {e}")

    def admin_login(self):
        # simple built-in admin path (replicate previous behavior if you had it)
        email = self.input_email.text().strip()
        password = self.input_password.text().strip()
        # example admin static credentials (if you used real admin table change this)
        if email == "admin@earthrise.org" and password == "admin123":
            self.on_login_success("admin", "Administrator", None)
        else:
            QMessageBox.warning(self, "Admin Login Failed", "Invalid admin credentials.")

    def open_signup(self):
        try:
            from ui.signup_page import SignupPage
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not open Sign Up form: {e}")
            return

        self.signup_window = SignupPage()
        self.signup_window.show()

    def reset_form(self):
        """
        Clear the login inputs and set focus on email.
        Called by MainWindow.logout() to ensure a clean login screen after logout.
        """
        try:
            self.input_email.clear()
        except Exception:
            pass
        try:
            self.input_password.clear()
        except Exception:
            pass
        try:
            self.input_email.setFocus()
        except Exception:
            pass
