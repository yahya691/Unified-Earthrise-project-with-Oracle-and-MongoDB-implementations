# ui/projects_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout, QComboBox, QTableWidget, QTableWidgetItem, QMessageBox, QTextEdit, QDateEdit, QApplication
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QDate
from database.db_oracle import OracleDB

class ProjectsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB(); self.db.connect()

        self.setObjectName("projectsPage")
        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(16, 16, 16, 16)

        title = QLabel("📁 Projects Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        form = QHBoxLayout()
        form.setSpacing(10)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("📋 Project Name *")
        self.input_name.setMinimumHeight(42)
        self.input_name.setFont(QFont("Segoe UI", 11))

        self.cmb_org = QComboBox()
        self.cmb_org.addItem("Select Organization", "")
        self.cmb_org.setMinimumHeight(42)
        self.cmb_org.setFont(QFont("Segoe UI", 11))

        # 🔥 NEW — Calendar date pickers
        self.input_start = QDateEdit()
        self.input_start.setCalendarPopup(True)
        self.input_start.setDisplayFormat("yyyy-MM-dd")
        self.input_start.setDate(QDate.currentDate())
        self.input_start.setMinimumHeight(42)
        self.input_start.setFont(QFont("Segoe UI", 11))

        self.input_end = QDateEdit()
        self.input_end.setCalendarPopup(True)
        self.input_end.setDisplayFormat("yyyy-MM-dd")
        self.input_end.setDate(QDate.currentDate())
        self.input_end.setMinimumHeight(42)
        self.input_end.setFont(QFont("Segoe UI", 11))

        form.addWidget(self.input_name)
        form.addWidget(self.cmb_org)
        form.addWidget(self.input_start)
        form.addWidget(self.input_end)
        layout.addLayout(form)

        # 🔥 NEW — Description field
        self.input_desc = QTextEdit()
        self.input_desc.setPlaceholderText("📝 Description (optional)")
        self.input_desc.setFont(QFont("Segoe UI", 11))
        self.input_desc.setFixedHeight(80)
        layout.addWidget(self.input_desc)

        btns = QHBoxLayout()
        btns.setSpacing(12)

        self.btn_add = QPushButton("➕ Add Project")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.clicked.connect(self.add_project)

        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.clicked.connect(self.update_project)

        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_project)

        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setMinimumHeight(48)
        self.btn_load.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_load.clicked.connect(self.load_projects)

        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_load)
        layout.addLayout(btns)

        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Project ID", "Name", "Description", "Org ID", "Start Date", "End Date"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_organizations()
        self.load_projects()

    def load_organizations(self):
        try:
            rows = self.db.list_organizations()
            self.cmb_org.clear()
            self.cmb_org.addItem("Select Organization", "")
            for r in rows:
                self.cmb_org.addItem(f"{r[0]} - {r[1]}", r[0])
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading organizations: {e}")

    def add_project(self):
        name = self.input_name.text().strip()
        org_id = self.cmb_org.currentData()
        start = self.input_start.date().toString("yyyy-MM-dd")
        end = self.input_end.date().toString("yyyy-MM-dd")
        desc = self.input_desc.toPlainText().strip()

        if not name or not org_id:
            QMessageBox.warning(self, "Input Error", "Project name and organization required.")
            return

        pid = self.db.add_project(name, desc, org_id, start, end)

        if pid:
            QMessageBox.information(self, "Success", f"Project {pid} added.")
            self.load_projects()
            # notify events page so its project combo updates
            try:
                self._notify_events_page_to_refresh()
            except Exception:
                pass
        else:
            QMessageBox.warning(self, "Error", "Failed to add project.")

    def load_projects(self):
        try:
            rows = self.db.list_projects()
            self.table.setRowCount(len(rows))
            for i, r in enumerate(rows):
                for j, val in enumerate(r[:6]):
                    self.table.setItem(i, j, QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
            # notify events page after loading projects
            try:
                self._notify_events_page_to_refresh()
            except Exception:
                pass
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading projects: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items:
            return

        row = items[0].row()
        self.selected_project_id = self.table.item(row, 0).text()

        self.input_name.setText(self.table.item(row, 1).text())
        self.input_desc.setPlainText(self.table.item(row, 2).text())

        org = self.table.item(row, 3).text()
        idx = self.cmb_org.findData(org)
        if idx >= 0:
            self.cmb_org.setCurrentIndex(idx)

        start = self.table.item(row, 4).text()
        end = self.table.item(row, 5).text()

        if start:
            self.input_start.setDate(QDate.fromString(start, "yyyy-MM-dd"))
        if end:
            self.input_end.setDate(QDate.fromString(end, "yyyy-MM-dd"))

    def update_project(self):
        pid = getattr(self, "selected_project_id", None)
        if not pid:
            QMessageBox.warning(self, "Error", "Select a project.")
            return

        fields = {
            "project_name": self.input_name.text().strip(),
            "description": self.input_desc.toPlainText().strip(),
            "start_date": self.input_start.date().toString("yyyy-MM-dd"),
            "end_date": self.input_end.date().toString("yyyy-MM-dd"),
        }

        ok = self.db.update_project(pid, **fields)

        if ok:
            QMessageBox.information(self, "Updated", f"Project {pid} updated.")
            self.load_projects()
            # notify events page so its project combo updates
            try:
                self._notify_events_page_to_refresh()
            except Exception:
                pass
        else:
            QMessageBox.warning(self, "Not Updated", "No changes made or update failed.")

    def delete_project(self):
        pid = getattr(self, "selected_project_id", None)
        if not pid:
            QMessageBox.warning(self, "Error", "Select a project.")
            return

        reply = QMessageBox.question(self, "Confirm Delete", f"Delete project {pid}?", QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        self.db.delete_project(pid)
        QMessageBox.information(self, "Deleted", f"Project {pid} deleted.")
        self.load_projects()
        # notify events page so its project combo updates
        try:
            self._notify_events_page_to_refresh()
        except Exception:
            pass

    def _notify_events_page_to_refresh(self):

        try:
            app = QApplication.instance()
            if app is None:
                return
            main_win = None
            for w in app.topLevelWidgets():
                # Heuristic: main window class typically named MainWindow
                if w.__class__.__name__ == "MainWindow":
                    main_win = w
                    break
            if not main_win:
                # fallback: search for a widget named 'pages' (stacked widget) and look for EventsPage
                for w in app.topLevelWidgets():
                    for child in w.findChildren(QWidget):
                        if child.__class__.__name__ == "EventsPage":
                            main_win = w
                            break
                    if main_win:
                        break
            if not main_win:
                return

            # try admin_pages mapping first
            events_page = None
            try:
                events_page = getattr(main_win, "admin_pages", {}).get("events")
            except Exception:
                events_page = None

            # fallback: search children for EventsPage instance
            if not events_page:
                for child in main_win.findChildren(QWidget):
                    if child.__class__.__name__ == "EventsPage":
                        events_page = child
                        break

            if events_page and hasattr(events_page, "populate_projects"):
                try:
                    events_page.populate_projects()
                except Exception:
                    pass
        except Exception:
            # swallow errors to avoid affecting the project operations
            pass
