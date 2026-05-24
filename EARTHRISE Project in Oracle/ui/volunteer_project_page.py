# ui/volunteer_project_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QPushButton, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from database.db_oracle import OracleDB


class VolunteerProjectPage(QWidget):
    """
    Admin page to assign volunteers to projects and manage assignments.
    Clean version without a ROLE column in DB schema.
    """

    def __init__(self, db=None):
        super().__init__()
        self.db = db or OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        self.setObjectName("contentFrame")
        self._build_ui()
        self.load_selectors()
        self.load_assignments()

    # ---------------- UI ----------------
    def _build_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        title = QLabel("Assignments — Volunteers ↔ Projects")
        title.setObjectName("pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)
        # selectors row
        sel_row = QHBoxLayout()

        self.cmb_volunteers = QComboBox()
        self.cmb_volunteers.setEditable(False)
        self.cmb_volunteers.setPlaceholderText("Select Volunteer")
        sel_row.addWidget(self.cmb_volunteers)

        self.cmb_projects = QComboBox()
        self.cmb_projects.setEditable(False)
        self.cmb_projects.setPlaceholderText("Select Project")
        sel_row.addWidget(self.cmb_projects)

        layout.addLayout(sel_row)

        # buttons row
        btn_row = QHBoxLayout()

        self.btn_add = QPushButton("➕ Assign Volunteer")
        self.btn_add.setObjectName("actionBtn")
        self.btn_add.clicked.connect(self.add_assignment)
        btn_row.addWidget(self.btn_add)

        self.btn_update = QPushButton("✏️ Update Assignment")
        self.btn_update.setObjectName("actionBtn")
        self.btn_update.clicked.connect(self.update_assignment)
        self.btn_update.setEnabled(False)
        btn_row.addWidget(self.btn_update)

        self.btn_delete = QPushButton("🗑️ Delete Assignment")
        self.btn_delete.setObjectName("delete")
        self.btn_delete.clicked.connect(self.delete_assignment)
        btn_row.addWidget(self.btn_delete)

        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setObjectName("actionBtn")
        self.btn_refresh.clicked.connect(self.load_assignments)
        btn_row.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton("🧹 Clear Selection")
        self.btn_clear.setObjectName("actionBtn")
        self.btn_clear.clicked.connect(self.clear_selection)
        btn_row.addWidget(self.btn_clear)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # assignments table   (NO ROLE COLUMN)
        # 6 columns: vp_id, volunteer_id, volunteer_name, project_id, project_name, join_date
        self.table = QTableWidget(0, 6)
        self.table.setObjectName("assignmentTable")
        self.table.setHorizontalHeaderLabels(
            ["Assignment ID", "Volunteer ID", "Volunteer Name", "Project ID", "Project Name", "Join Date"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)

    # ---------------- Load selectors ----------------
    def load_selectors(self):
        try:
            cur = self.db.get_cursor()

            # Volunteers
            self.cmb_volunteers.clear()
            cur.execute("SELECT volunteer_id, full_name FROM volunteers ORDER BY volunteer_id")
            rows = cur.fetchall()
            self.cmb_volunteers.addItem("Select Volunteer", "")
            for r in rows:
                vid, name = r[0], r[1]
                self.cmb_volunteers.addItem(f"{vid} — {name}", vid)

            # Projects
            self.cmb_projects.clear()
            cur.execute("SELECT project_id, project_name FROM projects ORDER BY project_id")
            rows = cur.fetchall()
            self.cmb_projects.addItem("Select Project", "")
            for r in rows:
                pid, pname = r[0], r[1]
                self.cmb_projects.addItem(f"{pid} — {pname}", pid)

            try:
                cur.close()
            except Exception:
                pass

        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Could not load dropdown data:\n{e}")

    # ---------------- Load assignments ----------------
    def load_assignments(self):
        try:
            cur = self.db.get_cursor()
            cur.execute("""
                SELECT vp.vp_id, vp.volunteer_id, v.full_name,
                       vp.project_id, p.project_name,
                       TO_CHAR(vp.join_date,'YYYY-MM-DD')
                FROM volunteer_project vp
                LEFT JOIN volunteers v ON v.volunteer_id = vp.volunteer_id
                LEFT JOIN projects p ON p.project_id = vp.project_id
                ORDER BY vp.vp_id
            """)
            rows = cur.fetchall()
            try:
                cur.close()
            except Exception:
                pass

            self.table.setRowCount(0)

            # defensive: only write up to columnCount to avoid indexing errors
            col_count = self.table.columnCount()
            for r in rows:
                row_index = self.table.rowCount()
                self.table.insertRow(row_index)
                # r may be any sequence; ensure we only iterate up to col_count
                for col, value in enumerate(r):
                    if col >= col_count:
                        break
                    self.table.setItem(row_index, col, QTableWidgetItem("" if value is None else str(value)))

            self.table.resizeColumnsToContents()
            self.btn_update.setEnabled(False)

        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Could not load assignments:\n{e}")

    # ---------------- Event handlers ----------------
    def on_row_selected(self):
        sel = self.table.selectedItems()
        if not sel:
            self.btn_update.setEnabled(False)
            return

        # get row index from the first selected item (safe)
        row = sel[0].row()

        # defensive reads: items might be None
        def text_or_none(row, col):
            item = self.table.item(row, col)
            return item.text() if item is not None else None

        volunteer_id = text_or_none(row, 1)
        project_id = text_or_none(row, 3)

        # set dropdowns (compare as strings; itemData may be None)
        if volunteer_id is not None:
            for i in range(self.cmb_volunteers.count()):
                if str(self.cmb_volunteers.itemData(i)) == str(volunteer_id):
                    self.cmb_volunteers.setCurrentIndex(i)
                    break

        if project_id is not None:
            for i in range(self.cmb_projects.count()):
                if str(self.cmb_projects.itemData(i)) == str(project_id):
                    self.cmb_projects.setCurrentIndex(i)
                    break

        self.btn_update.setEnabled(True)

    def clear_selection(self):
        self.cmb_volunteers.setCurrentIndex(0)
        self.cmb_projects.setCurrentIndex(0)
        self.table.clearSelection()
        self.btn_update.setEnabled(False)

    def _get_selected_assignment_id(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        item = self.table.item(sel[0].row(), 0)
        return item.text() if item is not None else None

    # ---------------- Add assignment ----------------
    def add_assignment(self):
        volunteer_id = self.cmb_volunteers.currentData()
        project_id = self.cmb_projects.currentData()

        if not volunteer_id:
            QMessageBox.warning(self, "Input Error", "Please select a volunteer.")
            return
        if not project_id:
            QMessageBox.warning(self, "Input Error", "Please select a project.")
            return

        try:
            cur = self.db.get_cursor()

            # create next VP_ID
            cur.execute("SELECT vp_id FROM volunteer_project ORDER BY vp_id")
            rows = cur.fetchall()

            if rows:
                last = rows[-1][0]
                try:
                    new_num = int(str(last).lstrip("VP").lstrip("0")) + 1
                except Exception:
                    new_num = len(rows) + 1
                new_id = f"VP{new_num:02d}"
            else:
                new_id = "VP01"

            cur.execute(
                "INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) "
                "VALUES (:1, :2, :3, SYSDATE)",
                (new_id, volunteer_id, project_id)
            )

            try:
                self.db.conn.commit()
            except Exception:
                pass

            try:
                cur.close()
            except Exception:
                pass

            QMessageBox.information(self, "Assigned", f"Volunteer assigned successfully (ID: {new_id})")
            self.clear_selection()
            self.load_assignments()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not assign volunteer:\n{e}")

    # ---------------- Update assignment ----------------
    def update_assignment(self):
        assignment_id = self._get_selected_assignment_id()
        if not assignment_id:
            QMessageBox.warning(self, "Warning", "Select an assignment first.")
            return

        volunteer_id = self.cmb_volunteers.currentData()
        project_id = self.cmb_projects.currentData()

        if not volunteer_id:
            QMessageBox.warning(self, "Validation", "Please select a volunteer.")
            return
        if not project_id:
            QMessageBox.warning(self, "Validation", "Please select a project.")
            return

        try:
            cur = self.db.get_cursor()

            cur.execute("""
                UPDATE volunteer_project
                SET volunteer_id = :vol,
                    project_id   = :proj
                WHERE vp_id = :aid
            """, {"vol": volunteer_id, "proj": project_id, "aid": assignment_id})

            try:
                self.db.conn.commit()
            except Exception:
                pass

            try:
                cur.close()
            except Exception:
                pass

            QMessageBox.information(self, "Updated", f"Assignment {assignment_id} updated.")
            self.clear_selection()
            self.load_assignments()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not update assignment:\n{e}")

    # ---------------- Delete assignment ----------------
    def delete_assignment(self):
        assignment_id = self._get_selected_assignment_id()
        if not assignment_id:
            QMessageBox.warning(self, "Warning", "Select an assignment to delete.")
            return

        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete assignment {assignment_id}?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if confirm != QMessageBox.Yes:
            return

        try:
            cur = self.db.get_cursor()
            cur.execute("DELETE FROM volunteer_project WHERE vp_id = :1", (assignment_id,))
            try:
                self.db.conn.commit()
            except Exception:
                pass
            try:
                cur.close()
            except Exception:
                pass

            QMessageBox.information(self, "Deleted", f"Assignment {assignment_id} deleted.")
            self.load_assignments()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not delete assignment:\n{e}")
