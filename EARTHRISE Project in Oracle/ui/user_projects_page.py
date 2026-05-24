# ui/user_projects_page.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem,
    QLabel, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from database.db_oracle import OracleDB
import datetime


class UserProjectsPage(QWidget):
    def __init__(self, volunteer_id):
        super().__init__()
        self.volunteer_id = volunteer_id
        self.db = OracleDB()
        self.init_ui()
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout()
        header = QLabel("Projects")
        header.setFont(QFont("Segoe UI", 30, QFont.Bold))
        header.setStyleSheet("color: #0066B3;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)
        header.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        btn_row = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        self.btn_join = QPushButton("Join Selected Project")
        self.btn_leave = QPushButton("Leave Selected Project")
        btn_row.addWidget(self.btn_refresh)
        btn_row.addWidget(self.btn_join)
        btn_row.addWidget(self.btn_leave)
        layout.addLayout(btn_row)

        # main tables area: available projects (left) / joined assignments (right)
        self.tbl_available = QTableWidget()
        self.tbl_available.setColumnCount(6)
        self.tbl_available.setHorizontalHeaderLabels(["#", "Project ID", "Name", "Description", "Org ID", "Date"])
        self.tbl_available.verticalHeader().setVisible(False)
        self.tbl_available.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_available.setEditTriggers(QTableWidget.NoEditTriggers)

        self.tbl_joined = QTableWidget()
        self.tbl_joined.setColumnCount(5)
        self.tbl_joined.setHorizontalHeaderLabels(["#", "Assignment ID", "Project ID", "Project Name", "Role"])
        self.tbl_joined.verticalHeader().setVisible(False)
        self.tbl_joined.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_joined.setEditTriggers(QTableWidget.NoEditTriggers)

        # Column sizing: left side useful settings
        self.tbl_available.horizontalHeader().setStretchLastSection(True)
        self.tbl_available.horizontalHeader().setDefaultSectionSize(140)
        self.tbl_available.horizontalHeader().setSectionResizeMode(0, self.tbl_available.horizontalHeader().ResizeToContents)
        self.tbl_available.horizontalHeader().setSectionResizeMode(1, self.tbl_available.horizontalHeader().ResizeToContents)
        self.tbl_available.horizontalHeader().setSectionResizeMode(2, self.tbl_available.horizontalHeader().ResizeToContents)
        # Make description column stretch
        self.tbl_available.horizontalHeader().setSectionResizeMode(3, self.tbl_available.horizontalHeader().Stretch)
        self.tbl_available.horizontalHeader().setSectionResizeMode(4, self.tbl_available.horizontalHeader().ResizeToContents)
        self.tbl_available.horizontalHeader().setSectionResizeMode(5, self.tbl_available.horizontalHeader().ResizeToContents)

        # Joined table sizing
        self.tbl_joined.horizontalHeader().setStretchLastSection(True)
        self.tbl_joined.horizontalHeader().setDefaultSectionSize(120)
        self.tbl_joined.horizontalHeader().setSectionResizeMode(0, self.tbl_joined.horizontalHeader().ResizeToContents)
        self.tbl_joined.horizontalHeader().setSectionResizeMode(1, self.tbl_joined.horizontalHeader().ResizeToContents)
        self.tbl_joined.horizontalHeader().setSectionResizeMode(2, self.tbl_joined.horizontalHeader().ResizeToContents)
        self.tbl_joined.horizontalHeader().setSectionResizeMode(3, self.tbl_joined.horizontalHeader().Stretch)
        self.tbl_joined.horizontalHeader().setSectionResizeMode(4, self.tbl_joined.horizontalHeader().ResizeToContents)

        # Put tables side by side
        tables_row = QHBoxLayout()
        tables_row.addWidget(self.tbl_available, 3)
        tables_row.addWidget(self.tbl_joined, 2)
        layout.addLayout(tables_row)

        self.setLayout(layout)

        # connect signals
        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_join.clicked.connect(self.join_selected_project)
        self.btn_leave.clicked.connect(self.leave_selected_project)

    def safe_str(self, val):
        if val is None:
            return ""
        if isinstance(val, (datetime.date, datetime.datetime)):
            return val.strftime("%Y-%m-%d %H:%M:%S") if isinstance(val, datetime.datetime) else val.strftime("%Y-%m-%d")
        return str(val)

    def load_data(self):
        """Load available projects and joined assignments into tables."""
        try:
            if not getattr(self.db, "conn", None):
                self.db.connect()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Database connection error: {e}")
            return

        # Load projects
        try:
            projects = self.db.list_projects() or []
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not load projects: {e}")
            projects = []

        self.tbl_available.setRowCount(0)
        for i, p in enumerate(projects):
            proj_id = self.safe_str(p[0]) if len(p) > 0 else ""
            name = self.safe_str(p[1]) if len(p) > 1 else ""
            desc = self.safe_str(p[2]) if len(p) > 2 else ""
            org_id = self.safe_str(p[3]) if len(p) > 3 else ""
            date = self.safe_str(p[4]) if len(p) > 4 else ""

            row = self.tbl_available.rowCount()
            self.tbl_available.insertRow(row)
            self.tbl_available.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.tbl_available.setItem(row, 1, QTableWidgetItem(proj_id))
            self.tbl_available.setItem(row, 2, QTableWidgetItem(name))
            self.tbl_available.setItem(row, 3, QTableWidgetItem(desc))
            self.tbl_available.setItem(row, 4, QTableWidgetItem(org_id))
            self.tbl_available.setItem(row, 5, QTableWidgetItem(date))

        try:
            assignments = []
            try:
                assignments = self.db.list_volunteer_project() or []
            except Exception:
                cur = self.db.conn.cursor()
                try:
                    cur.execute("SELECT vp_id, volunteer_id, project_id, role, join_date FROM volunteer_project WHERE volunteer_id = :1", (self.volunteer_id,))
                    assignments = [list(r) for r in cur.fetchall()]
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not load assignments: {e}")
            assignments = []

        self.tbl_joined.setRowCount(0)
        filtered = []
        for a in assignments:

            try:
                if len(a) >= 2 and str(a[1]) == str(self.volunteer_id):
                    filtered.append(a)
                    continue
            except Exception:
                pass
            for col_val in a:
                if str(col_val) == str(self.volunteer_id):
                    filtered.append(a)
                    break

        for i, a in enumerate(filtered):
            vp_id = self.safe_str(a[0]) if len(a) > 0 else ""
            project_id = self.safe_str(a[3]) if len(a) > 3 else ""
            role = self.safe_str(a[5]) if len(a) > 5 else ""
            project_name = ""
            try:
                for p in projects:
                    if len(p) > 0 and str(p[0]) == project_id:
                        project_name = self.safe_str(p[1]) if len(p) > 1 else ""
                        break
            except Exception:
                pass

            row = self.tbl_joined.rowCount()
            self.tbl_joined.insertRow(row)
            self.tbl_joined.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.tbl_joined.setItem(row, 1, QTableWidgetItem(vp_id))
            self.tbl_joined.setItem(row, 2, QTableWidgetItem(project_id))
            self.tbl_joined.setItem(row, 3, QTableWidgetItem(project_name))
            self.tbl_joined.setItem(row, 4, QTableWidgetItem(role))

    def get_selected_project_id(self):
        sel = self.tbl_available.currentRow()
        if sel < 0:
            return None
        item = self.tbl_available.item(sel, 1)
        return item.text() if item else None

    def get_selected_assignment_id(self):
        sel = self.tbl_joined.currentRow()
        if sel < 0:
            return None
        item = self.tbl_joined.item(sel, 1)
        return item.text() if item else None

    def join_selected_project(self):
        proj_id = self.get_selected_project_id()
        if not proj_id:
            QMessageBox.warning(self, "Select", "Please select a project to join.")
            return
        try:
            new_vp = self.db.add_volunteer_project(self.volunteer_id, proj_id)
            if not new_vp:
                QMessageBox.information(self, "Already a member", f"You are already a member of project {proj_id}.")
            else:
                QMessageBox.information(self, "Joined", f"Joined project {proj_id} (Assignment ID: {new_vp}).")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not join project: {e}")

    def leave_selected_project(self):
        vp_id = self.get_selected_assignment_id()
        if not vp_id:
            QMessageBox.warning(self, "Select", "Please select an assignment to leave.")
            return
        try:
            cur = self.db.conn.cursor()
            try:
                cur.execute("DELETE FROM volunteer_project WHERE vp_id = :1", (vp_id,))
                self.db.conn.commit()
            finally:
                try:
                    cur.close()
                except Exception:
                    pass
            QMessageBox.information(self, "Left", "You have been removed from the project.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not leave project: {e}")
