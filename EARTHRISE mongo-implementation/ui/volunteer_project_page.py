# ui/volunteer_project_page.py
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox, QHBoxLayout, QLineEdit
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class VolunteerProjectPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB(); self.db.connect()

        # track logged-in volunteer (None when no user logged in)
        self.current_user = None

        self.setObjectName("volunteerProjectPage")
        layout = QVBoxLayout()
        layout.setContentsMargins(16,16,16,16)
        layout.setSpacing(14)

        title = QLabel("🔗 Assignments (Volunteer ↔ Project)")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        form = QHBoxLayout()
        form.setSpacing(10)
        
        self.cmb_vol = QComboBox()
        self.cmb_vol.addItem("Select Volunteer","")
        self.cmb_vol.setMinimumHeight(42)
        self.cmb_vol.setFont(QFont("Segoe UI", 11))
        
        self.cmb_proj = QComboBox()
        self.cmb_proj.addItem("Select Project","")
        self.cmb_proj.setMinimumHeight(42)
        self.cmb_proj.setFont(QFont("Segoe UI", 11))

        # NEW: role input so admin can set/update role directly
        self.input_role = QLineEdit()
        self.input_role.setPlaceholderText("Role (Member / Lead)")
        self.input_role.setMinimumHeight(42)
        self.input_role.setFont(QFont("Segoe UI", 11))
        
        form.addWidget(self.cmb_vol)
        form.addWidget(self.cmb_proj)
        form.addWidget(self.input_role)
        layout.addLayout(form)

        # Buttons
        btns = QHBoxLayout()
        btns.setSpacing(12)
        
        self.btn_add = QPushButton("➕ Assign")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.assign)

        # Update / Delete for admin
        self.btn_update = QPushButton("✏️ Update Role")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self.update_assignment)
        self.btn_update.setEnabled(False)

        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_assignment)

        # NOTE: Leave Project removed for admin pages

        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setMinimumHeight(48)
        self.btn_refresh.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_list)
        
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_refresh)
        layout.addLayout(btns)

        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["VP ID","Volunteer ID","Volunteer Name","Project ID","Project Name","Role"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_volunteers(); 
        self.load_projects(); 
        self.load_list()

    def set_current_user(self, volunteer_id):
        """
        Call this from your main app after login with the logged-in volunteer's ID (e.g. "V01").
        Kept for compatibility but admin page does not expose a Leave button.
        """
        self.current_user = volunteer_id
        # no leave button handling required for admin page

    def load_volunteers(self):
        try:
            rows = self.db.list_volunteers()
            self.cmb_vol.clear(); self.cmb_vol.addItem("Select Volunteer","")
            for r in rows:
                self.cmb_vol.addItem(f"{r[0]} - {r[1]}", r[0])
        except Exception as e:
            QMessageBox.warning(self,"Error",f"Error loading volunteers: {e}")

    def load_projects(self):
        try:
            rows = self.db.list_projects()
            self.cmb_proj.clear(); self.cmb_proj.addItem("Select Project","")
            for r in rows:
                self.cmb_proj.addItem(f"{r[0]} - {r[1]}", r[0])
        except Exception as e:
            QMessageBox.warning(self,"Error",f"Error loading projects: {e}")

    def assign(self):
        vol = self.cmb_vol.currentData(); 
        proj = self.cmb_proj.currentData()
        role = self.input_role.text().strip() or None

        if not vol or not proj:
            QMessageBox.warning(self,"Input Error","Select volunteer and project.")
            return

        # When using Mongo adapter, check collection for duplicate
        try:
            # If wrapper exposes .db with a pymongo collection, use it
            if getattr(self.db, "db", None) is not None:
                try:
                    if self.db.db.volunteer_project.find_one({"volunteer_id": vol, "project_id": proj}):
                        QMessageBox.warning(self,"Error","This volunteer is already assigned to the project.")
                        return
                except Exception:
                    # collection might have different schema; ignore and rely on adapter
                    pass
        except Exception:
            pass

        # Try adapter which may accept role argument; fallback to adapter without role
        try:
            if hasattr(self.db, "add_volunteer_project"):
                try:
                    new_id = self.db.add_volunteer_project(vol, proj, role=role)
                except TypeError:
                    new_id = self.db.add_volunteer_project(vol, proj)
            else:
                # If no adapter, try to insert via underlying mongo if available
                if getattr(self.db, "db", None) is not None:
                    doc = {"volunteer_id": vol, "project_id": proj}
                    if role:
                        doc["role"] = role
                    # generate vp_id if not provided by adapter
                    last = self.db.db.volunteer_project.find_one(sort=[("vp_id", -1)])
                    try:
                        if last and "vp_id" in last:
                            last_num = int(str(last["vp_id"]).lstrip("VP").lstrip("0"))
                            new_num = last_num + 1
                        else:
                            new_num = 1
                        vp_id = f"VP{new_num:02d}"
                    except Exception:
                        vp_id = None
                    if vp_id:
                        doc["vp_id"] = vp_id
                    res = self.db.db.volunteer_project.insert_one(doc)
                    new_id = doc.get("vp_id") or (getattr(res, "inserted_id", None))
                else:
                    # last fallback: try adapter-less SQL via cursor (not ideal for mongo attendance)
                    cur = self.db.get_cursor()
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
                    cur.execute("INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES (:1, :2, :3, SYSDATE)",
                                (new_id, vol, proj))
                    try:
                        self.db.commit()
                    except Exception:
                        pass

            QMessageBox.information(self,"Assigned",f"Assignment {new_id} created.")
            self.input_role.clear()
            self.load_list()
        except Exception as e:
            QMessageBox.warning(self,"Error","Assignment failed.\n" + str(e))

    def load_list(self):
        try:
            rows = self.db.list_volunteer_project()
            # normalise rows for table consumption: support dict (mongo) or sequence (adapter)
            processed = []
            for r in rows:
                if isinstance(r, dict):
                    vp = r.get("vp_id") or r.get("vpId") or r.get("_id")
                    vol = r.get("volunteer_id") or r.get("volunteerId") or r.get("vol_id")
                    vname = r.get("volunteer_name") or r.get("full_name") or r.get("volunteerName") or ""
                    proj = r.get("project_id") or r.get("projectId") or r.get("project_id")
                    pname = r.get("project_name") or r.get("projectName") or ""
                    role = r.get("role") or ""
                    processed.append([vp, vol, vname, proj, pname, role])
                else:
                    # assume sequence: pad to 6 elements if shorter
                    seq = list(r)
                    while len(seq) < 6:
                        seq.append("")
                    processed.append(seq[:6])
            self.table.setRowCount(len(processed))
            for i,r in enumerate(processed):
                for j,val in enumerate(r):
                    self.table.setItem(i,j,QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self,"Load Error",f"Error loading assignments: {e}")

    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items: 
            self.btn_update.setEnabled(False)
            self.selected_vp_id = None
            return

        row = items[0].row()
        # defensive reads
        def text_at(r,c):
            it = self.table.item(r,c)
            return it.text() if it is not None else ""

        self.selected_vp_id = text_at(row,0)
        vol_id = text_at(row,1)
        proj_id = text_at(row,3)
        role = text_at(row,5)

        idx_v = self.cmb_vol.findData(vol_id)
        if idx_v >= 0: 
            self.cmb_vol.setCurrentIndex(idx_v)

        idx_p = self.cmb_proj.findData(proj_id)
        if idx_p >= 0: 
            self.cmb_proj.setCurrentIndex(idx_p)

        # populate role input and enable update
        self.input_role.setText(role or "")
        self.btn_update.setEnabled(True)

    def update_assignment(self):
        vp_id = getattr(self, "selected_vp_id", None)
        if not vp_id:
            QMessageBox.warning(self, "Error", "Select an assignment to update.")
            return

        role = self.input_role.text().strip() or None

        try:
            ok = False
            # prefer adapter method if available
            if hasattr(self.db, "update_volunteer_project"):
                try:
                    # try keyword form
                    ok = self.db.update_volunteer_project(vp_id, role=role)
                except TypeError:
                    try:
                        ok = self.db.update_volunteer_project(vp_id, role)
                    except Exception:
                        ok = False

            # If adapter didn't update or not present, attempt direct mongo update (if wrapper exposes .db)
            if not ok and getattr(self.db, "db", None) is not None:
                try:
                    # try to match by vp_id field, otherwise by _id
                    res = self.db.db.volunteer_project.update_one({"vp_id": vp_id}, {"$set": {"role": role}})
                    if getattr(res, "modified_count", None) is not None:
                        ok = res.modified_count > 0
                    else:
                        # fallback success check
                        ok = True
                except Exception:
                    ok = False

            # Fallback: try SQL update (only if role column exists; else will raise and be ignored)
            if not ok:
                try:
                    cur = self.db.get_cursor()
                    try:
                        cur.execute("""
                            UPDATE volunteer_project
                            SET role = :role
                            WHERE vp_id = :aid
                        """, {"role": role, "aid": vp_id})
                        try:
                            self.db.commit()
                        except Exception:
                            pass
                        ok = True
                    finally:
                        try:
                            cur.close()
                        except Exception:
                            pass
                except Exception:
                    # ignore SQL fallback failure
                    ok = ok or False

            if ok:
                QMessageBox.information(self, "Updated", f"Assignment {vp_id} updated.")
                self.load_list()
            else:
                QMessageBox.warning(self, "Not Updated", "No changes saved or update not supported on this DB.")
        except Exception as e:
            QMessageBox.critical(self, "Update Error", f"Could not update assignment:\n{e}")

    def delete_assignment(self):
        vp_id = getattr(self, "selected_vp_id", None)
        if not vp_id:
            QMessageBox.warning(self, "Error", "Select an assignment to delete.")
            return

        reply = QMessageBox.question(self,"Confirm Delete",
                                     f"Delete assignment {vp_id}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        # try adapter first
        try:
            if hasattr(self.db, "delete_volunteer_project"):
                self.db.delete_volunteer_project(vp_id)
            elif getattr(self.db, "db", None) is not None:
                self.db.db.volunteer_project.delete_one({"vp_id": vp_id})
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM volunteer_project WHERE vp_id = :1", (vp_id,))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self,"Deleted",f"Assignment {vp_id} deleted.")
            self.load_list()
        except Exception as e:
            QMessageBox.critical(self, "Delete Error", f"Could not delete assignment:\n{e}")
