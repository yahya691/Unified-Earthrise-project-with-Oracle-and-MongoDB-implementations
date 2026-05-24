# ui/attendance_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QHBoxLayout, QVBoxLayout, QTableWidget,
    QTableWidgetItem, QComboBox, QMessageBox, QLineEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB
import re, datetime

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")  # finds YYYY-MM-DD inside strings
STATUS_KEYWORDS = {"PENDING", "ATTENDED", "ABSENT", "CANCELLED", "APPROVED", "REJECTED"}

def _safe_str(v):
    if v is None:
        return ""
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v, datetime.datetime) else v.strftime("%Y-%m-%d")
    return str(v)

def _detect_attendance_fields(row):
    """
    Given a row (list/tuple) returned by DB, heuristically map it to:
    ea_id, volunteer_id, volunteer_name, event_id, status, date
    """
    ea_id = ""
    volunteer_id = ""
    volunteer_name = ""
    event_id = ""
    status = ""
    date = ""

    vals = [_safe_str(x).strip() for x in row]

    leftovers = []
    for v in vals:
        if not v:
            continue
        # attendance id: often starts with EA
        if (not ea_id) and re.match(r"^(EA)\w*", v, re.IGNORECASE):
            ea_id = v
            continue
        # volunteer id: starts with V
        if (not volunteer_id) and re.match(r"^(V)\w*", v, re.IGNORECASE):
            volunteer_id = v
            continue
        # event id: starts with E, but skip EA
        if (not event_id) and re.match(r"^(E)\w*", v, re.IGNORECASE) and not re.match(r"^(EA)\w*", v, re.IGNORECASE):
            event_id = v
            continue
        # status: matches status keywords (case-insensitive)
        if (not status) and v.upper() in STATUS_KEYWORDS:
            status = v
            continue
        # date-like
        if (not date) and DATE_RE.search(v):
            date = v
            continue
        # possibly a volunteer name (fallback) or other text
        leftovers.append(v)

    # leftover heuristics: volunteer name or fallback assignments
    if leftovers:
        # prefer longest leftover as name
        sorted_by_len = sorted(leftovers, key=lambda s: len(s), reverse=True)
        volunteer_name = sorted_by_len[0]
        # if there is another leftover that's not same, and volunteer_id empty, try to assign
        if len(sorted_by_len) > 1 and not volunteer_id:
            for cand in sorted_by_len[1:]:
                if re.match(r"^(V)\w*", cand, re.IGNORECASE):
                    volunteer_id = cand
                    break

    # final attempts: scan row for patterns if something still missing
    if not ea_id:
        for v in vals:
            m = re.search(r"\bEA\d+\b", v, re.IGNORECASE)
            if m:
                ea_id = m.group(0)
                break
    if not event_id:
        for v in vals:
            m = re.search(r"\bE\d+\b", v, re.IGNORECASE)
            if m and not m.group(0).upper().startswith("EA"):
                event_id = m.group(0)
                break
    if not volunteer_id:
        for v in vals:
            m = re.search(r"\bV\d+\b", v, re.IGNORECASE)
            if m:
                volunteer_id = m.group(0)
                break

    return {
        "ea_id": ea_id,
        "volunteer_id": volunteer_id,
        "volunteer_name": volunteer_name,
        "event_id": event_id,
        "status": status,
        "date": date
    }


