# ui/user_profile_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class UserProfilePage(QWidget):
    def __init__(self, volunteer_id):
        super().__init__()
        self.db = OracleDB()
        self.db.connect()
        self.volunteer_id = volunteer_id

        # use global stylesheet
        self.setObjectName("userProfilePage")

        layout = QVBoxLayout()
        layout.setContentsMargins(20,20,20,20)
        layout.setSpacing(14)

        # TITLE - BIGGER AND BOLDER
        title = QLabel("👤 My Profile")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        self.name = QLineEdit()
        self.name.setPlaceholderText("👤 Full Name")
        self.name.setMinimumHeight(44)
        self.name.setFont(QFont("Segoe UI", 12))
        
        self.email = QLineEdit()
        self.email.setPlaceholderText("📧 Email")
        self.email.setMinimumHeight(44)
        self.email.setFont(QFont("Segoe UI", 12))
        
        self.phone = QLineEdit()
        self.phone.setPlaceholderText("📱 Phone")
        self.phone.setMinimumHeight(44)
        self.phone.setFont(QFont("Segoe UI", 12))
        
        self.password = QLineEdit()
        self.password.setPlaceholderText("🔒 Password (leave blank to keep)")
        self.password.setEchoMode(QLineEdit.Password)
        self.password.setMinimumHeight(44)
        self.password.setFont(QFont("Segoe UI", 12))

        layout.addWidget(self.name)
        layout.addWidget(self.email)
        layout.addWidget(self.phone)
        layout.addWidget(self.password)

        # Add spacing
        layout.addSpacing(10)

        self.btn_update = QPushButton("💾 Save Changes")
        self.btn_update.setFixedHeight(52)
        self.btn_update.setFont(QFont("Segoe UI", 13, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.setObjectName("primary")
        self.btn_update.clicked.connect(self.update_profile)
        layout.addWidget(self.btn_update)

        self.setLayout(layout)
        self.load_profile()

    def load_profile(self):
        try:
            data = self.db.get_volunteer(self.volunteer_id)
            if not data:
                QMessageBox.warning(self, "Not Found", "Volunteer record not found.")
                return
            self.name.setText(data.get("full_name",""))
            self.email.setText(data.get("email",""))
            self.phone.setText(data.get("phone",""))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error loading profile: {e}")

    def update_profile(self):
        fields = {}
        if self.name.text().strip():
            fields["full_name"] = self.name.text().strip()
        if self.email.text().strip():
            fields["email"] = self.email.text().strip()
        if self.phone.text().strip():
            fields["phone"] = self.phone.text().strip()
        if self.password.text().strip():
            fields["password"] = self.password.text().strip()

        if not fields:
            QMessageBox.information(self, "No changes", "No fields changed.")
            return

        ok = self.db.update_volunteer(self.volunteer_id, **fields)
        if ok:
            QMessageBox.information(self, "Updated", "Profile updated successfully.")
            self.password.clear()
        else:
            QMessageBox.warning(self, "Error", "Profile update failed.")
