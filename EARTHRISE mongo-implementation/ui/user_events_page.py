# ui/user_events_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox, QHBoxLayout
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt
from database.db_oracle import OracleDB

class UserEventsPage(QWidget):
    def __init__(self, volunteer_id):
        super().__init__()
        self.db = OracleDB(); self.db.connect()
        self.volunteer_id = volunteer_id

        self.show_my = False  # False => available events; True => my events

        self.setObjectName("userEventsPage")
        layout = QVBoxLayout()
        layout.setContentsMargins(16,16,16,16)
        layout.setSpacing(14)

        # TITLE - BIGGER AND BOLDER
        self.title = QLabel("📅 Available Events")
        self.title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setProperty("class", "pageTitle")
        self.title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(self.title)

        # Button layout - better spacing
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        self.btn_refresh = QPushButton("🔄 Refresh")
        self.btn_refresh.setMinimumHeight(46)
        self.btn_refresh.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_refresh.setCursor(Qt.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.load_events)
        
        self.btn_toggle = QPushButton("👁️ Show My Events")
        self.btn_toggle.setMinimumHeight(46)
        self.btn_toggle.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_toggle.setCursor(Qt.PointingHandCursor)
        self.btn_toggle.clicked.connect(self.toggle_view)

        # 🔥 NEW — Leave Event button (minimal)
        self.btn_leave_event = QPushButton("🚪 Leave Event")
        self.btn_leave_event.setMinimumHeight(46)
        self.btn_leave_event.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_leave_event.setCursor(Qt.PointingHandCursor)
        self.btn_leave_event.clicked.connect(self.leave_selected_event)
        # start disabled (we enable when viewing "My Events")
        self.btn_leave_event.setEnabled(False)
        
        btn_layout.addWidget(self.btn_refresh)
        btn_layout.addWidget(self.btn_toggle)
        btn_layout.addWidget(self.btn_leave_event)
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Event ID", "Name", "Project ID", "Location", "Date"])
        layout.addWidget(self.table)

        self.btn_register = QPushButton("📝 Register for Selected Event")
        self.btn_register.setFixedHeight(50)
        self.btn_register.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_register.setCursor(Qt.PointingHandCursor)
        self.btn_register.clicked.connect(self.register_selected)
        layout.addWidget(self.btn_register)

        self.setLayout(layout)
        self.load_events()

    def toggle_view(self):
        self.show_my = not self.show_my
        if self.show_my:
            self.btn_toggle.setText("Show Available Events")
            self.title.setText("My Events")
            self.btn_register.setEnabled(False)
            self.btn_leave_event.setEnabled(True)
        else:
            self.btn_toggle.setText("Show My Events")
            self.title.setText("Available Events")
            self.btn_register.setEnabled(True)
            self.btn_leave_event.setEnabled(False)
        self.load_events()

    def load_events(self):
        try:
            all_events = self.db.list_events()
            my_event_rows = self.db.get_user_events(self.volunteer_id)  # expected [[event_id], ...]
            my_event_ids = set([r[0] for r in my_event_rows])

            if self.show_my:
                rows = [e for e in all_events if e[0] in my_event_ids]
            else:
                rows = [e for e in all_events if e[0] not in my_event_ids]

            self.table.setRowCount(len(rows))
            for i, e in enumerate(rows):
                for j, val in enumerate(e[:5]):
                    self.table.setItem(i, j, QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading events: {e}")

    def register_selected(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.warning(self, "Selection Error", "Select an event to register.")
            return

        row = items[0].row()
        event_id = self.table.item(row, 0).text()
        event_name = self.table.item(row, 1).text()
        project_id = self.table.item(row, 2).text()
        location = self.table.item(row, 3).text()
        date = self.table.item(row, 4).text()

        msg = (f"Do you want to register for this event?\n\n"
               f"Event ID: {event_id}\n"
               f"Name: {event_name}\n"
               f"Project: {project_id}\n"
               f"Location: {location}\n"
               f"Date: {date}\n")
        reply = QMessageBox.question(self, "Confirm Registration", msg, QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        # duplicate check using adapter DB handle
        exists = self.db.db.event_attendance.find_one({"volunteer_id": self.volunteer_id, "event_id": event_id})
        if exists:
            QMessageBox.warning(self, "Already Registered", "You have already registered for this event.")
            self.show_my = True
            self.btn_toggle.setText("Show Available Events")
            self.title.setText("My Events")
            self.btn_register.setEnabled(False)
            self.btn_leave_event.setEnabled(True)
            self.load_events()
            return

        new_id = self.db.add_event_attendance(self.volunteer_id, event_id, "PENDING")
        if new_id:
            QMessageBox.information(self, "Registered", f"Registered for event {event_id}.")
            self.show_my = True
            self.btn_toggle.setText("Show Available Events")
            self.title.setText("My Events")
            self.btn_register.setEnabled(False)
            self.btn_leave_event.setEnabled(True)
            self.load_events()
        else:
            QMessageBox.warning(self, "Error", "Could not register for the event.")

    # 🔥 NEW — Leave selected event (minimal)
    def leave_selected_event(self):
        items = self.table.selectedItems()
        if not items:
            QMessageBox.warning(self, "Selection Error", "Select an event to leave.")
            return

        row = items[0].row()
        event_id = self.table.item(row, 0).text()

        if not event_id:
            QMessageBox.warning(self, "Error", "Selected event id is empty.")
            return

        vol_id = getattr(self, "volunteer_id", None)
        if not vol_id:
            QMessageBox.warning(self, "Error", "Volunteer identity missing.")
            return

        # find attendance doc
        a = self.db.db.event_attendance.find_one({"volunteer_id": vol_id, "event_id": event_id})
        if not a:
            QMessageBox.information(self, "Not Found", "You are not registered for this event.")
            return

        att_id = a.get("_id")
        reply = QMessageBox.question(self, "Confirm", f"Leave event {event_id} (attendance {att_id})?", QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        self.db.delete_attendance(att_id)
        QMessageBox.information(self, "Left", f"You have left event {event_id}.")
        # ensure we are in My Events view after leaving
        self.show_my = True
        self.btn_toggle.setText("Show Available Events")
        self.title.setText("My Events")
        self.btn_register.setEnabled(False)
        self.btn_leave_event.setEnabled(True)
        self.load_events()