class AttendancePage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass
        self.conn = getattr(self.db, "conn", None)

        # cache volunteer names to avoid repeated DB lookups
        self._vol_name_cache = {}

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout()
        title = QLabel("Attendance Management")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #0066B3;")
        layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        actions = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        self.cmb_status = QComboBox()
        # ensure the combo has meaningful order - show common choices
        self.cmb_status.addItems(sorted(list(STATUS_KEYWORDS)))
        self.btn_set_status = QPushButton("Set Status")
        # Removed redundant Approval/Reject buttons per request
        self.btn_delete = QPushButton("Delete")

        actions.addWidget(self.btn_refresh)
        actions.addWidget(self.cmb_status)
        actions.addWidget(self.btn_set_status)
        actions.addWidget(self.btn_delete)
        actions.addStretch()
        layout.addLayout(actions)

        filter_row = QHBoxLayout()
        self.input_filter_event = QLineEdit()
        self.input_filter_event.setPlaceholderText("Filter by Event ID")
        self.input_filter_vol = QLineEdit()
        self.input_filter_vol.setPlaceholderText("Filter by Volunteer ID")
        self.btn_apply_filter = QPushButton("Apply Filter")
        self.btn_clear_filter = QPushButton("Clear Filter")
        filter_row.addWidget(self.input_filter_event)
        filter_row.addWidget(self.input_filter_vol)
        filter_row.addWidget(self.btn_apply_filter)
        filter_row.addWidget(self.btn_clear_filter)
        filter_row.addStretch()
        layout.addLayout(filter_row)

        # Table with stable columns
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Attendance ID", "Volunteer ID", "Volunteer Name", "Event ID", "Status", "Date"])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.table)

        # Signals
        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_apply_filter.clicked.connect(self.apply_filter)
        self.btn_clear_filter.clicked.connect(self.clear_filter)
        self.btn_set_status.clicked.connect(self.set_selected_status)
        self.btn_delete.clicked.connect(self.delete_selected)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        # initial disabled state for actions needing a selection
        self.btn_set_status.setEnabled(False)
        self.btn_delete.setEnabled(False)

        self.setLayout(layout)

    def load_data(self):
        """Load attendance rows and map fields robustly."""
        rows = []
        try:
            if hasattr(self.db, "list_event_attendance"):
                rows = self.db.list_event_attendance() or []
            else:
                # fallback SQL; attempt common column ordering
                cur = self.db.get_cursor()
                cur.execute("SELECT ea_id, volunteer_id, event_id, attendance_status, attendance_date FROM event_attendance ORDER BY attendance_date DESC")
                rows = [list(r) for r in cur.fetchall()]
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not load attendance: {e}")
            return

        # Clear and populate table
        self.table.setRowCount(0)
        for r in rows:
            detected = _detect_attendance_fields(r)
            ea_id = detected["ea_id"]
            vol_id = detected["volunteer_id"]
            vol_name = detected["volunteer_name"]
            event_id = detected["event_id"]
            status = detected["status"]
            date = detected["date"]

            # If volunteer name missing but we have volunteer id, try lookup via adapter or SQL
            if (not vol_name) and vol_id:
                # try cache first
                if vol_id in self._vol_name_cache:
                    vol_name = self._vol_name_cache[vol_id]
                else:
                    name_found = None
                    try:
                        if hasattr(self.db, "get_volunteer"):
                            v = self.db.get_volunteer(vol_id)
                            if v and v.get("full_name"):
                                name_found = v.get("full_name")
                        else:
                            cur = self.db.get_cursor()
                            cur.execute("SELECT full_name FROM volunteers WHERE volunteer_id = :1", (vol_id,))
                            rname = cur.fetchone()
                            if rname:
                                name_found = rname[0]
                    except Exception:
                        name_found = None

                    if name_found:
                        vol_name = name_found
                        self._vol_name_cache[vol_id] = name_found

            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(ea_id)))
            self.table.setItem(row, 1, QTableWidgetItem(str(vol_id)))
            self.table.setItem(row, 2, QTableWidgetItem(str(vol_name)))
            self.table.setItem(row, 3, QTableWidgetItem(str(event_id)))
            self.table.setItem(row, 4, QTableWidgetItem(str(status)))
            self.table.setItem(row, 5, QTableWidgetItem(str(date)))

        self.table.resizeColumnsToContents()

        # ensure action buttons reflect selection state (no selection after reload)
        self.btn_set_status.setEnabled(False)
        self.btn_delete.setEnabled(False)

    def apply_filter(self):
        ev_filter = self.input_filter_event.text().strip()
        vol_filter = self.input_filter_vol.text().strip()
        # simple client-side filter: hide rows not matching
        for r in range(self.table.rowCount()):
            row_ev = self.table.item(r, 3).text() if self.table.item(r, 3) else ""
            row_vol = self.table.item(r, 1).text() if self.table.item(r, 1) else ""
            show = True
            if ev_filter and ev_filter not in row_ev:
                show = False
            if vol_filter and vol_filter not in row_vol:
                show = False
            self.table.setRowHidden(r, not show)

    def clear_filter(self):
        self.input_filter_event.clear()
        self.input_filter_vol.clear()
        for r in range(self.table.rowCount()):
            self.table.setRowHidden(r, False)

    def on_row_selected(self):
        # enable actions when a row is selected
        sel = self.table.selectedItems()
        has = bool(sel)
        self.btn_set_status.setEnabled(has)
        self.btn_delete.setEnabled(has)

    def _get_selected_ea_id(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        return self.table.item(sel[0].row(), 0).text()

    def set_selected_status(self):
        ea_id = self._get_selected_ea_id()
        if not ea_id:
            QMessageBox.information(self, "Select", "Please select an attendance row.")
            return
        new_status = self.cmb_status.currentText()
        try:
            if hasattr(self.db, "update_attendance"):
                # adapter expects ea_id and fields
                self.db.update_attendance(ea_id, attendance_status=new_status)
            else:
                cur = self.db.get_cursor()
                cur.execute("UPDATE event_attendance SET attendance_status = :1 WHERE ea_id = :2", (new_status, ea_id))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self, "Updated", f"Status set to {new_status}.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not set status: {e}")

    def _set_status_for_selected(self, status_value):
        # kept for compatibility if other code calls it
        ea_id = self._get_selected_ea_id()
        if not ea_id:
            QMessageBox.information(self, "Select", "Please select an attendance row.")
            return
        try:
            if hasattr(self.db, "update_attendance"):
                self.db.update_attendance(ea_id, attendance_status=status_value)
            else:
                cur = self.db.get_cursor()
                cur.execute("UPDATE event_attendance SET attendance_status = :1 WHERE ea_id = :2", (status_value, ea_id))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self, "Updated", f"Status set to {status_value}.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not update status: {e}")

    def delete_selected(self):
        ea_id = self._get_selected_ea_id()
        if not ea_id:
            QMessageBox.information(self, "Select", "Please select an attendance row.")
            return
        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete attendance {ea_id}?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return
        try:
            if hasattr(self.db, "delete_event_attendance"):
                self.db.delete_event_attendance(ea_id)
            elif hasattr(self.db, "delete_attendance"):
                self.db.delete_attendance(ea_id)
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM event_attendance WHERE ea_id = :1", (ea_id,))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self, "Deleted", f"Attendance {ea_id} removed.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not delete attendance: {e}")
