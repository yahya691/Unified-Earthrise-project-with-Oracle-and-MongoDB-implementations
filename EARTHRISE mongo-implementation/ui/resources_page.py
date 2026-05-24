# ui/resources_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QTableWidget, QTableWidgetItem, QMessageBox, QTextEdit
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class ResourcesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB(); self.db.connect()

        self.setObjectName("resourcesPage")
        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(16, 16, 16, 16)

        # TITLE
        title = QLabel("📦 Resources Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        # Form
        form = QHBoxLayout()
        form.setSpacing(10)
        
        self.cmb_project = QComboBox()
        self.cmb_project.addItem("Select Project","")
        self.cmb_project.setMinimumHeight(42)
        self.cmb_project.setFont(QFont("Segoe UI", 11))
        
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("📦 Resource Name *")
        self.input_name.setMinimumHeight(42)
        self.input_name.setFont(QFont("Segoe UI", 11))
        
        self.input_qty = QLineEdit()
        self.input_qty.setPlaceholderText("📊 Quantity")
        self.input_qty.setMinimumHeight(42)
        self.input_qty.setFont(QFont("Segoe UI", 11))
        
        form.addWidget(self.cmb_project)
        form.addWidget(self.input_name)
        form.addWidget(self.input_qty)
        layout.addLayout(form)

        # 🔥 NEW — DESCRIPTION FIELD
        self.input_desc = QTextEdit()
        self.input_desc.setPlaceholderText("📝 Description (optional)")
        self.input_desc.setFont(QFont("Segoe UI", 11))
        self.input_desc.setFixedHeight(70)
        layout.addWidget(self.input_desc)

        # Buttons
        btns = QHBoxLayout()
        btns.setSpacing(12)
        
        self.btn_add = QPushButton("➕ Add Resource")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.clicked.connect(self.add_resource)
        
        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.clicked.connect(self.update_resource)
        
        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_resource)
        
        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setMinimumHeight(48)
        self.btn_load.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_load.clicked.connect(self.load_resources)
        
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_load)
        layout.addLayout(btns)

        # TABLE
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Resource ID","Project ID","Name","Quantity","Description"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_projects()
        self.load_resources()

    def load_projects(self):
        try:
            rows = self.db.list_projects()
            self.cmb_project.clear()
            self.cmb_project.addItem("Select Project","")
            for r in rows:
                self.cmb_project.addItem(f"{r[0]} - {r[1]}", r[0])
        except Exception as e:
            QMessageBox.warning(self,"Error",f"Error loading projects: {e}")

    def add_resource(self):
        project_id = self.cmb_project.currentData()
        name = self.input_name.text().strip()
        desc = self.input_desc.toPlainText().strip()

        try:
            qty = int(self.input_qty.text().strip()) if self.input_qty.text().strip() else 1
        except:
            QMessageBox.warning(self,"Input Error","Quantity must be a number.")
            return

        if not project_id or not name:
            QMessageBox.warning(self,"Input Error","Project and resource name required.")
            return

        rid = self.db.add_resource(project_id, name, qty, desc)

        if rid:
            QMessageBox.information(self,"Success",f"Resource {rid} added.")
            self.load_resources()
        else:
            QMessageBox.warning(self,"Error","Failed to add resource.")

    def load_resources(self):
        try:
            rows = self.db.list_resources()
            self.table.setRowCount(len(rows))
            for i,r in enumerate(rows):
                for j,val in enumerate(r):
                    self.table.setItem(i,j,QTableWidgetItem(str(val) if val else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self,"Load Error",f"Error loading resources: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items: 
            return

        row = items[0].row()
        self.selected_resource_id = self.table.item(row,0).text()

        pid = self.table.item(row,1).text()
        idx = self.cmb_project.findData(pid)
        if idx >= 0:
            self.cmb_project.setCurrentIndex(idx)

        self.input_name.setText(self.table.item(row,2).text())
        self.input_qty.setText(self.table.item(row,3).text())

        # 🔥 Load description field
        self.input_desc.setPlainText(self.table.item(row,4).text())

    def update_resource(self):
        rid = getattr(self,"selected_resource_id",None)
        if not rid:
            QMessageBox.warning(self,"Error","Select a resource.")
            return

        desc = self.input_desc.toPlainText().strip()

        try:
            qty = int(self.input_qty.text().strip() or 1)
        except:
            QMessageBox.warning(self,"Input Error","Quantity must be a number.")
            return

        fields = {
            "resource_name": self.input_name.text().strip(),
            "quantity": qty,
            "description": desc
        }

        ok = self.db.update_resource(rid, **fields)

        if ok:
            QMessageBox.information(self,"Updated",f"Resource {rid} updated.")
            self.load_resources()
        else:
            QMessageBox.warning(self,"Not Updated","No changes made.")

    def delete_resource(self):
        rid = getattr(self,"selected_resource_id",None)
        if not rid:
            QMessageBox.warning(self,"Error","Select a resource.")
            return

        reply = QMessageBox.question(self,"Confirm Delete",
                                     f"Delete resource {rid}?",
                                     QMessageBox.Yes|QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        self.db.delete_resource(rid)
        QMessageBox.information(self,"Deleted",f"Resource {rid} deleted.")
        self.load_resources()
