# ui/resources_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QTextEdit, QPushButton,
    QHBoxLayout, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QSpinBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from datetime import datetime

from database.db_oracle import OracleDB


class ResourcesPage(QWidget):
    """
    Admin Resources management page.
    - Left: form to Add / Update resources
    - Right: table listing resources
    - Uses adapter methods where present (list_resources, add_resource, update_resource, delete_resource)
      and falls back to Oracle SQL for CRUD & to load project list for the Project dropdown.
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
        self.load_projects()
        self.load_resources()

    def _build_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Left side: form
        left = QVBoxLayout()
        left.setSpacing(10)

        title = QLabel("Resources Management")
        title.setObjectName("pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        title.setAlignment(Qt.AlignLeft)
        left.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        # Resource ID (optional / auto)
        self.input_res_id = QLineEdit()
        self.input_res_id.setPlaceholderText("Resource ID (leave blank for auto)")
        left.addWidget(self.input_res_id)

        # Project ID (use plain line edit; we will populate suggestion via load_projects)
        self.input_project_id = QLineEdit()
        self.input_project_id.setPlaceholderText("Project ID (e.g., P01) or leave blank")
        left.addWidget(self.input_project_id)

        # Resource name
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Resource Name *")
        left.addWidget(self.input_name)

        # Quantity (spin box)
        self.input_qty = QSpinBox()
        self.input_qty.setMinimum(0)
        self.input_qty.setMaximum(1000000)
        self.input_qty.setValue(1)
        self.input_qty.setPrefix("")
        left.addWidget(self.input_qty)

        # Description
        self.input_desc = QTextEdit()
        self.input_desc.setPlaceholderText("Description")
        self.input_desc.setMaximumHeight(90)
        left.addWidget(self.input_desc)

        # Buttons row
        btn_row = QHBoxLayout()
        self.btn_add = QPushButton("➕ Add Resource")
        self.btn_add.setObjectName("actionBtn")
        self.btn_add.clicked.connect(self.add_resource)
        btn_row.addWidget(self.btn_add)

        self.btn_update = QPushButton("✏️ Update Resource")
        self.btn_update.setObjectName("actionBtn")
        self.btn_update.clicked.connect(self.update_resource)
        btn_row.addWidget(self.btn_update)

        self.btn_delete = QPushButton("🗑️ Delete Resource")
        self.btn_delete.setObjectName("delete")
        self.btn_delete.clicked.connect(self.delete_resource)
        btn_row.addWidget(self.btn_delete)

        left.addLayout(btn_row)

        btn_row2 = QHBoxLayout()
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setObjectName("actionBtn")
        self.btn_refresh.clicked.connect(self.load_resources)
        btn_row2.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton("🧹 Clear Form")
        self.btn_clear.setObjectName("actionBtn")
        self.btn_clear.clicked.connect(self.clear_form)
        btn_row2.addWidget(self.btn_clear)

        left.addLayout(btn_row2)
        left.addStretch()

        # Right side: table
        right = QVBoxLayout()
        self.table = QTableWidget(0, 5)
        self.table.setObjectName("dataTable")
        self.table.setHorizontalHeaderLabels(["Resource ID", "Project ID", "Resource Name", "Quantity", "Description"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        right.addWidget(self.table)

        layout.addLayout(left, 1)
        layout.addLayout(right, 2)
        self.setLayout(layout)

    # ---------------- Helpers ----------------
    def clear_form(self):
        self.input_res_id.clear()
        self.input_project_id.clear()
        self.input_name.clear()
        self.input_qty.setValue(1)
        self.input_desc.clear()
        self.table.clearSelection()

    def on_row_selected(self):
        sel = self.table.selectedItems()
        if not sel:
            return
        row = sel[0].row()
        self.input_res_id.setText(self.table.item(row, 0).text())
        self.input_project_id.setText(self.table.item(row, 1).text())
        self.input_name.setText(self.table.item(row, 2).text())
        try:
            qty = int(self.table.item(row, 3).text())
        except Exception:
            qty = 0
        self.input_qty.setValue(qty)
        self.input_desc.setPlainText(self.table.item(row, 4).text())

    # ---------------- Load Projects (SQL SELECT per Option A) ----------------
    def load_projects(self):
        """
        Loads projects so the admin can know project ids.
        This uses SQL SELECT because Option A requested SQL SELECT for loading projects.
        """
        try:
            cur = self.db.get_cursor()
            cur.execute("SELECT project_id, project_name FROM projects ORDER BY project_id")
            rows = cur.fetchall()
            # We don't bind to a combo here; just provide a hint in the project_id input when empty.
            # If user wants, they can type the project_id directly.
            # Optionally: set placeholder to the first project id to hint.
            if rows:
                first = rows[0][0]
                self.input_project_id.setPlaceholderText(f"Project ID (e.g., {first})")
        except Exception:
            # silently ignore if table doesn't exist or cursor not present
            pass

    # ---------------- Load Resources ----------------
    def load_resources(self):
        try:
            resources = []
            if hasattr(self.db, "list_resources"):
                # adapter returns list of rows; each row: [res_id, project_id, resource_name, quantity, description]
                resources = self.db.list_resources() or []
            else:
                cur = self.db.get_cursor()
                cur.execute("""
                    SELECT resource_id, project_id, resource_name, quantity, description
                    FROM resources
                    ORDER BY resource_id
                """)
                resources = cur.fetchall()

            # populate table
            self.table.setRowCount(0)
            for r in resources:
                try:
                    res_id = r[0]
                    proj_id = r[1]
                    name = r[2] or ""
                    qty = r[3] if r[3] is not None else 0
                    desc = r[4] or ""
                except Exception:
                    # dict-like fallback
                    res_id = r.get("_id") or r.get("resource_id")
                    proj_id = r.get("project_id")
                    name = r.get("resource_name") or ""
                    qty = r.get("quantity") or 0
                    desc = r.get("description") or ""

                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(str(res_id)))
                self.table.setItem(row, 1, QTableWidgetItem(str(proj_id)))
                self.table.setItem(row, 2, QTableWidgetItem(str(name)))
                self.table.setItem(row, 3, QTableWidgetItem(str(qty)))
                self.table.setItem(row, 4, QTableWidgetItem(str(desc)))

            self.table.resizeColumnsToContents()

        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Could not load resources:\n{e}")

    # ---------------- Add Resource ----------------
    def add_resource(self):
        project_id = self.input_project_id.text().strip()
        name = self.input_name.text().strip()
        qty = int(self.input_qty.value())
        desc = self.input_desc.toPlainText().strip()

        if not name:
            QMessageBox.warning(self, "Validation", "Resource name is required.")
            return

        try:
            if hasattr(self.db, "add_resource"):
                new_id = self.db.add_resource(project_id or None, name, qty, desc)
            else:
                # SQL fallback - attempt to auto-generate ID (R##)
                cur = self.db.get_cursor()
                try:
                    cur.execute("SELECT resource_id FROM resources ORDER BY resource_id")
                    rows = cur.fetchall()
                    if rows:
                        last = rows[-1][0]
                        try:
                            new_num = int(str(last).lstrip("R").lstrip("0")) + 1
                        except Exception:
                            new_num = len(rows) + 1
                        new_id = f"R{new_num:02d}"
                    else:
                        new_id = "R01"
                except Exception:
                    new_id = None

                cur.execute("""
                    INSERT INTO resources (resource_id, project_id, resource_name, quantity, description)
                    VALUES (:1,:2,:3,:4,:5)
                """, (new_id, project_id or None, name, qty, desc))
                try:
                    self.db.commit()
                except Exception:
                    pass

            QMessageBox.information(self, "Added", f"Resource added (ID: {new_id}).")
            self.clear_form()
            self.load_resources()
        except Exception as e:
            QMessageBox.critical(self, "Insert Error", f"Could not add resource:\n{e}")

    # ---------------- Update Resource ----------------
    def update_resource(self):
        res_id = self.input_res_id.text().strip()
        if not res_id:
            QMessageBox.warning(self, "Select", "Select a resource (or enter its Resource ID) to update.")
            return

        project_id = self.input_project_id.text().strip()
        name = self.input_name.text().strip()
        qty = int(self.input_qty.value())
        desc = self.input_desc.toPlainText().strip()

        if not name:
            QMessageBox.warning(self, "Validation", "Resource name is required.")
            return

        try:
            if hasattr(self.db, "update_resource"):
                self.db.update_resource(res_id, project_id=project_id or None, resource_name=name, quantity=qty, description=desc)
            else:
                cur = self.db.get_cursor()
                cur.execute("""
                    UPDATE resources
                    SET project_id=:1, resource_name=:2, quantity=:3, description=:4
                    WHERE resource_id=:5
                """, (project_id or None, name, qty, desc, res_id))
                try:
                    self.db.commit()
                except Exception:
                    pass

            QMessageBox.information(self, "Updated", f"Resource {res_id} updated.")
            self.clear_form()
            self.load_resources()
        except Exception as e:
            QMessageBox.critical(self, "Update Error", f"Could not update resource:\n{e}")

    # ---------------- Delete Resource ----------------
    def delete_resource(self):
        # prefer a selected row if resource id not typed
        res_id = self.input_res_id.text().strip()
        if not res_id:
            sel = self.table.selectedItems()
            if sel:
                res_id = self.table.item(sel[0].row(), 0).text()

        if not res_id:
            QMessageBox.information(self, "Select", "Select a resource to delete.")
            return

        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete resource {res_id}?", QMessageBox.Yes | QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return

        try:
            if hasattr(self.db, "delete_resource"):
                self.db.delete_resource(res_id)
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM resources WHERE resource_id=:1", (res_id,))
                try:
                    self.db.commit()
                except Exception:
                    pass

            QMessageBox.information(self, "Deleted", f"Resource {res_id} removed.")
            self.clear_form()
            self.load_resources()
        except Exception as e:
            QMessageBox.critical(self, "Delete Error", f"Could not delete resource:\n{e}")
