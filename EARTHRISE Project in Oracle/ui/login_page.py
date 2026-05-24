# ui/login_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QHBoxLayout,
    QVBoxLayout, QFrame, QSpacerItem, QSizePolicy, QMessageBox
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB


class LoginPage(QWidget):
    """
    Modern login page that matches the Mongo look (primary sign-in button,
    admin button, sign up link). Uses objectName values so ui/style.py
    controls visuals.
    """
    def __init__(self, on_login_success):
        super().__init__()
        self.on_login_success = on_login_success
        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        # keep a reference to any child windows we open so they aren't GC'd
        self.signup_window = None

        self.setObjectName("contentFrame")
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout()
        root.setContentsMargins(28, 20, 28, 20)
        root.setSpacing(12)

        # Top logo/title card
        top_card = QFrame()
        top_card.setObjectName("card")
        tc_layout = QVBoxLayout()
        tc_layout.setContentsMargins(16, 12, 16, 12)
        tc_layout.setSpacing(4)

        logo = QLabel("🌍 EarthRise")
        logo.setObjectName("brandTitle")
        logo.setFont(QFont("Segoe UI", 28, QFont.Bold))
        logo.setStyleSheet("color: #0066B3;")
        logo.setAlignment(Qt.AlignCenter)
        desc = QLabel("Volunteer Management Portal")
        desc.setObjectName("brandSubtitle")
        desc.setFont(QFont("Segoe UI", 12))
        desc.setStyleSheet("color: #0099CC;")
        desc.setAlignment(Qt.AlignCenter)

        tc_layout.addWidget(logo)
        tc_layout.addWidget(desc)
        top_card.setLayout(tc_layout)
        root.addWidget(top_card)

        # Form card
        form_card = QFrame()
        form_card.setObjectName("card")
        f_layout = QVBoxLayout()
        f_layout.setContentsMargins(18, 16, 18, 16)
        f_layout.setSpacing(12)

        # Email input with clear icon
        self.input_email = QLineEdit()
        self.input_email.setObjectName("textInput")
        self.input_email.setPlaceholderText("Email")
        self.input_email.setFixedHeight(48)
        self.input_email.setClearButtonEnabled(True)
        f_layout.addWidget(self.input_email)

        # Password input
        self.input_password = QLineEdit()
        self.input_password.setObjectName("textInput")
        self.input_password.setPlaceholderText("Password")
        self.input_password.setEchoMode(QLineEdit.Password)
        self.input_password.setFixedHeight(48)
        self.input_password.setClearButtonEnabled(True)
        f_layout.addWidget(self.input_password)

        # Buttons row (Sign In + Admin)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_signin = QPushButton("🔐 Sign In")
        self.btn_signin.setObjectName("primaryBtn")
        self.btn_signin.setFixedHeight(54)
        self.btn_signin.clicked.connect(self._on_signin)
        btn_row.addWidget(self.btn_signin, 1)

        self.btn_admin = QPushButton("Admin")
        self.btn_admin.setObjectName("secondaryBtn")
        self.btn_admin.setFixedHeight(54)
        self.btn_admin.clicked.connect(self._on_admin_signin)
        btn_row.addWidget(self.btn_admin)

        f_layout.addLayout(btn_row)

        # Links row: Create account / Forgot password
        link_row = QHBoxLayout()
        link_row.setContentsMargins(0, 0, 0, 0)
        link_row.setSpacing(8)

        self.link_create = QPushButton("📝 Create account")
        self.link_create.setObjectName("linkBtn")
        self.link_create.setFlat(True)
        self.link_create.clicked.connect(self._open_signup)
        link_row.addWidget(self.link_create, 0, Qt.AlignLeft)

        spacer = QSpacerItem(40, 10, QSizePolicy.Expanding, QSizePolicy.Minimum)
        link_row.addItem(spacer)

        self.link_forgot = QPushButton("Forgot password?")
        self.link_forgot.setObjectName("linkBtn")
        self.link_forgot.setFlat(True)
        self.link_forgot.clicked.connect(self._forgot_password)
        link_row.addWidget(self.link_forgot, 0, Qt.AlignRight)

        f_layout.addLayout(link_row)

        # Small footer
        footer = QLabel("🌱 EarthRise · Making a difference together")
        footer.setObjectName("hintText")
        footer.setAlignment(Qt.AlignCenter)
        f_layout.addWidget(footer)

        form_card.setLayout(f_layout)
        root.addWidget(form_card)

        # Keyboard: Enter to login
        self.input_password.returnPressed.connect(self._on_signin)
        self.input_email.returnPressed.connect(self._on_signin)

        self.setLayout(root)

    # ---------- actions ----------
    def _on_signin(self):
        email = self.input_email.text().strip()
        pw = self.input_password.text().strip()

        if not email or not pw:
            QMessageBox.warning(self, "Missing info", "Please enter email and password.")
            return

        # Admin quick check
        if email.lower() == "admin@earthrise.org" and pw == "admin123":
            # successful admin login
            try:
                self.db.connect()
            except Exception:
                pass
            self.on_login_success("admin", "Administrator", None)
            return

        # Try adapter authenticate_user first
        try:
            self.db.connect()
        except Exception:
            pass

        auth_fn = getattr(self.db, "authenticate_user", None)
        if callable(auth_fn):
            try:
                user = auth_fn(email, pw)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Authentication error: {e}")
                return

            if not user:
                QMessageBox.warning(self, "Login failed", "Invalid email or password.")
                return

            status = user.get("status")
            if str(status).upper() != "ACTIVE":
                QMessageBox.warning(self, "Account disabled", "Your account is inactive. Contact admin.")
                return

            # callback
            self.on_login_success("user", user.get("full_name"), user.get("volunteer_id"))
            return

        # Fallback: raw SQL (Oracle)
        try:
            cur = self.db.conn.cursor()
            cur.execute("""
                SELECT volunteer_id, full_name, status
                FROM volunteers
                WHERE LOWER(email)=LOWER(:1) AND password=:2
            """, (email, pw))
            row = cur.fetchone()
            cur.close()
            if not row:
                QMessageBox.warning(self, "Login failed", "Invalid email or password.")
                return
            vid, full_name, status = row
            if str(status).upper() != "ACTIVE":
                QMessageBox.warning(self, "Account disabled", "Your account is inactive. Contact admin.")
                return
            self.on_login_success("user", full_name, vid)
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Login error: {e}")

    def _on_admin_signin(self):
        # convenience: pre-fill admin credentials (or can open admin panel)
        self.input_email.setText("admin@earthrise.org")
        self.input_password.setText("admin123")
        self._on_signin()

    def _open_signup(self):
        try:
            # NOTE: pass the callback using the correct keyword expected by SignupPage
            # and keep a reference to the created widget to prevent it being GC'd.
            from ui.signup_page import SignupPage
            self.signup_window = SignupPage(on_success=self.on_login_success)
            self.signup_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Cannot open Sign Up: {e}")

    def _forgot_password(self):
        QMessageBox.information(self, "Forgot password", "Password reset not implemented in this demo.")
