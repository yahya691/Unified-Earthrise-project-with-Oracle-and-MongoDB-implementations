# ui/events_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QDateEdit, QTableWidget, QTableWidgetItem, QMessageBox
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QDate, Qt
from database.db_oracle import OracleDB

class EventsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB()
        self.db.connect()

        self.setObjectName("eventsPage")

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(16, 16, 16, 16)

        title = QLabel("📅 Events Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        form_layout = QHBoxLayout()
        form_layout.setSpacing(10)
        
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("📝 Event Name *")
        self.input_name.setMinimumHeight(42)
        self.input_name.setFont(QFont("Segoe UI", 11))
        
        self.cmb_project = QComboBox()
        self.cmb_project.addItem("Select Project","")
        self.cmb_project.setMinimumHeight(42)
        self.cmb_project.setFont(QFont("Segoe UI", 11))
        
        self.input_location = QLineEdit()
        self.input_location.setPlaceholderText("📍 Location *")
        self.input_location.setMinimumHeight(42)
        self.input_location.setFont(QFont("Segoe UI", 11))
        
        self.input_date = QDateEdit()
        self.input_date.setCalendarPopup(True)
        self.input_date.setDisplayFormat("yyyy-MM-dd")
        self.input_date.setDate(QDate.currentDate())
        self.input_date.setMinimumHeight(42)
        self.input_date.setFont(QFont("Segoe UI", 11))

        # 🔥 NEW — STATUS ComboBox (minimal change)
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["PLANNED", "ONGOING", "COMPLETED", "CANCELLED"])
        self.cmb_status.setMinimumHeight(42)
        self.cmb_status.setFont(QFont("Segoe UI", 11))

        form_layout.addWidget(self.input_name)
        form_layout.addWidget(self.cmb_project)
        form_layout.addWidget(self.input_location)
        form_layout.addWidget(self.input_date)
        form_layout.addWidget(self.cmb_status)  # NEW
        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        self.btn_add = QPushButton("➕ Add Event")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.add_event)
        
        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self.update_event)
        
        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_event)
        
        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setMinimumHeight(48)
        self.btn_load.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_load.setCursor(Qt.PointingHandCursor)
        self.btn_load.clicked.connect(self.load_events_table)
        
        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_update)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_load)
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Event ID","Name","Project ID","Location","Date","Status"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        # initial population of the project combobox and events
        self.load_projects()
        self.load_events_table()

    def load_projects(self):
        """Populate the project combo with the latest projects from DB."""
        try:
            rows = self.db.list_projects()
            self.cmb_project.clear()
            self.cmb_project.addItem("Select Project", "")
            for r in rows:
                # adapter returns rows like (project_id, project_name, ...)
                pid = r[0]
                pname = r[1] if len(r) > 1 else str(r[0])
                self.cmb_project.addItem(f"{pid} - {pname}", pid)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading projects: {e}")

    def populate_projects(self):
        """
        Public method other pages can call to refresh the project dropdown.
        Kept as a small wrapper so external callers don't need to call private methods.
        """
        try:
            self.load_projects()
        except Exception:
            # swallow exceptions to keep calling code simple
            pass

    def add_event(self):
        name = self.input_name.text().strip()
        project_id = self.cmb_project.currentData()
        location = self.input_location.text().strip()
        date = self.input_date.date().toString("yyyy-MM-dd")
        status = self.cmb_status.currentText()

        if not name or not project_id or not location:
            QMessageBox.warning(self, "Input Error", "Name, project and location are required.")
            return

        eid = self.db.add_event(project_id, name, location, date)
        if eid:
            # Update status immediately after adding
            self.db.update_event(eid, status=status)
            QMessageBox.information(self, "Success", f"Event {eid} added.")
            self.load_events_table()
        else:
            QMessageBox.warning(self, "Error", "Failed to add event.")

    def load_events_table(self):
        try:
            rows = self.db.list_events()
            self.table.setRowCount(len(rows))
            for i,r in enumerate(rows):
                for j,val in enumerate(r):
                    self.table.setItem(i,j,QTableWidgetItem(str(val) if val else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading events: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items: 
            return
        row = items[0].row()

        self.input_name.setText(self.table.item(row,1).text())

        proj = self.table.item(row,2).text()
        # findData expects the stored project_id as data
        idx = self.cmb_project.findData(proj)
        if idx >= 0:
            self.cmb_project.setCurrentIndex(idx)
        else:
            # fallback: try matching based on display text
            idx2 = self.cmb_project.findText(proj)
            if idx2 >= 0:
                self.cmb_project.setCurrentIndex(idx2)

        self.input_location.setText(self.table.item(row,3).text())

        date_str = self.table.item(row,4).text()
        if date_str:
            self.input_date.setDate(QDate.fromString(date_str.split()[0],"yyyy-MM-dd"))

        # NEW → set STATUS
        status = self.table.item(row,5).text()
        idx_s = self.cmb_status.findText(status)
        if idx_s >= 0:
            self.cmb_status.setCurrentIndex(idx_s)

        self.selected_event_id = self.table.item(row,0).text()

    def update_event(self):
        eid = getattr(self,"selected_event_id",None)
        if not eid:
            QMessageBox.warning(self,"Error","Select an event to update.")
            return

        name = self.input_name.text().strip()
        project_id = self.cmb_project.currentData()
        location = self.input_location.text().strip()
        date = self.input_date.date().toString("yyyy-MM-dd")
        status = self.cmb_status.currentText()

        if not name or not project_id or not location:
            QMessageBox.warning(self,"Input Error","Name, project and location required.")
            return

        # 🔥 FIXED — correct DB call format
        ok = self.db.update_event(
            eid,
            event_name=name,
            project_id=project_id,
            location=location,
            event_date=date,
            status=status
        )

        if ok:
            QMessageBox.information(self,"Updated",f"Event {eid} updated.")
            self.load_events_table()
        else:
            QMessageBox.warning(self,"Not Updated","No changes saved.")

    def delete_event(self):
        eid = getattr(self,"selected_event_id",None)
        if not eid:
            QMessageBox.warning(self,"Error","Select an event to delete.")
            return
        reply = QMessageBox.question(self,"Confirm Delete",f"Delete event {eid}?",QMessageBox.Yes|QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        self.db.delete_event(eid)
        QMessageBox.information(self,"Deleted",f"Event {eid} deleted.")
        self.load_events_table()
