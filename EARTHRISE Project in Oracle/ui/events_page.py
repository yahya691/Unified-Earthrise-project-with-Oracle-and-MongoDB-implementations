# ui/events_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView, QDateEdit, QTextEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import QDate, Qt
from database.db_oracle import OracleDB
import datetime
import re

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")  # matches YYYY-MM-DD (may be part of a datetime)


def _safe_str(v):
    if v is None:
        return ""
    if isinstance(v, (datetime.date, datetime.datetime)):
        return v.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v, datetime.datetime) else v.strftime("%Y-%m-%d")
    return str(v)


def _detect_fields_from_row(row):
    """
    Heuristic mapping of a DB row (list/tuple) to event fields:
      event_id, project_id, name, location, date
    Uses simple patterns:
      - event_id starting with 'E' or 'EV' or numeric-looking + prefix
      - project_id starting with 'P'
      - date strings matching YYYY-MM-DD (optionally with time)
      - location is usually a place name (no leading P/E)
      - name is the remaining string
    Returns a dict with keys: event_id, project_id, name, location, date
    """
    event_id = ""
    project_id = ""
    name = ""
    location = ""
    date = ""

    # flatten and stringify values
    vals = [_safe_str(x).strip() for x in row]

    # first pass: capture id-like and date-like
    leftovers = []
    for v in vals:
        if not v:
            continue
        # event id heuristic
        if (not event_id) and re.match(r"^(E|EV)\w*", v, re.IGNORECASE):
            event_id = v
            continue
        # project id heuristic
        if (not project_id) and re.match(r"^(P)\w*", v, re.IGNORECASE):
            project_id = v
            continue
        # date heuristic
        if (not date) and DATE_RE.search(v):
            # use first YYYY-MM-DD found
            m = DATE_RE.search(v)
            date = v if v else ""
            continue
        # otherwise keep as leftover for name/location
        leftovers.append(v)

    # second pass: try to split leftovers into name and location
    if leftovers:
        if len(leftovers) == 1:
            # ambiguous: set as name
            name = leftovers[0]
        elif len(leftovers) >= 2:
            # Heuristic: if one of them looks like a short place (contains 'Park', 'Hall', 'Center', etc.) treat as location
            loc_keywords = ("park", "hall", "river", "auditorium", "center", "centre", "garden", "stadium", "school", "college", "street", "market")
            # prefer longer string as name
            sorted_by_len = sorted(leftovers, key=lambda s: len(s), reverse=True)
            # try to find a location-like string
            found_loc = None
            for candidate in leftovers:
                low = candidate.lower()
                if any(k in low for k in loc_keywords):
                    found_loc = candidate
                    break
            if found_loc:
                # assign found_loc to location and longest leftover to name
                location = found_loc
                # choose the longest leftover as name if it's not the location
                for cand in sorted_by_len:
                    if cand != found_loc:
                        name = cand
                        break
            else:
                # fallback: first leftover -> name, second -> location
                name = leftovers[0]
                location = leftovers[1]

    # final fallback: if event_id missing but a leftover looks like E### inside values, search again
    if not event_id:
        for v in vals:
            if re.search(r"\bE\d+\b", v):
                event_id = re.search(r"\bE\d+\b", v).group(0)
                break

    return {
        "event_id": event_id,
        "project_id": project_id,
        "name": name,
        "location": location,
        "date": date
    }


