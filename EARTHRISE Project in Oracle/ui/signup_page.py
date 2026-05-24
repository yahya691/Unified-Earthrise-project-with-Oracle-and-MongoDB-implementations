# ui/signup_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import re

from database.db_oracle import OracleDB


EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")


class SignupPage(QWidget):

    def __init__(self, on_success=None):
        super().__init__()
        self.on_success = on_success
        self.db = OracleDB()

        # Basic window setup
        self.setWindowTitle("EarthRise - Sign Up")
        self.setMinimumSize(520, 620)
        self.setObjectName("contentFrame")

        # Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(28, 20, 28, 20)
        layout.setSpacing(14)
        layout.setAlignment(Qt.AlignTop)

        title = QLabel("📝 Create an account")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setObjectName("pageTitle")
        title.setStyleSheet("color: #0066B3;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Join EarthRise as a volunteer — it takes only a minute.")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("color: #0099CC; margin-bottom: 6px;")
        layout.addWidget(subtitle)

        form_card = QFrame()
        form_card.setStyleSheet(
            "background-color: rgba(100, 180, 220, 0.12); "
            "border-radius: 10px; padding: 20px; "
            "border: 1px solid rgba(100, 180, 220, 0.3);"
        )
        form_layout = QVBoxLayout()
        form_layout.setSpacing(12)


        def make_input(placeholder, echo=QLineEdit.Normal, object_name=None):
            inp = QLineEdit()
            inp.setPlaceholderText(placeholder)
            inp.setMinimumHeight(48)
            inp.setObjectName(object_name if object_name else "")
            inp.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            inp.setFont(QFont("Segoe UI", 12))

            inp.setStyleSheet("""
                padding: 10px 14px;
                min-height: 48px;
                font-size: 13px;
            """)
            inp.setEchoMode(echo)
            return inp

        # Full name
        self.input_name = make_input("Full name", QLineEdit.Normal, "inputName")
        form_layout.addWidget(self.input_name)

        # Email
        self.input_email = make_input("Email address", QLineEdit.Normal, "inputEmail")
        form_layout.addWidget(self.input_email)

        # Phone
        self.input_phone = make_input("Phone (e.g., 03xx-xxxxxxx)", QLineEdit.Normal, "inputPhone")
        form_layout.addWidget(self.input_phone)

        # Password
        self.input_password = make_input("Password (min 6 chars)", QLineEdit.Password, "inputPassword")
        form_layout.addWidget(self.input_password)

        # Confirm password
        self.input_password2 = make_input("Confirm password", QLineEdit.Password, "inputPassword2")
        form_layout.addWidget(self.input_password2)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_create = QPushButton("Create account")
        self.btn_create.setObjectName("primary")
        self.btn_create.setFixedHeight(54)
        self.btn_create.clicked.connect(self.create_account)
        btn_row.addWidget(self.btn_create)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("actionBtn")
        self.btn_cancel.setFixedHeight(54)
        self.btn_cancel.clicked.connect(self.close)
        btn_row.addWidget(self.btn_cancel)

        form_layout.addLayout(btn_row)
        form_card.setLayout(form_layout)
        layout.addWidget(form_card)

        # Info / terms
        info = QLabel("By signing up you agree to the EarthRise volunteer terms.")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #666; font-size: 12px; margin-top: 8px;")
        layout.addWidget(info)

        self.setLayout(layout)

        # Enter key behavior
        self.input_password2.returnPressed.connect(self.create_account)

    def validate_inputs(self):
        name = self.input_name.text().strip()
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip()
        pw = self.input_password.text()
        pw2 = self.input_password2.text()

        if not name:
            QMessageBox.warning(self, "Validation", "Full name is required.")
            return None
        if not email or not EMAIL_REGEX.match(email):
            QMessageBox.warning(self, "Validation", "Please enter a valid email address.")
            return None
        if not pw or len(pw) < 6:
            QMessageBox.warning(self, "Validation", "Password must be at least 6 characters.")
            return None
        if pw != pw2:
            QMessageBox.warning(self, "Validation", "Passwords do not match.")
            return None

        return {"name": name, "email": email.lower(), "phone": phone, "password": pw}

    def email_exists(self, email):
        try:
            if not getattr(self.db, "conn", None):
                self.db.connect()
            vols = self.db.list_volunteers()
            for v in vols:
                existing_email = v[2] or ""
                if existing_email.lower() == email.lower():
                    return True
            return False
        except Exception:
            return False

    def create_account(self):
        vals = self.validate_inputs()
        if not vals:
            return

        if self.email_exists(vals["email"]):
            QMessageBox.warning(self, "Duplicate", "An account with this email already exists. Try logging in or use a different email.")
            return

        try:
            if not getattr(self.db, "conn", None):
                self.db.connect()

            new_id = self.db.add_volunteer(vals["name"], vals["email"], vals["phone"], vals["password"], status="ACTIVE")
            QMessageBox.information(self, "Success", f"Account created. Your Volunteer ID: {new_id}")

            if callable(self.on_success):
                try:
                    self.on_success("user", vals["name"], new_id)
                except Exception:
                    pass

            try:
                self.close()
            except Exception:
                pass

        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"Could not create account: {e}")
