# ui/user_profile_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QMessageBox, QComboBox, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
import re

from database.db_oracle import OracleDB

EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")


class UserProfilePage(QWidget):


    def __init__(self, volunteer_id):
        super().__init__()
        self.volunteer_id = volunteer_id
        self.db = OracleDB()

        self.setObjectName("contentFrame")
        self.setMinimumWidth(700)
        self.init_ui()
        self.load_data()

    def init_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(12, 12, 12, 12)
        self.layout.setSpacing(10)


        title = QLabel("Edit Profile")
        title.setObjectName("pageTitle")
        title.setProperty("class", "pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setAlignment(Qt.AlignLeft)
        # ensure title color visible
        title.setStyleSheet("color: #0066B3;")
        self.layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        card = QFrame()
        card.setObjectName("profileCard")
        card.setStyleSheet("""
            QFrame#profileCard {
                background-color: #ffffff;
                border-radius: 10px;
                border: 1px solid #e0e4ea;
            }
        """)
        card_layout = QVBoxLayout()
        card_layout.setSpacing(10)
        card_layout.setContentsMargins(18, 18, 18, 18)

        input_style = """
            QLineEdit, QComboBox {
                background-color: #ffffff;
                color: #1f2d3d;
                border: 1px solid #cfd6df;
                padding: 8px;
                border-radius: 8px;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #5a8dff;
            }
        """

        # Full name
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Full name")
        self.input_name.setFixedHeight(36)
        self.input_name.setObjectName("inputName")
        self.input_name.setStyleSheet(input_style)
        card_layout.addWidget(self.input_name)

        # Email
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("Email address")
        self.input_email.setFixedHeight(36)
        self.input_email.setObjectName("inputEmail")
        self.input_email.setStyleSheet(input_style)
        card_layout.addWidget(self.input_email)

        # Phone
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("Phone (e.g., 03xx-xxxxxxx)")
        self.input_phone.setFixedHeight(36)
        self.input_phone.setObjectName("inputPhone")
        self.input_phone.setStyleSheet(input_style)
        card_layout.addWidget(self.input_phone)

        # Password
        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("New password (leave blank to keep current)")
        self.input_password.setEchoMode(QLineEdit.Password)
        self.input_password.setFixedHeight(36)
        self.input_password.setObjectName("inputPassword")
        self.input_password.setStyleSheet(input_style)
        card_layout.addWidget(self.input_password)

        # Confirm Password
        self.input_password2 = QLineEdit()
        self.input_password2.setPlaceholderText("Confirm new password")
        self.input_password2.setEchoMode(QLineEdit.Password)
        self.input_password2.setFixedHeight(36)
        self.input_password2.setObjectName("inputPassword2")
        self.input_password2.setStyleSheet(input_style)
        card_layout.addWidget(self.input_password2)

        # Status (read-only display)
        status_row = QHBoxLayout()
        lbl_status = QLabel("Status:")
        lbl_status.setFixedWidth(80)
        lbl_status.setStyleSheet("color: #1f2d3d; font-weight: 500;")
        self.combo_status = QComboBox()
        self.combo_status.addItems(["ACTIVE", "INACTIVE"])
        # Users typically cannot change their own status; keep it but disabled by default
        self.combo_status.setEnabled(False)
        self.combo_status.setObjectName("inputStatus")
        self.combo_status.setStyleSheet(input_style)
        status_row.addWidget(lbl_status)
        status_row.addWidget(self.combo_status)
        card_layout.addLayout(status_row)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.btn_save = QPushButton("Save Changes")
        self.btn_save.setObjectName("primary")
        # explicit button color so it's visible and consistent
        self.btn_save.setStyleSheet("""
            QPushButton#primary {
                background-color: #3f75f7;
                color: white;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: 600;
            }
            QPushButton#primary:hover { background-color: #2f5fcf; }
        """)
        self.btn_save.clicked.connect(self.save_changes)
        self.btn_save.setFixedHeight(40)
        btn_row.addWidget(self.btn_save)

        self.btn_close = QPushButton("Close")
        self.btn_close.setObjectName("actionBtn")
        self.btn_close.setStyleSheet("""
            QPushButton#actionBtn {
                background-color: #f1f4f8;
                color: #1f2d3d;
                border: 1px solid #d6dbe3;
                padding: 8px 14px;
                border-radius: 8px;
            }
            QPushButton#actionBtn:hover { background-color: #e8edf6; }
        """)
        self.btn_close.clicked.connect(self.close)
        self.btn_close.setFixedHeight(40)
        btn_row.addWidget(self.btn_close)

        card_layout.addLayout(btn_row)
        card.setLayout(card_layout)
        self.layout.addWidget(card)
        self.setLayout(self.layout)

    def load_data(self):
        """Load volunteer details from the adapter and populate fields."""
        try:
            # ensure DB connection is present (Oracle adapter may connect lazily)
            if not getattr(self.db, "conn", None):
                self.db.connect()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not connect to database: {e}")
            return

        try:
            # db.get_volunteer should return a dict with keys:
            # { "_id", "full_name", "email", "phone", "password", "status" }
            v = self.db.get_volunteer(self.volunteer_id)
            if not v:
                QMessageBox.warning(self, "Not Found", f"Volunteer {self.volunteer_id} not found.")
                return

            # Populate fields (use safe defaults)
            self.input_name.setText(v.get("full_name") or "")
            self.input_email.setText(v.get("email") or "")
            self.input_phone.setText(v.get("phone") or "")
            # set status safely
            try:
                self.combo_status.setCurrentText(str(v.get("status") or "ACTIVE").upper())
            except Exception:
                # fallback if status value unexpected
                self.combo_status.setCurrentIndex(0)

            # Clear password fields (do not load current password)
            self.input_password.setText("")
            self.input_password2.setText("")
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Error loading profile: {e}")

    def validate(self):
        name = self.input_name.text().strip()
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip()
        pw = self.input_password.text()
        pw2 = self.input_password2.text()

        if not name:
            QMessageBox.warning(self, "Validation", "Full name is required.")
            return None

        if email and not EMAIL_REGEX.match(email):
            QMessageBox.warning(self, "Validation", "Please enter a valid email address.")
            return None

        if pw:
            if len(pw) < 6:
                QMessageBox.warning(self, "Validation", "Password must be at least 6 characters.")
                return None
            if pw != pw2:
                QMessageBox.warning(self, "Validation", "Passwords do not match.")
                return None

        fields = {"full_name": name, "email": email, "phone": phone}
        if pw:
            fields["password"] = pw

        # status editable only if enabled (by admin). We won't normally change status here.
        if self.combo_status.isEnabled():
            fields["status"] = self.combo_status.currentText()

        return fields

    def save_changes(self):
        """Validate and persist changed fields via the adapter."""
        vals = self.validate()
        if not vals:
            return

        # Build dict of fields that actually changed compared to DB (optional optimization)
        try:
            current = self.db.get_volunteer(self.volunteer_id) or {}
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not read current profile: {e}")
            return

        # find diffs
        to_update = {}
        for k, v in vals.items():
            cur_val = current.get(k) if current else None
            # normalize None/empty
            if (cur_val or "") != (v or ""):
                to_update[k] = v

        if not to_update:
            QMessageBox.information(self, "No Changes", "No changes detected.")
            return

        # Confirm update
        confirm = QMessageBox.question(self, "Confirm Update",
                                       "Save changes to your profile?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return

        try:
            # Use adapter update_volunteer(volunteer_id, **fields)
            updated = self.db.update_volunteer(self.volunteer_id, **to_update)
            if updated:
                QMessageBox.information(self, "Success", "Profile updated successfully.")
                # reload and clear password fields
                self.load_data()
            else:
                QMessageBox.warning(self, "No Update", "No fields were updated.")
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not update profile: {e}")
