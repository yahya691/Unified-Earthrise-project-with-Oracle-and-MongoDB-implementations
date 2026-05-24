# ui/user_events_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QTableWidget, QTableWidgetItem, QPushButton,
    QVBoxLayout, QHBoxLayout, QHeaderView, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import datetime

from database.db_oracle import OracleDB


def _safe_str(val):
    """
    Convert DB values into a safe string for QTableWidgetItem.
    - datetime objects are formatted as ISO date/time
    - None becomes empty string
    - other types are str()
    """
    if val is None:
        return ""
    if isinstance(val, datetime.datetime):
        return val.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(val, datetime.date):
        return val.strftime("%Y-%m-%d")
    if isinstance(val, datetime.time):
        return val.strftime("%H:%M:%S")
    return str(val)


class UserEventsPage(QWidget):
    """
    Shows available events on the left and the volunteer's events on the right.
    Allows the volunteer to register (join) for an event and to leave/cancel a registration.
    """

    def __init__(self, volunteer_id):
        super().__init__()
        self.volunteer_id = volunteer_id
        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        self.setObjectName("contentFrame")
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        title = QLabel("Events")
        title.setObjectName("pageTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setStyleSheet("color: #0066B3;")
        main_layout.addWidget(title)
        title.setStyleSheet("""
            color: #0066B3;
            font-family: "Segoe UI";
            font-size: 30px;
            font-weight: 700;
        """)

        # top row: Refresh, Join, Leave (Leave applies to My Events)
        top_row = QHBoxLayout()
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.setObjectName("actionBtn")
        self.btn_refresh.clicked.connect(self.load_data)
        top_row.addWidget(self.btn_refresh)

        self.btn_join = QPushButton("Join Selected Event")
        self.btn_join.setObjectName("primary")
        self.btn_join.clicked.connect(self.join_selected_event)
        top_row.addWidget(self.btn_join)

        self.btn_leave = QPushButton("Leave Selected Event")
        # leave is an action, keep it as actionBtn (or change to delete/danger if you prefer)
        self.btn_leave.setObjectName("actionBtn")
        self.btn_leave.clicked.connect(self.leave_selected_event)
        top_row.addWidget(self.btn_leave)

        top_row.addStretch()
        main_layout.addLayout(top_row)

        tables_row = QHBoxLayout()

        # Available events table
        self.tbl_available = QTableWidget(0, 5)
        self.tbl_available.setObjectName("availableTable")
        self.tbl_available.setHorizontalHeaderLabels(["Event ID", "Name", "Project ID", "Location", "Date"])
        self.tbl_available.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl_available.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_available.setSelectionMode(QTableWidget.SingleSelection)
        self.tbl_available.setEditTriggers(QTableWidget.NoEditTriggers)
        tables_row.addWidget(self.tbl_available, 3)

        # My events table
        self.tbl_my = QTableWidget(0, 4)
        self.tbl_my.setObjectName("myTable")
        self.tbl_my.setHorizontalHeaderLabels(["Attendance ID", "Event ID", "Event Name", "Status"])
        self.tbl_my.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tbl_my.setSelectionBehavior(QTableWidget.SelectRows)
        self.tbl_my.setSelectionMode(QTableWidget.SingleSelection)
        self.tbl_my.setEditTriggers(QTableWidget.NoEditTriggers)
        tables_row.addWidget(self.tbl_my, 2)

        main_layout.addLayout(tables_row)
        self.setLayout(main_layout)

    def load_data(self):
        """Load available events and the volunteer's registered events."""
        try:
            # ensure DB connected
            if not getattr(self.db, "conn", None):
                self.db.connect()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Unable to connect to database: {e}")
            return

        # Load all events
        try:
            events = self.db.list_events() or []
        except Exception as e:
            QMessageBox.critical(self, "DB Error", f"Could not load events: {e}")
            events = []

        # Fill available events table
        self.tbl_available.setRowCount(0)
        for e in events:
            # adapter returns [event_id, event_name, project_id, location, event_date]
            eid = _safe_str(e[0]) if len(e) > 0 else ""
            name = _safe_str(e[1]) if len(e) > 1 else ""
            pid = _safe_str(e[2]) if len(e) > 2 else ""
            loc = _safe_str(e[3]) if len(e) > 3 else ""
            date = _safe_str(e[4]) if len(e) > 4 else ""
            row = self.tbl_available.rowCount()
            self.tbl_available.insertRow(row)
            self.tbl_available.setItem(row, 0, QTableWidgetItem(eid))
            self.tbl_available.setItem(row, 1, QTableWidgetItem(name))
            self.tbl_available.setItem(row, 2, QTableWidgetItem(pid))
            self.tbl_available.setItem(row, 3, QTableWidgetItem(loc))
            self.tbl_available.setItem(row, 4, QTableWidgetItem(date))

        # Load my events (attendance)
        self.tbl_my.setRowCount(0)
        try:
            attendance = self.db.list_event_attendance() or []
            for a in attendance:
                # a -> [attendance_id, volunteer_id, event_id, attendance_status, attendance_date]
                if len(a) >= 5 and _safe_str(a[1]) == _safe_str(self.volunteer_id):
                    att_id = _safe_str(a[0])
                    event_id = _safe_str(a[2])
                    status = _safe_str(a[3])
                    # find event name by scanning events list we already loaded
                    event_name = ""
                    for ev in events:
                        if len(ev) > 0 and _safe_str(ev[0]) == event_id:
                            event_name = _safe_str(ev[1]) if len(ev) > 1 else ""
                            break
                    row = self.tbl_my.rowCount()
                    self.tbl_my.insertRow(row)
                    self.tbl_my.setItem(row, 0, QTableWidgetItem(att_id))
                    self.tbl_my.setItem(row, 1, QTableWidgetItem(event_id))
                    self.tbl_my.setItem(row, 2, QTableWidgetItem(event_name))
                    self.tbl_my.setItem(row, 3, QTableWidgetItem(status))
        except Exception as e:
            QMessageBox.warning(self, "Warning", f"Could not load event attendance: {e}")

    def join_selected_event(self):
        sel = self.tbl_available.selectedItems()
        if not sel:
            QMessageBox.information(self, "Select Event", "Please select an event to join.")
            return
        event_id = sel[0].text()

        # Check already registered
        try:
            attendance = self.db.list_event_attendance() or []
            already = any((_safe_str(a[1]) == _safe_str(self.volunteer_id) and _safe_str(a[2]) == _safe_str(event_id)) for a in attendance)
            if already:
                QMessageBox.information(self, "Already Registered", "You have already registered for this event.")
                return
        except Exception:
            pass

        confirm = QMessageBox.question(self, "Confirm Join",
                                       f"Do you want to join event {event_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return

        try:
            # Prefer adapter method if available
            if hasattr(self.db, "add_event_attendance"):
                new_id = self.db.add_event_attendance(self.volunteer_id, event_id, status="PENDING")
            else:
                # Fallback to SQL (Oracle) - try to insert into event_attendance table
                cur = self.db.get_cursor()
                # generate a simple attendance id if DB doesn't auto-generate (attempt technique used elsewhere)
                try:
                    cur.execute("SELECT attendance_id FROM event_attendance ORDER BY attendance_id")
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
                except Exception:
                    new_id = None

                cur.execute(
                    "INSERT INTO event_attendance (attendance_id, volunteer_id, event_id, attendance_status, attendance_date) "
                    "VALUES (:1,:2,:3,:4,:5)",
                    (new_id, self.volunteer_id, event_id, "PENDING", None)
                )
                try:
                    self.db.commit()
                except Exception:
                    # some adapters commit differently
                    pass
            QMessageBox.information(self, "Registered", f"Successfully registered for event {event_id}.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not register for event: {e}")

    def leave_selected_event(self):
        sel = self.tbl_my.selectedItems()
        if not sel:
            QMessageBox.information(self, "Select Event", "Please select one of your registered events to leave.")
            return
        attendance_id = sel[0].text()  # attendance ID is first column

        confirm = QMessageBox.question(self, "Confirm Leave",
                                       f"Do you want to leave/cancel attendance {attendance_id}?",
                                       QMessageBox.Yes | QMessageBox.No)
        if confirm != QMessageBox.Yes:
            return

        try:
            # Prefer adapter delete_event_attendance if available, then alias, then update_attendance, then raw delete
            if hasattr(self.db, "delete_event_attendance"):
                self.db.delete_event_attendance(attendance_id)
            elif hasattr(self.db, "delete_attendance"):
                self.db.delete_attendance(attendance_id)
            elif hasattr(self.db, "update_attendance"):
                # mark it cancelled if delete isn't available
                self.db.update_attendance(attendance_id, attendance_status="CANCELLED")
            else:
                # fallback to SQL delete (some adapters may use different column names; this uses ea_id / attendance_id confusion)
                cur = self.db.get_cursor()
                # Try both common column names
                try:
                    cur.execute("DELETE FROM event_attendance WHERE ea_id=:1", (attendance_id,))
                except Exception:
                    cur.execute("DELETE FROM event_attendance WHERE attendance_id=:1", (attendance_id,))
                try:
                    self.db.commit()
                except Exception:
                    pass

            QMessageBox.information(self, "Left", "Successfully cancelled registration.")
            self.load_data()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not cancel attendance: {e}")
