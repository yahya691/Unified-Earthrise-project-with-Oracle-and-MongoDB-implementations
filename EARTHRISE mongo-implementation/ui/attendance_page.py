# ui/attendance_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QComboBox, QPushButton, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QMessageBox, QDateEdit
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QDate
from database.db_oracle import OracleDB  # your app expects class OracleDB (mongo adapter is named OracleDB)

import traceback

class AttendancePage(QWidget):
    def __init__(self):
        super().__init__()

        # keep same behavior: create adapter and connect
        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            # connection errors handled later when calling DB methods
            pass

        # track selected attendance id
        self.selected_attendance_id = None

        self.setObjectName("attendancePage")

        layout = QVBoxLayout()
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("✅ Attendance Management")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("class", "pageTitle")
        title.setStyleSheet("color: #0066B3; margin-bottom: 6px;")
        layout.addWidget(title)

        # Form: Volunteer, Event, Status, Date
        form_layout = QHBoxLayout()
        form_layout.setSpacing(10)

        vol_label = QLabel("👤 Volunteer:")
        vol_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        vol_label.setStyleSheet("color: #333333;")
        self.cmb_volunteer = QComboBox()
        self.cmb_volunteer.addItem("Select Volunteer", "")
        self.cmb_volunteer.setMinimumHeight(42)
        self.cmb_volunteer.setFont(QFont("Segoe UI", 11))

        event_label = QLabel("📅 Event:")
        event_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        event_label.setStyleSheet("color: #333333;")
        self.cmb_event = QComboBox()
        self.cmb_event.addItem("Select Event", "")
        self.cmb_event.setMinimumHeight(42)
        self.cmb_event.setFont(QFont("Segoe UI", 11))

        status_label = QLabel("📊 Status:")
        status_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        status_label.setStyleSheet("color: #333333;")
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["PENDING", "PRESENT", "ABSENT"])
        self.cmb_status.setMinimumHeight(42)
        self.cmb_status.setFont(QFont("Segoe UI", 11))

        # Date selector (new)
        date_label = QLabel("🗓️ Date:")
        date_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        date_label.setStyleSheet("color: #333333;")
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumHeight(42)
        self.date_edit.setFont(QFont("Segoe UI", 11))

        form_layout.addWidget(vol_label)
        form_layout.addWidget(self.cmb_volunteer)
        form_layout.addWidget(event_label)
        form_layout.addWidget(self.cmb_event)
        form_layout.addWidget(status_label)
        form_layout.addWidget(self.cmb_status)
        form_layout.addWidget(date_label)
        form_layout.addWidget(self.date_edit)
        layout.addLayout(form_layout)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)

        self.btn_add = QPushButton("➕ Mark Attendance")
        self.btn_add.setMinimumHeight(48)
        self.btn_add.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_add.setCursor(Qt.PointingHandCursor)
        self.btn_add.clicked.connect(self.mark_attendance)

        self.btn_update = QPushButton("✏️ Update")
        self.btn_update.setMinimumHeight(48)
        self.btn_update.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_update.setCursor(Qt.PointingHandCursor)
        self.btn_update.clicked.connect(self.update_attendance)

        self.btn_delete = QPushButton("🗑️ Delete")
        self.btn_delete.setMinimumHeight(48)
        self.btn_delete.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_delete.setCursor(Qt.PointingHandCursor)
        self.btn_delete.setObjectName("danger")
        self.btn_delete.clicked.connect(self.delete_attendance)

        self.btn_load = QPushButton("🔄 Refresh")
        self.btn_load.setMinimumHeight(48)
        self.btn_load.setFont(QFont("Segoe UI", 12, QFont.Bold))
        self.btn_load.setCursor(Qt.PointingHandCursor)
        self.btn_load.clicked.connect(self.load_attendance_table)

        btn_layout.addWidget(self.btn_add)
        btn_layout.addWidget(self.btn_update)
        btn_layout.addWidget(self.btn_delete)
        btn_layout.addWidget(self.btn_load)
        layout.addLayout(btn_layout)

        # Table
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Attendance ID", "Volunteer ID", "Event ID", "Status", "Date"])
        self.table.itemSelectionChanged.connect(self.on_row_selected)
        layout.addWidget(self.table)

        self.setLayout(layout)

        # initial loads
        self.load_volunteers()
        self.load_events()
        self.load_attendance_table()

    # ---------------------------
    # Loading helpers
    # ---------------------------
    def load_volunteers(self):
        try:
            rows = self.db.list_volunteers()
            self.cmb_volunteer.clear()
            self.cmb_volunteer.addItem("Select Volunteer", "")
            for r in rows:
                # r is [id, name, ...]
                vid = r[0]
                name = r[1] if len(r) > 1 else ""
                self.cmb_volunteer.addItem(f"{vid} - {name}", vid)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading volunteers: {e}")

    def load_events(self):
        try:
            rows = self.db.list_events()
            self.cmb_event.clear()
            self.cmb_event.addItem("Select Event", "")
            for r in rows:
                eid = r[0]
                name = r[1] if len(r) > 1 else ""
                self.cmb_event.addItem(f"{eid} - {name}", eid)
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Error loading events: {e}")

    def load_attendance_table(self):
        try:
            rows = self.db.list_event_attendance()
            self.table.setRowCount(len(rows))
            for i, r in enumerate(rows):
                # r expected: [id, volunteer_id, event_id, attendance_status, attendance_date]
                for j, val in enumerate(r):
                    self.table.setItem(i, j, QTableWidgetItem(str(val) if val is not None else ""))
            self.table.resizeColumnsToContents()
        except Exception as e:
            QMessageBox.critical(self, "Load Error", f"Error loading attendance: {e}\n\n{traceback.format_exc()}")

    # ---------------------------
    # Selection handling
    # ---------------------------
    def on_row_selected(self):
        items = self.table.selectedItems()
        if not items:
            self.selected_attendance_id = None
            return

        row = items[0].row()
        self.selected_attendance_id = self.table.item(row, 0).text() if self.table.item(row, 0) else None

        vol = self.table.item(row, 1).text() if self.table.item(row, 1) else ""
        ev = self.table.item(row, 2).text() if self.table.item(row, 2) else ""
        status = self.table.item(row, 3).text() if self.table.item(row, 3) else ""
        date_text = self.table.item(row, 4).text() if self.table.item(row, 4) else ""

        # set combo selections by data (the .addItem used volunteer id as userData)
        idx_v = self.cmb_volunteer.findData(vol)
        if idx_v >= 0:
            self.cmb_volunteer.setCurrentIndex(idx_v)

        idx_e = self.cmb_event.findData(ev)
        if idx_e >= 0:
            self.cmb_event.setCurrentIndex(idx_e)

        idx_s = self.cmb_status.findText(status)
        if idx_s >= 0:
            self.cmb_status.setCurrentIndex(idx_s)

        # set date (try parsing YYYY-MM-DD)
        try:
            if date_text:
                qd = QDate.fromString(date_text.split(" ")[0], "yyyy-MM-dd")
                if qd.isValid():
                    self.date_edit.setDate(qd)
                else:
                    self.date_edit.setDate(QDate.currentDate())
            else:
                self.date_edit.setDate(QDate.currentDate())
        except Exception:
            self.date_edit.setDate(QDate.currentDate())

    # ---------------------------
    # CRUD operations
    # ---------------------------
    def mark_attendance(self):
        volunteer_id = self.cmb_volunteer.currentData()
        event_id = self.cmb_event.currentData()
        status = self.cmb_status.currentText()
        date_str = self.date_edit.date().toString("yyyy-MM-dd")

        if not volunteer_id:
            QMessageBox.warning(self, "Input Error", "Please select a volunteer.")
            return
        if not event_id:
            QMessageBox.warning(self, "Input Error", "Please select an event.")
            return

        try:
            # Try calling add_event_attendance with date (some adapters may accept date)
            try:
                new_id = self.db.add_event_attendance(volunteer_id, event_id, status, date_str)
            except TypeError:
                # adapter didn't accept date arg — call without date, then update the date field
                new_id = self.db.add_event_attendance(volunteer_id, event_id, status)
                # set date via update_attendance (adapter supports update_attendance(att_id, **fields))
                try:
                    self.db.update_attendance(new_id, attendance_date=date_str)
                except Exception:
                    # ignore if update fails, but still proceed
                    pass

            QMessageBox.information(self, "Success", f"Attendance '{new_id}' marked.")
            self.load_attendance_table()
        except Exception as e:
            QMessageBox.critical(self, "Insert Error", f"Could not mark attendance: {e}\n\n{traceback.format_exc()}")

    def update_attendance(self):
        att_id = getattr(self, "selected_attendance_id", None)
        if not att_id:
            QMessageBox.warning(self, "Input Error", "Select an attendance record to update.")
            return

        status = self.cmb_status.currentText()
        date_str = self.date_edit.date().toString("yyyy-MM-dd")

        try:
            ok = self.db.update_attendance(att_id, attendance_status=status, attendance_date=date_str)
            if ok:
                QMessageBox.information(self, "Updated", "Attendance updated.")
                self.load_attendance_table()
            else:
                QMessageBox.warning(self, "Not Updated", "No attendance record updated.")
        except Exception as e:
            QMessageBox.critical(self, "Update Error", f"Could not update attendance: {e}\n\n{traceback.format_exc()}")

    def delete_attendance(self):
        att_id = getattr(self, "selected_attendance_id", None)
        if not att_id:
            QMessageBox.warning(self, "Input Error", "Select an attendance record to delete.")
            return

        reply = QMessageBox.question(self, "Confirm Delete",
                                     f"Delete attendance '{att_id}'?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        try:
            self.db.delete_attendance(att_id)
            QMessageBox.information(self, "Deleted", "Attendance deleted.")
            self.load_attendance_table()
        except Exception as e:
            QMessageBox.critical(self, "Delete Error", f"Could not delete attendance: {e}\n\n{traceback.format_exc()}")
