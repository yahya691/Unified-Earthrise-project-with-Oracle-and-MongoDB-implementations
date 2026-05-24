# ui/user_projects_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox, QHBoxLayout
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class UserProjectsPage(QWidget):
    def __init__(self, volunteer_id):
        super().__init__()
        self.db = OracleDB(); self.db.connect()
        self.volunteer_id = volunteer_id

        self.show_my = False

        self.setObjectName("userProjectsPage")
        layout = QVBoxLayout()
        layout.setContentsMargins(16,16,16,16)
        layout.setSpacing(14)

        # TITLE
        self.title = QLabel("📊 Available Projects")
        self.title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setProperty("class", "pageTitle")
        self.title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(self.title)

        # Buttons row
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setMinimumHeight(46)
        self.btn_refresh.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_projects)
        
        self.btn_toggle = QPushButton("👁️ Show My Projects")
        self.btn_toggle.setMinimumHeight(46)
        self.btn_toggle.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_view)

        # 🔥 NEW — Leave Project button
        self.btn_leave = QPushButton("🚪 Leave Selected Project")
        self.btn_leave.setMinimumHeight(46)
        self.btn_leave.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_leave.setCursor(Qt.PointingHandCursor)
        self.btn_leave.clicked.connect(self.leave_selected_project)
        self.btn_leave.setEnabled(False)   # enabled only when viewing My Projects
        
        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_toggle)
        btn_layout.addWidget(self.btn_leave)   # NEW
        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Project ID", "Name", "Description", "Org ID", "Start Date", "End Date"])
        layout.addWidget(self.table)

        # Join button
        self.btn_join = QPushButton("🤝 Join Selected Project")
        self.btn_join.setFixedHeight(50)
        self.btn_join.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_join.setCursor(Qt.PointingHandCursor)
        self.btn_join.clicked.connect(self.join_selected)
        layout.addWidget(self.btn_join)

        self.setLayout(layout)
        self.load_projects()

    def toggle_view(self):
        self.show_my = not self.show_my
        if self.show_my:
            self.btn_toggle.setText("Show Available Projects")
            self.title.setText("My Projects")
            self.btn_join.setEnabled(False)
            self.btn_leave.setEnabled(True)   # enable Leave in My Projects
        else:
            self.btn_toggle.setText("Show My Projects")
            self.title.setText("Available Projects")
            self.btn_join.setEnabled(True)
            self.btn_leave.setEnabled(False)  # disable Leave in available view
        self.load_projects()

    def load_projects(self):
        try:
            all_projects = self.db.list_projects()
            my_proj_rows = self.db.get_user_projects(self.volunteer_id)
            my_proj_ids = set([r[0] for r in my_proj_rows])

            if self.show_my:
                rows = [p for p in all_projects if p[0] in my_proj_ids]
            else:
                rows = [p for p in all_projects if p[0] not in my_proj_ids]

            self.table.setRowCount(len(rows))
            for i, p in enumerate(rows):
                for j, val in enumerate(p[:6]):
                    self.table.setItem(i, j, QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading projects: {e}")

    def join_selected(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.warning(self, "Selection Error", "Select a project to join.")
            return

        row = items[0].row()
        project_item = self.table.item(row, 0)
        project_name_item = self.table.item(row, 1)
        project_id = project_item.text().strip() if project_item else ""
        project_name = project_name_item.text().strip() if project_name_item else ""

        if not project_id:
            QMessageBox.warning(self, "Selection Error", "Selected project has no ID.")
            return

        msg = (f"Do you want to join this project?\n\nProject ID: {project_id}\nName: {project_name}")
        reply = QMessageBox.question(self, "Confirm Join Project", msg, QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        try:
            my_proj_rows = self.db.get_user_projects(self.volunteer_id) or []
            my_proj_ids = set([r[0] for r in my_proj_rows if r])

            if project_id in my_proj_ids:
                QMessageBox.warning(self, "Error", "You have already joined this project.")
                self.show_my = True
                self.title.setText("My Projects")
                self.btn_toggle.setText("Show Available Projects")
                self.btn_join.setEnabled(False)
                self.btn_leave.setEnabled(True)
                self.load_projects()
                return

            new_id = self.db.add_volunteer_project(self.volunteer_id, project_id)
            if new_id:
                QMessageBox.information(self, "Joined", f"You have joined project {project_id}.")
                self.show_my = True
                self.title.setText("My Projects")
                self.btn_toggle.setText("Show Available Projects")
                self.btn_join.setEnabled(False)
                self.btn_leave.setEnabled(True)
                self.load_projects()
                return
            else:
                QMessageBox.warning(self, "Error", "Could not join project. No ID returned.")
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"An error occurred while joining project: {e}")

    # 🔥 NEW — Leave selected project
    def leave_selected_project(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.warning(self, "Selection Error", "Select a project to leave.")
            return

        row = items[0].row()
        project_id = self.table.item(row, 0).text()

        if not project_id:
            QMessageBox.warning(self, "Error", "Selected project ID is empty.")
            return

        # locate assignment doc
        assignment = self.db.db.volunteer_project.find_one(
            {"volunteer_id": self.volunteer_id, "project_id": project_id}
        )

        if not assignment:
            QMessageBox.information(self, "Not Found", "You are not assigned to this project.")
            return

        vp_id = assignment.get("_id")
        reply = QMessageBox.question(
            self,
            "Confirm Leave Project",
            f"Leave project {project_id}? (Assignment ID: {vp_id})",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        self.db.delete_volunteer_project(vp_id)
        QMessageBox.information(self, "Left", f"You have left project {project_id}.")

        # Stay in My Projects view after leaving
        self.show_my = True
        self.title.setText("My Projects")
        self.btn_toggle.setText("Show Available Projects")
        self.btn_join.setEnabled(False)
        self.btn_leave.setEnabled(True)
        self.load_projects()
