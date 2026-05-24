# ui/organizations_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class OrganizationsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB(); self.db.connect()

        self.setObjectName("organizationsPage")

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(16, 16, 16, 16)

        # TITLE - BIGGER AND BOLDER
        title = QLabel("🏢 Organizations Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        # Form - better spacing
        form = QHBoxLayout()
        form.setSpacing(10)
        
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("🏢 Organization Name *")
        self.input_name.setMinimumHeight(42)
        self.input_name.setFont(QFont("Segoe UI", 11))
        
        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("📧 Email")
        self.input_email.setMinimumHeight(42)
        self.input_email.setFont(QFont("Segoe UI", 11))
        
        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("📱 Phone")
        self.input_phone.setMinimumHeight(42)
        self.input_phone.setFont(QFont("Segoe UI", 11))
        
        form.addWidget(self.input_name)
        form.addWidget(self.input_email)
        form.addWidget(self.input_phone)
        layout.addLayout(form)

        # Buttons - BIGGER AND BETTER ALIGNED
        btns = QHBoxLayout()
        btns.setSpacing(12)
        
        self.btn_add = QPushButton("➕ Add Organization")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_org)
        
        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self.update_org)
        
        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_org)
        
        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setMinimumHeight(48)
        self.btn_load.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_load.setCursor(Qt.PointingHandCursor)
        self.btn_load.clicked.connect(self.load_orgs)
        
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_load)
        layout.addLayout(btns)

        self.table = QTableWidget(); self.table.setObjectName("dataTable")
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Org ID","Name","Email","Phone"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_orgs()

    def load_orgs(self):
        try:
            rows = self.db.list_organizations()
            self.table.setRowCount(len(rows))
            for i,r in enumerate(rows):
                for j,val in enumerate(r):
                    self.table.setItem(i,j,QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self,"Load Error",f"Error loading organizations: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items: return
        row = items[0].row()
        self.selected_org_id = self.table.item(row,0).text()
        self.input_name.setText(self.table.item(row,1).text())
        self.input_email.setText(self.table.item(row,2).text())
        self.input_phone.setText(self.table.item(row,3).text())

    def add_org(self):
        name = self.input_name.text().strip()
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip()
        if not name:
            QMessageBox.warning(self,"Input Error","Organization name required.")
            return
        oid = self.db.add_organization(name, email, phone)
        if oid:
            QMessageBox.information(self,"Success",f"Organization {oid} added.")
            self.load_orgs()
        else:
            QMessageBox.warning(self,"Error","Failed to add organization.")

    def update_org(self):
        oid = getattr(self,"selected_org_id",None)
        if not oid: QMessageBox.warning(self,"Error","Select an organization."); return
        ok = self.db.update_organization(oid, self.input_name.text().strip(), self.input_email.text().strip(), self.input_phone.text().strip())
        if ok:
            QMessageBox.information(self,"Updated",f"Organization {oid} updated.")
            self.load_orgs()
        else:
            QMessageBox.warning(self,"Not Updated","No changes made.")

    def delete_org(self):
        oid = getattr(self,"selected_org_id",None)
        if not oid: QMessageBox.warning(self,"Error","Select an organization."); return
        reply = QMessageBox.question(self,"Confirm Delete",f"Delete organization {oid}?",QMessageBox.Yes|QMessageBox.No)
        if reply!=QMessageBox.Yes: return
        self.db.delete_organization(oid)
        QMessageBox.information(self,"Deleted",f"Organization {oid} deleted.")
        self.load_orgs()