class EventsPage(QWidget):
    def __init__(self, volunteer_mode=False, volunteer_id=None):
        """
        volunteer_mode: when True this page behaves like the volunteer events view otherwise admin events.
        volunteer_id: used in volunteer_mode to show user's attendance.
        """
        super().__init__()

        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        self.conn = getattr(self.db, "conn", None)
        self.volunteer_mode = volunteer_mode
        self.volunteer_id = volunteer_id

        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout()
        title = QLabel("Events")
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
        # top buttons
        top_row = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        top_row.addWidget(self.btn_refresh)

        # --- Join / Leave: only shown/connected in volunteer_mode ---
        if self.volunteer_mode:
            self.btn_join = QPushButton("Join Selected Event")
            self.btn_leave = QPushButton("Leave Selected Event")
            top_row.addWidget(self.btn_join)
            top_row.addWidget(self.btn_leave)
        else:
            # for admin mode ensure attributes exist but are None
            self.btn_join = None
            self.btn_leave = None

        top_row.addStretch()
        layout.addLayout(top_row)

        # form row (simple)
        form_row = QHBoxLayout()
        self.input_eid = QLineEdit()
        self.input_eid.setPlaceholderText("Event ID (auto if blank)")
        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Event Name")
        self.input_proj = QLineEdit()
        self.input_proj.setPlaceholderText("Project ID")
        self.input_loc = QLineEdit()
        self.input_loc.setPlaceholderText("Location")
        self.input_date = QDateEdit()
        self.input_date.setCalendarPopup(True)
        self.input_date.setDisplayFormat("yyyy-MM-dd")
        self.input_date.setDate(QDate.currentDate())

        form_row.addWidget(self.input_eid)
        form_row.addWidget(self.input_name)
        form_row.addWidget(self.input_proj)
        form_row.addWidget(self.input_loc)
        form_row.addWidget(self.input_date)
        layout.addLayout(form_row)

        # action buttons
        btns = QHBoxLayout()
        self.btn_add = QPushButton("➕ Add Event")
        self.btn_update = QPushButton("✏️ Update Event")
        self.btn_delete = QPushButton("🗑️ Delete Event")
        self.btn_clear = QPushButton("🧹 Clear Form")
        btns.addWidget(self.btn_add)
        btns.addWidget(self.btn_update)
        btns.addWidget(self.btn_delete)
        btns.addWidget(self.btn_clear)
        btns.addStretch()
        layout.addLayout(btns)

        # events table - columns: #, Event ID, Project ID, Name, Location, Date
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["#", "Event ID", "Project ID", "Name", "Location", "Date"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.table)

        # connect signals (only connect join/leave if they exist)
        self.btn_refresh.clicked.connect(self.load_data)
        self.btn_add.clicked.connect(self.add_event_clicked)
        self.btn_update.clicked.connect(self.update_event_clicked)
        self.btn_delete.clicked.connect(self.delete_event_clicked)
        self.btn_clear.clicked.connect(self.clear_form)
        if self.volunteer_mode:
            self.btn_join.clicked.connect(self.join_selected_event)
            self.btn_leave.clicked.connect(self.leave_selected_event)
        self.table.itemSelectionChanged.connect(self.on_row_selected)

        self.setLayout(layout)

    def clear_form(self):
        self.input_eid.clear()
        self.input_name.clear()
        self.input_proj.clear()
        self.input_loc.clear()
        self.input_date.setDate(QDate.currentDate())
        self.table.clearSelection()

    def on_row_selected(self):
        sel = self.table.selectedItems()
        if not sel:
            return
        row = sel[0].row()
        # read table order: [#, Event ID, Project ID, Name, Location, Date]
        evt_id = self.table.item(row, 1).text()
        proj_id = self.table.item(row, 2).text()
        name = self.table.item(row, 3).text()
        loc = self.table.item(row, 4).text()
        date_str = self.table.item(row, 5).text()
        # fill form
        self.input_eid.setText(evt_id)
        self.input_proj.setText(proj_id)
        self.input_name.setText(name)
        self.input_loc.setText(loc)
        # set date if possible
        try:
            if date_str:
                # parse YYYY-MM-DD possibly with time
                m = DATE_RE.search(date_str)
                if m:
                    d = QDate.fromString(m.group(0), "yyyy-MM-dd")
                    if d.isValid():
                        self.input_date.setDate(d)
        except Exception:
            pass

    def load_data(self):
        """Load events into the table using heuristics to map columns correctly."""
        rows = []
        try:
            if hasattr(self.db, "list_events"):
                rows = self.db.list_events() or []
            else:
                cur = self.db.get_cursor()
                cur.execute("SELECT event_id, project_id, event_name, event_date, location FROM events ORDER BY event_id")
                rows = [list(r) for r in cur.fetchall()]
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not load events: {e}")
            return

        # Clear table
        self.table.setRowCount(0)

        # For each row returned, robustly detect fields
        for i, r in enumerate(rows):
            # Ensure r is a sequence
            row_vals = list(r)
            detected = _detect_fields_from_row(row_vals)

            evt_id = detected.get("event_id") or ""
            proj_id = detected.get("project_id") or ""
            name = detected.get("name") or ""
            loc = detected.get("location") or ""
            date = detected.get("date") or ""

            # Insert into table in stable column order
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.table.setItem(row, 1, QTableWidgetItem(evt_id))
            self.table.setItem(row, 2, QTableWidgetItem(proj_id))
            self.table.setItem(row, 3, QTableWidgetItem(name))
            self.table.setItem(row, 4, QTableWidgetItem(loc))
            self.table.setItem(row, 5, QTableWidgetItem(date))

        self.table.resizeColumnsToContents()

    # ----------------- CRUD handlers (simple wrappers) -----------------
    def add_event_clicked(self):
        name = self.input_name.text().strip()
        proj = self.input_proj.text().strip()
        loc = self.input_loc.text().strip()
        date_s = self.input_date.date().toString("yyyy-MM-dd")

        if not name or not proj:
            QMessageBox.warning(self, "Validation", "Event Name and Project ID are required.")
            return

        try:
            if hasattr(self.db, "add_event"):
                new_id = self.db.add_event(proj, name, loc, date_s)
            else:
                cur = self.db.get_cursor()
                # fallback: generate id then insert
                cur.execute("SELECT event_id FROM events ORDER BY event_id")
                rows = cur.fetchall()
                if rows:
                    last = rows[-1][0]
                    try:
                        new_num = int(str(last).lstrip("E").lstrip("0")) + 1
                    except Exception:
                        new_num = len(rows) + 1
                    new_id = f"E{new_num:02d}"
                else:
                    new_id = "E01"
                cur.execute(
                    "INSERT INTO events (event_id, project_id, event_name, event_date, location, status) "
                    "VALUES (:1, :2, :3, TO_DATE(:4,'YYYY-MM-DD'), :5, :6)",
                    (new_id, proj, name, date_s, loc, "SCHEDULED")
                )
                try:
                    self.db.commit()
                except Exception:
                    pass

            QMessageBox.information(self, "Added", f"Event added (ID: {new_id}).")
            self.clear_form()
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not add event: {e}")

    def update_event_clicked(self):
        evt_id = self.input_eid.text().strip()
        if not evt_id:
            QMessageBox.warning(self, "Select", "Select an event to update.")
            return
        name = self.input_name.text().strip()
        proj = self.input_proj.text().strip()
        loc = self.input_loc.text().strip()
        date_s = self.input_date.date().toString("yyyy-MM-dd")

        if not name or not proj:
            QMessageBox.warning(self, "Validation", "Event Name and Project ID are required.")
            return

        try:
            params = {"event_name": name, "project_id": proj, "location": loc, "event_date": date_s}
            if hasattr(self.db, "update_event"):
                # adapt adapter to expect event_date conversion if needed
                self.db.update_event(evt_id, event_name=name, project_id=proj, location=loc, event_date=date_s)
            else:
                cur = self.db.get_cursor()
                cur.execute("""
                    UPDATE events SET event_name=:1, project_id=:2, event_date=TO_DATE(:3,'YYYY-MM-DD'), location=:4 WHERE event_id=:5
                """, (name, proj, date_s, loc, evt_id))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self, "Updated", f"Event {evt_id} updated.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not update event: {e}")

    def delete_event_clicked(self):
        sel = self.table.selectedItems()
        if not sel:
            QMessageBox.warning(self, "Select", "Select an event to delete.")
            return
        evt_id = self.table.item(sel[0].row(), 1).text()
        confirm = QMessageBox.question(self, "Confirm Delete", f"Delete event {evt_id}?", QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return
        try:
            if hasattr(self.db, "delete_event"):
                self.db.delete_event(evt_id)
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM events WHERE event_id=:1", (evt_id,))
                try:
                    self.db.commit()
                except Exception:
                    pass
            QMessageBox.information(self, "Deleted", f"Event {evt_id} removed.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not delete event: {e}")

    # ----------------- Join / Leave (volunteer actions) -----------------
    def get_selected_event_id(self):
        sel = self.table.selectedItems()
        if not sel:
            return None
        return self.table.item(sel[0].row(), 1).text()

    def join_selected_event(self):
        # Only allow in volunteer_mode
        if not self.volunteer_mode or not self.volunteer_id:
            QMessageBox.information(self, "Not Allowed", "You cannot join events from this screen.")
            return

        event_id = self.get_selected_event_id()
        if not event_id:
            QMessageBox.information(self, "Select", "Please select an event to join.")
            return

        try:
            # Prefer adapter add_event_attendance if available
            if hasattr(self.db, "add_event_attendance"):
                res = self.db.add_event_attendance(self.volunteer_id, event_id, status="PENDING")
                if res is None:
                    QMessageBox.information(self, "Info", "Already registered for this event.")
                else:
                    QMessageBox.information(self, "Registered", "Successfully registered.")
            else:
                cur = self.db.get_cursor()
                # fallback: create attendance id and insert
                cur.execute("SELECT ea_id FROM event_attendance ORDER BY ea_id")
                rows = cur.fetchall()
                if rows:
                    last = rows[-1][0]
                    try:
                        new_num = int(str(last).lstrip("EA").lstrip("0")) + 1
                    except Exception:
                        new_num = len(rows) + 1
                    new_id = f"EA{new_num:02d}"
                else:
                    new_id = "EA01"
                cur.execute(
                    "INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES (:1,:2,:3,:4,SYSDATE)",
                    (new_id, self.volunteer_id, event_id, "PENDING")
                )
                try:
                    self.db.commit()
                except Exception:
                    pass
                QMessageBox.information(self, "Registered", f"Successfully registered for event {event_id}.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not register for event: {e}")

    def leave_selected_event(self):
        # Only allow in volunteer_mode
        if not self.volunteer_mode or not self.volunteer_id:
            QMessageBox.information(self, "Not Allowed", "You cannot leave events from this screen.")
            return

        event_id = self.get_selected_event_id()
        if not event_id:
            QMessageBox.information(self, "Select", "Please select an event to leave.")
            return

        try:
            # Prefer adapter helpers if available
            if hasattr(self.db, "list_event_attendance"):
                attendance_rows = self.db.list_event_attendance() or []
                ea_to_delete = None
                for a in attendance_rows:
                    # attempt to find matching volunteer+event pair
                    row = [ _safe_str(x) for x in a ]
                    if len(row) >= 3 and str(self.volunteer_id) in row and str(event_id) in row:
                        ea_to_delete = row[0]
                        break
                    if len(row) >= 3 and row[1] == str(self.volunteer_id) and row[2] == str(event_id):
                        ea_to_delete = row[0]
                        break
                if ea_to_delete:
                    if hasattr(self.db, "delete_event_attendance"):
                        self.db.delete_event_attendance(ea_to_delete)
                    else:
                        cur = self.db.get_cursor()
                        cur.execute("DELETE FROM event_attendance WHERE ea_id=:1", (ea_to_delete,))
                        try:
                            self.db.commit()
                        except Exception:
                            pass
                    QMessageBox.information(self, "Left", "You have left the event.")
                else:
                    QMessageBox.information(self, "Not Found", "No registration found for this event.")
            else:
                cur = self.db.get_cursor()
                cur.execute("DELETE FROM event_attendance WHERE volunteer_id=:1 AND event_id=:2", (self.volunteer_id, event_id))
                try:
                    self.db.commit()
                except Exception:
                    pass
                QMessageBox.information(self, "Left", "You have left the event.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not leave event: {e}")
