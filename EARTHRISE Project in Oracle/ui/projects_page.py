# ui/projects_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QDateEdit, QComboBox, QTableWidget, QTableWidgetItem, QMessageBox, QTextEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QDate, Qt
from database.db_oracle import OracleDB


class ProjectsPage(QWidget):
    def __init__(self):
        super().__init__()

        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        self.conn = getattr(self.db, "conn", None)

        self.init_ui()
        self.load_projects()

    # ----------------------------------------------------
    # UI BUILD
    # ----------------------------------------------------
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title = QLabel("📁 Project Management")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        # ----------- FORM TITLE -----------
        form_label = QLabel("Add / Update Project")
        form_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        form_label.setStyleSheet("margin-top: 10px;")
        layout.addWidget(form_label)

        # ----------- FORM ROW 1 -----------
        form_row1 = QHBoxLayout()
        form_row1.setSpacing(15)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Project Name *")

        self.cmb_org = QComboBox()
        self.cmb_org.setPlaceholderText("Select Organization")
        self.load_organizations()

        form_row1.addWidget(self.input_name)
        form_row1.addWidget(self.cmb_org)

        layout.addLayout(form_row1)

        # ----------- DESCRIPTION -----------
        self.input_description = QTextEdit()
        self.input_description.setPlaceholderText("Project Description")
        self.input_description.setMaximumHeight(90)
        layout.addWidget(self.input_description)

        # ----------- DATE ROW -----------
        form_row2 = QHBoxLayout()
        form_row2.setSpacing(15)

        lbl_start = QLabel("Start Date:")
        lbl_end = QLabel("End Date:")

        self.input_start = QDateEdit()
        self.input_start.setCalendarPopup(True)
        self.input_start.setDate(QDate.currentDate())
        self.input_start.setDisplayFormat("yyyy-MM-dd")

        self.input_end = QDateEdit()
        self.input_end.setCalendarPopup(True)
        self.input_end.setDate(QDate.currentDate())
        self.input_end.setDisplayFormat("yyyy-MM-dd")

        form_row2.addWidget(lbl_start)
        form_row2.addWidget(self.input_start)
        form_row2.addWidget(lbl_end)
        form_row2.addWidget(self.input_end)
        form_row2.addStretch()

        layout.addLayout(form_row2)

        # ----------- BUTTON ROW -----------
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        # Add
        self.btn_add = QPushButton("➕ Add Project")
        self.btn_add.setObjectName("actionBtn")
        # connect to wrapper that collects form values and calls add_project(...)
        self.btn_add.clicked.connect(self.on_add_project_clicked)
        btn_layout.addWidget(self.btn_add)

        # Update
        self.btn_update = QPushButton("✏️ Update Project")
        self.btn_update.setObjectName("actionBtn")
        self.btn_update.clicked.connect(self.update_project)
        btn_layout.addWidget(self.btn_update)

        # Delete
        self.btn_delete = QPushButton("🗑️ Delete Project")
        self.btn_delete.setObjectName("delete")
        self.btn_delete.clicked.connect(self.delete_project)
        btn_layout.addWidget(self.btn_delete)

        # Refresh
        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setObjectName("actionBtn")
        self.btn_load.clicked.connect(self.load_projects)
        btn_layout.addWidget(self.btn_load)

        # Clear
        self.btn_clear = QPushButton("🧹 Clear Form")
        self.btn_clear.setObjectName("actionBtn")
        self.btn_clear.clicked.connect(self.clear_form)
        btn_layout.addWidget(self.btn_clear)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        # ----------- TABLE -----------
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["Project ID", "Name", "Description", "Organization", "Start Date", "End Date"]
        )
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        layout.addWidget(self.table)

        self.setLayout(layout)

    # ----------------------------------------------------
    # CLEAR FORM
    # ----------------------------------------------------
    def clear_form(self):
        self.input_name.clear()
        self.input_description.clear()
        self.cmb_org.setCurrentIndex(0)
        self.input_start.setDate(QDate.currentDate())
        self.input_end.setDate(QDate.currentDate())
        self.table.clearSelection()

    # ----------------------------------------------------
    # TABLE ROW SELECTED
    # ----------------------------------------------------
    def on_row_selected(self):
        selected = self.table.selectedItems()
        if not selected:
            return

        row = selected[0].row()

        self.input_name.setText(self.table.item(row, 1).text())
        self.input_description.setPlainText(self.table.item(row, 2).text())

        org_id = self.table.item(row, 3).text()

        # prefer matching by data stored in the combo; fallback to visible text
        index = self.cmb_org.findData(org_id)
        if index >= 0:
            self.cmb_org.setCurrentIndex(index)
        else:
            index2 = self.cmb_org.findText(org_id)
            if index2 >= 0:
                self.cmb_org.setCurrentIndex(index2)

        start_date = self.table.item(row, 4).text()
        end_date = self.table.item(row, 5).text()

        if start_date:
            self.input_start.setDate(QDate.fromString(start_date, "yyyy-MM-dd"))
        if end_date:
            self.input_end.setDate(QDate.fromString(end_date, "yyyy-MM-dd"))

    # ----------------------------------------------------
    # LOAD ORGANIZATIONS
    # ----------------------------------------------------
    def load_organizations(self):
        try:
            cursor = self.db.get_cursor()
            cursor.execute("SELECT org_id, org_name FROM organizations ORDER BY org_id")
            rows = cursor.fetchall()

            self.cmb_org.clear()
            self.cmb_org.addItem("Select Organization", "")

            for org_id, org_name in rows:
                # store org_id as both text and data for safe retrieval
                self.cmb_org.addItem(f"{org_id} — {org_name}", org_id)

        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading organizations:\n{e}")

    # ----------------------------------------------------
    # LOAD PROJECTS
    # ----------------------------------------------------
    def load_projects(self):
        try:
            cursor = self.db.get_cursor()
            cursor.execute("""
                SELECT project_id, project_name, description, org_id, 
                       TO_CHAR(start_date, 'YYYY-MM-DD'),
                       TO_CHAR(end_date, 'YYYY-MM-DD')
                FROM projects
                ORDER BY project_id
            """)

            rows = cursor.fetchall()

            self.table.setRowCount(len(rows))

            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    self.table.setItem(i, j, QTableWidgetItem(str(value)))

            self.table.resizeColumnsToContents()

        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading projects:\n{e}")

    # ----------------------------------------------------
    # GET SELECTED PROJECT ID
    # ----------------------------------------------------
    def get_selected_project_id(self):
        selected = self.table.selectedItems()
        if selected:
            return self.table.item(selected[0].row(), 0).text()
        return None

    # ----------------------------------------------------
    # ADD PROJECT (DB helper)
    # ----------------------------------------------------
    def add_project(self, name, desc, org_id, start_date=None, end_date=None):
        """
        Insert a new project, using safe named binds.
        start_date and end_date may be strings 'YYYY-MM-DD' or datetime.date/datetime.
        Returns new project id.
        """
        # prefer db adapter if available
        if hasattr(self.db, "add_project"):
            return self.db.add_project(org_id, name, desc, start_date, end_date)

        # fallback legacy behavior using raw connection
        cur = self.conn.cursor()
        try:
            # *** create a new ID logic - adapt to your schema ***
            cur.execute("SELECT project_id FROM projects ORDER BY project_id")
            rows = cur.fetchall()
            if rows:
                last = rows[-1][0]  # adjust index if project_id is first column
                try:
                    new_num = int(last[1:]) + 1
                except Exception:
                    new_num = len(rows) + 1
                new_id = f"P{new_num:02d}"
            else:
                new_id = "P01"

            sql = """
                INSERT INTO projects (project_id, project_name, description, org_id, start_date, end_date)
                VALUES (:pid, :pname, :pdesc, :org,
                        CASE WHEN :start_date IS NULL THEN NULL ELSE TO_DATE(:start_date, 'YYYY-MM-DD') END,
                        CASE WHEN :end_date IS NULL THEN NULL ELSE TO_DATE(:end_date, 'YYYY-MM-DD') END)
            """

            params = {
                "pid": new_id,
                "pname": name,
                "pdesc": desc,
                "org": org_id,
                # pass None or YYYY-MM-DD strings
                "start_date": None if not start_date else (start_date.strftime("%Y-%m-%d") if hasattr(start_date, "strftime") else start_date),
                "end_date": None if not end_date else (end_date.strftime("%Y-%m-%d") if hasattr(end_date, "strftime") else end_date)
            }

            cur.execute(sql, params)
            try:
                self.conn.commit()
            except Exception:
                pass

            return new_id
        finally:
            cur.close()

    # ----------------------------------------------------
    # UI wrapper that reads form and calls add_project(...)
    # ----------------------------------------------------
    def on_add_project_clicked(self):
        name = self.input_name.text().strip()
        desc = self.input_description.toPlainText().strip()
        # prefer data stored in combo (org_id), fallback to visible text
        org_id = self.cmb_org.currentData() or self.cmb_org.currentText()

        start_date = self.input_start.date().toString("yyyy-MM-dd") if self.input_start.date() else None
        end_date = self.input_end.date().toString("yyyy-MM-dd") if self.input_end.date() else None

        if not name:
            QMessageBox.warning(self, "Validation", "Project name is required.")
            return
        if not org_id:
            QMessageBox.warning(self, "Validation", "Please select an organization.")
            return

        try:
            new_id = self.add_project(name, desc, org_id, start_date, end_date)
            QMessageBox.information(self, "Success", f"Project created with ID: {new_id}")
            self.clear_form()
            self.load_projects()
        except Exception as e:
            QMessageBox.critical(self, "Insert Error", f"Could not add project: {e}")

    # ----------------------------------------------------
    # UPDATE PROJECT
    # ----------------------------------------------------
    def update_project(self):
        pid = self.get_selected_project_id()
        if not pid:
            QMessageBox.warning(self, "Error", "Select a project to update.")
            return

        # collect values from form
        name = self.input_name.text().strip()
        desc = self.input_description.toPlainText().strip()

        # IMPORTANT: get org_id from combo .currentData() (stores the actual id)
        org_id = self.cmb_org.currentData()
        if not org_id:
            # fallback: maybe the combo only contains visible text like "O01 — Name"
            visible = self.cmb_org.currentText().strip()
            # try to split on space or dash to extract id portion
            if visible:
                org_id = visible.split()[0]

        start_date = self.input_start.date().toString("yyyy-MM-dd") if self.input_start.date() else None
        end_date = self.input_end.date().toString("yyyy-MM-dd") if self.input_end.date() else None

        params = {}
        if name:
            params["project_name"] = name
        if desc:
            params["description"] = desc
        if org_id:
            params["org_id"] = org_id
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date

        try:
            if hasattr(self.db, "update_project"):
                ok = self.db.update_project(pid, **params)
            else:
                # fallback raw SQL update
                cur = self.db.get_cursor()
                set_clause = ", ".join([f"{k}=:{k}" for k in params.keys()])
                params2 = params.copy()
                params2["id"] = pid
                cur.execute(f"UPDATE projects SET {set_clause} WHERE project_id = :id", params2)
                try:
                    self.db.commit()
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
                ok = True

            if ok:
                QMessageBox.information(self, "Updated", f"Project {pid} updated.")
                self.load_projects()
            else:
                QMessageBox.warning(self, "Update Failed", "Could not update project.")
        except Exception as e:
            QMessageBox.critical(self, "Update Error", f"Could not update project: {e}")

    # ----------------------------------------------------
    # DELETE PROJECT
    # ----------------------------------------------------
    def delete_project(self):
        pid = self.get_selected_project_id()
        if not pid:
            QMessageBox.warning(self, "Error", "Select a project to delete.")
            return

        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete project {pid}?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return

        try:
            if hasattr(self.db, "delete_project"):
                self.db.delete_project(pid)
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM projects WHERE project_id = :1", (pid,))
                try:
                    self.db.commit()
                finally:
                    try:
                        cur.close()
                    except Exception:
                        pass
            QMessageBox.information(self, "Deleted", f"Project {pid} deleted.")
            self.load_projects()
        except Exception as e:
            QMessageBox.critical(self, "Delete Error", f"Could not delete project: {e}")
