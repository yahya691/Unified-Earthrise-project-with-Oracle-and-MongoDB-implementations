# ui/volunteers_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QComboBox, QTableWidget, QTableWidgetItem, QMessageBox
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt


class VolunteersPage(QWidget):
    """
    Used by:
        • Admin → full Volunteer Management
        • User Registration → restricted mode (no delete/update/status table)

    Styling is handled entirely by global style.py.
    """

    def __init__(self, db, volunteer_id=None, is_registration=False):
        super().__init__()
        self.db = db
        self.volunteer_id = volunteer_id
        self.is_registration = is_registration

        self.setObjectName("contentFrame")
        self._build_ui()

        # If loading a specific volunteer (profile edit)
        if volunteer_id:
            self.load_volunteer_profile()
        else:
            self.load_volunteers_table()

    # -----------------------------------------------------
    # UI LAYOUT
    # -----------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # ----- PAGE TITLE -----
        title = QLabel(
            "👥 Register As Volunteer" if self.is_registration else "👥 Volunteer Management"
        )
        title.setObjectName("pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        # ----- FORM -----
        form = QHBoxLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Full Name *")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email *")

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone")

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.Password)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["ACTIVE", "INACTIVE"])

        form.addWidget(self.name_input)
        form.addWidget(self.email_input)
        form.addWidget(self.phone_input)
        form.addWidget(self.pass_input)

        if not self.is_registration:
            form.addWidget(self.status_combo)

        layout.addLayout(form)

        # ----- BUTTON ROW -----
        btns = QHBoxLayout()

        # Add / Register
        self.btn_add = QPushButton(
            "Register" if self.is_registration else "Add Volunteer"
        )
        self.btn_add.setObjectName("primary")
        self.btn_add.clicked.connect(self.add_or_register)
        btns.addWidget(self.btn_add)

        if not self.is_registration:
            self.btn_update = QPushButton("Update")
            self.btn_update.setObjectName("actionBtn")
            self.btn_update.clicked.connect(self.update_volunteer)
            btns.addWidget(self.btn_update)

            self.btn_delete = QPushButton("Delete")
            self.btn_delete.setObjectName("delete")
            self.btn_delete.clicked.connect(self.delete_volunteer)
            btns.addWidget(self.btn_delete)

            self.btn_refresh = QPushButton("Refresh")
            self.btn_refresh.setObjectName("actionBtn")
            self.btn_refresh.clicked.connect(self.load_volunteers_table)
            btns.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton("Clear")
        self.btn_clear.setObjectName("actionBtn")
        self.btn_clear.clicked.connect(self.clear_form)
        btns.addWidget(self.btn_clear)

        btns.addStretch()
        layout.addLayout(btns)

        # ----- TABLE (Admin Only) -----
        if not self.is_registration:
            self.table = QTableWidget()
            self.table.setObjectName("dataTable")
            self.table.setColumnCount(6)
            self.table.setHorizontalHeaderLabels(
                ["Volunteer ID", "Full Name", "Email", "Phone", "Password", "Status"]
            )
            self.table.setSelectionBehavior(QTableWidget.SelectRows)
            self.table.setSelectionMode(QTableWidget.SingleSelection)
            self.table.itemSelectionChanged.connect(self.fill_form_from_table)
            layout.addWidget(self.table)

        self.setLayout(layout)

    # -----------------------------------------------------
    # HELPERS
    # -----------------------------------------------------
    def clear_form(self):
        self.name_input.clear()
        self.email_input.clear()
        self.phone_input.clear()
        self.pass_input.clear()

        if not self.is_registration:
            self.status_combo.setCurrentIndex(0)
            self.table.clearSelection()

    def fill_form_from_table(self):
        if self.is_registration:
            return

        selected = self.table.selectedItems()
        if not selected:
            return

        row = selected[0].row()

        self.name_input.setText(self.table.item(row, 1).text())
        self.email_input.setText(self.table.item(row, 2).text())
        self.phone_input.setText(self.table.item(row, 3).text())
        self.pass_input.setText(self.table.item(row, 4).text())
        status = self.table.item(row, 5).text()

        idx = self.status_combo.findText(status)
        if idx >= 0:
            self.status_combo.setCurrentIndex(idx)

    def get_selected_id(self):
        if self.is_registration:
            return None

        sel = self.table.selectedItems()
        if sel:
            return self.table.item(sel[0].row(), 0).text()
        return None

    # -----------------------------------------------------
    # ADD / REGISTER
    # -----------------------------------------------------
    def add_or_register(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        password = self.pass_input.text().strip()
        status = "ACTIVE" if self.is_registration else self.status_combo.currentText()

        if not name or not email or not password:
            QMessageBox.warning(self, "Error", "Name, Email, and Password are required.")
            return

        try:
            vid = self.db.add_volunteer(name, email, phone, password, status)

            QMessageBox.information(
                self,
                "Success",
                "Registered Successfully!" if self.is_registration else f"Volunteer {vid} added."
            )

            self.clear_form()
            if not self.is_registration:
                self.load_volunteers_table()

        except Exception as e:
            QMessageBox.critical(self, "Insert Error", str(e))

    # -----------------------------------------------------
    # LOAD TABLE
    # -----------------------------------------------------
    def load_volunteers_table(self):
        if self.is_registration:
            return

        try:
            cur = self.db.get_cursor()
            cur.execute(
                "SELECT volunteer_id, full_name, email, phone, password, status "
                "FROM volunteers ORDER BY volunteer_id"
            )
            rows = cur.fetchall()

            self.table.setRowCount(len(rows))
            for r, row in enumerate(rows):
                for c, val in enumerate(row):
                    self.table.setItem(
                        r, c,
                        QTableWidgetItem("••••••••" if c == 4 else str(val))
                    )

            self.table.resizeColumnsToContents()

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    # -----------------------------------------------------
    # LOAD INDIVIDUAL PROFILE
    # -----------------------------------------------------
    def load_volunteer_profile(self):
        try:
            cur = self.db.get_cursor()
            cur.execute(
                "SELECT full_name, email, phone, password, status "
                "FROM volunteers WHERE volunteer_id=:1",
                (self.volunteer_id,)
            )
            row = cur.fetchone()
            if not row:
                return

            self.name_input.setText(row[0])
            self.email_input.setText(row[1])
            self.phone_input.setText(row[2])
            self.pass_input.setText(row[3])

            idx = self.status_combo.findText(row[4])
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)

        except Exception as e:
            QMessageBox.critical(self, "Load Error", str(e))

    # -----------------------------------------------------
    # UPDATE
    # -----------------------------------------------------
    def update_volunteer(self):
        vid = self.get_selected_id()
        if not vid:
            QMessageBox.warning(self, "Error", "Select a volunteer first.")
            return

        name = self.name_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        password = self.pass_input.text().strip()
        status = self.status_combo.currentText()

        if not name or not email:
            QMessageBox.warning(self, "Error", "Name and Email are required.")
            return

        try:
            cur = self.db.get_cursor()
            cur.execute(
                "UPDATE volunteers SET full_name=:1, email=:2, phone=:3, "
                "password=:4, status=:5 WHERE volunteer_id=:6",
                (name, email, phone, password, status, vid)
            )
            self.db.commit()

            QMessageBox.information(self, "Updated", f"Volunteer {vid} updated.")
            self.clear_form()
            self.load_volunteers_table()

        except Exception as e:
            QMessageBox.critical(self, "Update Error", str(e))

    # -----------------------------------------------------
    # DELETE
    # -----------------------------------------------------
    def delete_volunteer(self):
        vid = self.get_selected_id()
        if not vid:
            QMessageBox.warning(self, "Error", "Select a volunteer to delete.")
            return

        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete volunteer {vid}? This cannot be undone.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if confirm != QMessageBox.Yes:
            return

        try:
            cur = self.db.get_cursor()
            cur.execute("DELETE FROM volunteers WHERE volunteer_id=:1", (vid,))
            self.db.commit()

            QMessageBox.information(self, "Deleted", f"Volunteer {vid} removed.")
            self.clear_form()
            self.load_volunteers_table()

        except Exception as e:
            QMessageBox.critical(self, "Delete Error", str(e))
