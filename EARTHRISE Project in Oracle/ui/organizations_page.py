# ui/organizations_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database.db_oracle import OracleDB


class OrganizationsPage(QWidget):
    def __init__(self, db: OracleDB = None):
        super().__init__()

        # use provided db or create one
        self.db = db if db is not None else OracleDB()
        try:
            # connect only if not already connected
            if not getattr(self.db, "conn", None):
                self.db.connect()
        except Exception as e:
            print("Warning: could not connect DB in OrganizationsPage init:", e)

        # storage for mapping discovered DB columns (filled in load_organizations)
        self._db_cols = []
        self._idx_id = None
        self._idx_name = None
        self._idx_email = None
        self._idx_phone = None

        self.setObjectName("organizationsPage")
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(12, 12, 12, 12)
        self.layout.setSpacing(10)
        self.setLayout(self.layout)

        title = QLabel("🏢 Organizations")
        title.setProperty("class", "pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        title.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        # ----------------- NEW: top area with inputs left and buttons right -----------------
        top_row = QHBoxLayout()
        top_row.setSpacing(12)

        # Left: inputs (Name, Email, Phone) — make them expand so they stay visible
        inputs_layout = QHBoxLayout()
        inputs_layout.setSpacing(10)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Organization name")
        self.input_name.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        inputs_layout.addWidget(self.input_name)

        self.input_email = QLineEdit()
        self.input_email.setPlaceholderText("Email")
        self.input_email.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        inputs_layout.addWidget(self.input_email)

        self.input_phone = QLineEdit()
        self.input_phone.setPlaceholderText("Phone")
        self.input_phone.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        inputs_layout.addWidget(self.input_phone)

        top_row.addLayout(inputs_layout, 3)  # give inputs most of the horizontal space

        # Right: buttons — keep them grouped and with consistent fixed height
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)

        btn_add = QPushButton("➕ Add Organization")
        btn_add.setObjectName("primary")
        btn_add.setFixedHeight(48)
        btn_add.clicked.connect(self.add_organization_dialog)
        buttons_layout.addWidget(btn_add)

        self.btn_update = QPushButton("✏️ Update Organization")
        self.btn_update.setObjectName("primary")
        self.btn_update.setEnabled(False)
        self.btn_update.setFixedHeight(48)
        self.btn_update.clicked.connect(self.update_organization)
        buttons_layout.addWidget(self.btn_update)

        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.setFixedHeight(48)
        btn_refresh.clicked.connect(self.load_organizations)
        buttons_layout.addWidget(btn_refresh)

        top_row.addLayout(buttons_layout, 1)  # buttons take less horizontal space

        self.layout.addLayout(top_row)
        # -------------------------------------------------------------------------------

        # Table
        self.table = QTableWidget(0, 4)  # default 4 columns: ID, Name, Email, Phone
        self.table.setHorizontalHeaderLabels(["Org ID", "Name", "Email", "Phone"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # react to selection so we can populate inputs and enable Update
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        self.layout.addWidget(self.table)

        # load initial data
        self.load_organizations()

    # ---------------- rest of the class remains unchanged ----------------
    def _rows_from_db(self):

        if hasattr(self.db, "list_organizations"):
            try:
                raw = self.db.list_organizations()
                if raw and isinstance(raw[0], (list, tuple)):
                    cols = ["ORG_ID", "ORG_NAME", "ORG_EMAIL", "PHONE"]
                    rows = [list(r) for r in raw]
                    return cols, rows
                if raw and isinstance(raw[0], dict):
                    cols = list(raw[0].keys())
                    rows = [[r.get(c) for c in cols] for r in raw]
                    return cols, rows
                return ["ORG_ID", "ORG_NAME", "ORG_EMAIL", "PHONE"], []
            except Exception as e:
                print("list_organizations() exists but raised:", e)

        conn = getattr(self.db, "conn", None)
        if not conn:
            try:
                self.db.connect()
                conn = self.db.conn
            except Exception as e:
                raise RuntimeError(f"DB not available: {e}")

        cur = conn.cursor()
        try:
            cur.execute("SELECT * FROM organizations")
            rows = cur.fetchall()
            desc = cur.description or []
            cols = [c[0] for c in desc]
            rows_l = [list(r) for r in rows]
            return cols, rows_l
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def load_organizations(self):
        try:
            cols, rows = self._rows_from_db()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Could not load organizations: {e}")
            return

        self._db_cols = cols

        low_cols = [c.lower() for c in cols]
        id_keys = ["org_id", "id", "organization_id", "orgid"]
        name_keys = ["org_name", "name", "organization", "orgname"]
        email_keys = ["org_email", "email", "orgemail"]
        phone_keys = ["phone", "org_phone", "orgphone", "telephone"]

        def find_index(possible_keys):
            for k in possible_keys:
                k_lower = k.lower()
                if k_lower in low_cols:
                    return low_cols.index(k_lower)
            return None

        self._idx_id = find_index(id_keys)
        self._idx_name = find_index(name_keys)
        self._idx_email = find_index(email_keys)
        self._idx_phone = find_index(phone_keys)

        if self._idx_id is None or self._idx_name is None:
            print("Organizations: columns returned:", cols)
            QMessageBox.warning(self, "Warning",
                                "Organizations table columns are non-standard. See console for details.")

        header_labels = []
        header_labels.append("Org ID" if self._idx_id is not None else (cols[self._idx_id] if self._idx_id is not None else "Org ID"))
        header_labels.append("Name")
        header_labels.append("Email")
        header_labels.append("Phone")
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(header_labels)

        self.table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            def val(i):
                try:
                    return "" if i is None else str(row[i])
                except Exception:
                    return ""

            self.table.setItem(r, 0, QTableWidgetItem(val(self._idx_id) if self._idx_id is not None else ""))
            self.table.setItem(r, 1, QTableWidgetItem(val(self._idx_name) if self._idx_name is not None else ""))
            self.table.setItem(r, 2, QTableWidgetItem(val(self._idx_email) if self._idx_email is not None else ""))
            self.table.setItem(r, 3, QTableWidgetItem(val(self._idx_phone) if self._idx_phone is not None else ""))

        self.table.resizeColumnsToContents()
        self.btn_update.setEnabled(False)

    def add_organization_dialog(self):
        name = self.input_name.text().strip()
        email = self.input_email.text().strip()
        phone = self.input_phone.text().strip() or None
        if not name:
            QMessageBox.warning(self, "Input Error", "Please enter organization name.")
            return

        if hasattr(self.db, "add_organization"):
            try:
                new_id = self.db.add_organization(name, email=email, phone=phone)
                QMessageBox.information(self, "Added", f"Organization {new_id} added.")
                self.input_name.clear()
                self.input_email.clear()
                self.input_phone.clear()
                self.load_organizations()
                return
            except Exception as e:
                print("add_organization() raised:", e)

        conn = getattr(self.db, "conn", None)
        if not conn:
            try:
                self.db.connect()
                conn = self.db.conn
            except Exception as e:
                QMessageBox.critical(self, "DB Error", f"Unable to connect to DB: {e}")
                return

        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO organizations (org_name, org_email, phone) VALUES (:1, :2, :3)", (name, email or None, phone))
            conn.commit()
            QMessageBox.information(self, "Added", "Organization added.")
            self.input_name.clear()
            self.input_email.clear()
            self.input_phone.clear()
            self.load_organizations()
        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Insert Error", f"Could not add organization: {e}")
            print("Insert error:", e)
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def on_row_selected(self):
        sel = self.table.selectedItems()
        if not sel:
            self.btn_update.setEnabled(False)
            return

        row = sel[0].row()

        def text_or_empty(r, c):
            try:
                it = self.table.item(r, c)
                return it.text() if it is not None else ""
            except Exception:
                return ""

        name_text = text_or_empty(row, 1)
        email_text = text_or_empty(row, 2)
        phone_text = text_or_empty(row, 3)

        self.input_name.setText(name_text)
        self.input_email.setText(email_text)
        self.input_phone.setText(phone_text)

        self.btn_update.setEnabled(True)

    def _get_selected_org_id(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        try:
            item = self.table.item(sel[0].row(), 0)
            return item.text() if item is not None else None
        except Exception:
            return None

    def update_organization(self):
        org_id_val = self._get_selected_org_id()
        if not org_id_val:
            QMessageBox.warning(self, "Warning", "Select an organization first.")
            return

        new_name = self.input_name.text().strip()
        new_email = self.input_email.text().strip() or None
        new_phone = self.input_phone.text().strip() or None

        if not new_name:
            QMessageBox.warning(self, "Validation", "Name cannot be empty.")
            return

        if hasattr(self.db, "update_organization"):
            try:
                try:
                    ok = self.db.update_organization(org_id_val, name=new_name, email=new_email, phone=new_phone)
                except TypeError:
                    ok = self.db.update_organization(org_id_val, new_name, new_email, new_phone)
                if ok:
                    QMessageBox.information(self, "Updated", "Organization updated.")
                    self.input_name.clear()
                    self.input_email.clear()
                    self.input_phone.clear()
                    self.load_organizations()
                    return
            except Exception as e:
                print("update_organization() raised:", e)

        cols = self._db_cols or []
        id_col = cols[self._idx_id] if (self._idx_id is not None and self._idx_id < len(cols)) else "ORG_ID"
        name_col = cols[self._idx_name] if (self._idx_name is not None and self._idx_name < len(cols)) else "ORG_NAME"
        email_col = cols[self._idx_email] if (self._idx_email is not None and self._idx_email < len(cols)) else "ORG_EMAIL"
        phone_col = cols[self._idx_phone] if (self._idx_phone is not None and self._idx_phone < len(cols)) else "PHONE"

        conn = getattr(self.db, "conn", None)
        if not conn:
            try:
                self.db.connect()
                conn = self.db.conn
            except Exception as e:
                QMessageBox.critical(self, "DB Error", f"Unable to connect to DB: {e}")
                return

        cur = conn.cursor()
        try:
            sql = f"UPDATE organizations SET {name_col} = :1, {email_col} = :2, {phone_col} = :3 WHERE {id_col} = :4"
            cur.execute(sql, (new_name, new_email, new_phone, org_id_val))
            conn.commit()
            QMessageBox.information(self, "Updated", "Organization updated.")
            self.input_name.clear()
            self.input_email.clear()
            self.input_phone.clear()
            self.load_organizations()
        except Exception as e:
            conn.rollback()
            QMessageBox.critical(self, "Update Error", f"Could not update organization: {e}")
            print("Update error:", e)
        finally:
            try:
                cur.close()
            except Exception:
                pass
