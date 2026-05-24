# ui/volunteers_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QMessageBox, QComboBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class VolunteersPage(QWidget):
    def __init__(self, db=None, volunteer_id=None, is_registration=False):
        super().__init__()

        # If a db instance is passed (from MainWindow) use it; otherwise create one.
        if db:
            self.db = db
        else:
            self.db = OracleDB()
            self.db.connect()

        self.volunteer_id = volunteer_id
        self.is_registration = is_registration

        # rely on global stylesheet
        self.setObjectName("volunteersPage")

        # Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(16,16,16,16)
        layout.setSpacing(14)

        # TITLE - BIGGER AND BOLDER
        title = QLabel("👥 Volunteers Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        # Form - with better spacing
        form_layout = QHBoxLayout()
        form_layout.setSpacing(10)
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("👤 Full Name *")
        self.input_name.setMinimumHeight(42)
        self.input_name.setFont(QFont("Segoe UI", 11))

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("📧 Email *")
        self.input_email.setMinimumHeight(42)
        self.input_email.setFont(QFont("Segoe UI", 11))

        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("📱 Phone")
        self.input_phone.setMinimumHeight(42)
        self.input_phone.setFont(QFont("Segoe UI", 11))

        self.input_password = QLineEdit()
        self.input_password.setPlaceholderText("🔒 Password *")
        self.input_password.setEchoMode(QLineEdit.Password)
        self.input_password.setMinimumHeight(42)
        self.input_password.setFont(QFont("Segoe UI", 11))

        # NEW: status combobox for admin to set volunteer status
        self.cmb_status = QComboBox()
        self.cmb_status.setMinimumHeight(42)
        self.cmb_status.setFont(QFont("Segoe UI", 11))
        self.cmb_status.addItems(["ACTIVE", "INACTIVE", "SUSPENDED", "PENDING"])
        # default to ACTIVE
        idx = self.cmb_status.findText("ACTIVE")
        if idx >= 0:
            self.cmb_status.setCurrentIndex(idx)

        form_layout.addWidget(self.input_name)
        form_layout.addWidget(self.input_email)
        form_layout.addWidget(self.input_phone)
        form_layout.addWidget(self.input_password)
        form_layout.addWidget(self.cmb_status)   # added status here
        layout.addLayout(form_layout)

        # Buttons - BIGGER AND BETTER ALIGNED
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        self.btn_add = QPushButton("➕ Add Volunteer")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_volunteer)

        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self.update_volunteer)

        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_volunteer)

        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setMinimumHeight(48)
        self.btn_refresh.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_volunteers)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_update)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Volunteer ID", "Full Name", "Email", "Phone", "Status"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_volunteers()

    def load_volunteers(self):
        try:
            rows = self.db.list_volunteers()
            self.table.setRowCount(len(rows))
            for i, r in enumerate(rows):
                vol_id = r[0] or ""
                full_name = r[1] or ""
                email = r[2] or ""
                phone = r[3] or ""
                # original adapter returned password in index 4 and status in index 5
                status = r[5] if len(r) > 5 else (r[4] if len(r) > 4 else "")
                self.table.setItem(i, 0, QTableWidgetItem(str(vol_id)))
                self.table.setItem(i, 1, QTableWidgetItem(str(full_name)))
                self.table.setItem(i, 2, QTableWidgetItem(str(email)))
                self.table.setItem(i, 3, QTableWidgetItem(str(phone)))
                self.table.setItem(i, 4, QTableWidgetItem(str(status)))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading volunteers: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items:
            return
        row = items[0].row()
        vol_id = self.table.item(row, 0).text() if self.table.item(row, 0) else ""
        full_name = self.table.item(row, 1).text() if self.table.item(row, 1) else ""
        email = self.table.item(row, 2).text() if self.table.item(row, 2) else ""
        phone = self.table.item(row, 3).text() if self.table.item(row, 3) else ""
        status = self.table.item(row, 4).text() if self.table.item(row, 4) else ""

        # populate form for editing
        self.input_name.setText(full_name)
        self.input_email.setText(email)
        self.input_phone.setText(phone)

        # set status combobox value
        idx = self.cmb_status.findText(status)
        if idx >= 0:
            self.cmb_status.setCurrentIndex(idx)
        else:
            # if unknown status, add it then select
            if status:
                self.cmb_status.addItem(status)
                self.cmb_status.setCurrentIndex(self.cmb_status.count() - 1)

        # store selected volunteer id for updates/deletes
        self.selected_volunteer_id = vol_id

    def add_volunteer(self):
        name = self.input_name.text().strip()
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip()
        password = self.input_password.text().strip()
        status = self.cmb_status.currentText().strip()

        if not name or not email or not password:
            QMessageBox.warning(self, "Input Error", "Full name, email and password are required.")
            return

        try:
            # pass status to db adapter (adapter may accept it)
            if hasattr(self.db, "add_volunteer"):
                # most adapters expect (full_name, email, phone, password, status)
                try:
                    new_id = self.db.add_volunteer(name, email, phone, password, status)
                except TypeError:
                    # fallback if adapter signature doesn't include status
                    new_id = self.db.add_volunteer(name, email, phone, password)
            else:
                QMessageBox.warning(self, "DB Error", "Database adapter missing add_volunteer method.")
                return

            if new_id:
                QMessageBox.information(self, "Success", f"Volunteer '{new_id}' added.")
                self.input_name.clear()
                self.input_email.clear()
                self.input_phone.clear()
                self.input_password.clear()
                # reset status to default ACTIVE
                idx = self.cmb_status.findText("ACTIVE")
                if idx >= 0:
                    self.cmb_status.setCurrentIndex(idx)
                self.load_volunteers()
            else:
                QMessageBox.warning(self, "Error", "Volunteer not added (duplicate email or error).")
        except Exception as e:
            QMessageBox.critical(self, "Insert Error", f"Error adding volunteer: {e}")

    def update_volunteer(self):
        vid = getattr(self, "selected_volunteer_id", None)
        if not vid:
            QMessageBox.warning(self, "Selection Error", "Select a volunteer to update from the table.")
            return

        fields = {}
        if self.input_name.text().strip():
            fields["full_name"] = self.input_name.text().strip()
        if self.input_email.text().strip():
            fields["email"] = self.input_email.text().strip()
        if self.input_phone.text().strip():
            fields["phone"] = self.input_phone.text().strip()
        if self.input_password.text().strip():
            fields["password"] = self.input_password.text().strip()

        # always include status selection in update payload
        fields["status"] = self.cmb_status.currentText().strip()

        if not fields:
            QMessageBox.warning(self, "Input Error", "Provide at least one field to update.")
            return

        try:
            updated = self.db.update_volunteer(vid, **fields)
            if updated:
                QMessageBox.information(self, "Updated", f"Volunteer '{vid}' updated.")
                self.input_password.clear()
                # reset status selection to current (keeps chosen status)
                self.load_volunteers()
            else:
                QMessageBox.warning(self, "Not Updated", "No changes made or update failed.")
        except Exception as e:
            QMessageBox.critical(self, "Update Error", f"Error updating volunteer: {e}")

    def delete_volunteer(self):
        vid = getattr(self, "selected_volunteer_id", None)
        if not vid:
            QMessageBox.warning(self, "Selection Error", "Select a volunteer to delete from the table.")
            return

        reply = QMessageBox.question(self, "Confirm Delete",
                                     f"Are you sure you want to delete volunteer '{vid}'?\nThis action cannot be undone.",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        try:
            self.db.delete_volunteer(vid)
            QMessageBox.information(self, "Deleted", f"Volunteer '{vid}' deleted.")
            self.load_volunteers()
            self.input_name.clear()
            self.input_email.clear()
            self.input_phone.clear()
            self.input_password.clear()
            # reset status to ACTIVE
            idx = self.cmb_status.findText("ACTIVE")
            if idx >= 0:
                self.cmb_status.setCurrentIndex(idx)
            self.selected_volunteer_id = None
        except Exception as e:
            QMessageBox.critical(self, "Delete Error", f"Error deleting volunteer: {e}")
