# ui/dashboard_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QSizePolicy, QFrame, QPushButton
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt, QTimer
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import traceback

class SimpleChartCanvas(FigureCanvas):
    def __init__(self, width=5, height=3, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        super().__init__(self.fig)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        try:
            self.fig.tight_layout()
        except Exception:
            pass

class DashboardPage(QWidget):
    """
    Dashboard page styled to match the provided screenshot:
    - centered small title
    - four stat boxes in a single row (with faint inner horizontal bars)
    - two large charts below
    Data logic unchanged — still reads counts and chart data from adapter/db.
    """
    def __init__(self, adapter=None):
        super().__init__()
        self.adapter = adapter
        self.db = None
        if adapter is not None and hasattr(adapter, "db"):
            self.db = adapter.db
        elif adapter is not None:
            self.db = adapter

        self.setObjectName("dashboardPage")
        self._setup_ui()

        # Slight delay so UI paints before heavy DB ops
        QTimer.singleShot(60, self.load_data)

    def _setup_ui(self):
        # Style tuned to match your screenshot (subtle rounded stat boxes with inner bars)
        self.setStyleSheet("""
            QWidget#dashboardPage { background: #eef8fb; }
            QLabel#dashTitle {
                color: #0b63a6;
                font-size: 30px;
            }

            /* stat container box */
            QFrame.statBox {
                background: transparent;
                border-radius: 12px;
                padding: 6px;
            }

            /* inner white rounded box */
            QFrame.statInner {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(255,255,255,0.95), stop:1 rgba(250,250,250,0.95));
                border-radius: 10px;
                border: 1px solid rgba(11,99,166,0.05);
                padding: 10px;
            }

            QLabel.statLabel { color: #2f6f9f; font-size: 12px; }
            QLabel.statValue { color: #0b63a6; font-weight: 800; font-size: 18px; }

            /* faint inner horizontal bars inside the inner area */
            QWidget.statBars {
                background: transparent;
            }
            QWidget.statBars > QFrame.bar {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 rgba(11,99,166,0.06), stop:1 rgba(11,99,166,0.02));
                height: 8px;
                border-radius: 6px;
            }

            QPushButton#refreshBtn {
                background-color: #0b63a6;
                color: white;
                border-radius: 14px;
                padding: 10px 18px;
                font-weight: 700;
            }
            QPushButton#refreshBtn:hover { background-color: #0e74c0; }
        """)

        root = QVBoxLayout()
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(18)

        # Small centered title (like screenshot)
        title = QLabel("Dashboard \uD83C\uDF0D")
        title.setObjectName("dashTitle")
        title.setFont(QFont("Segoe UI", 30, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        # Stats row — centered with spacing like screenshot
        stats_row = QHBoxLayout()
        stats_row.setSpacing(26)
        stats_row.setAlignment(Qt.AlignTop | Qt.AlignHCenter)

        self.stat_vols = self._make_stat_box("Total Volunteers", "0")
        self.stat_projects = self._make_stat_box("Total Projects", "0")
        self.stat_events = self._make_stat_box("Total Events", "0")
        self.stat_assign = self._make_stat_box("Total Assignments", "0")

        stats_row.addWidget(self.stat_vols)
        stats_row.addWidget(self.stat_projects)
        stats_row.addWidget(self.stat_events)
        stats_row.addWidget(self.stat_assign)

        root.addLayout(stats_row)

        # Charts row (two big cards side by side)
        charts = QHBoxLayout()
        charts.setSpacing(18)

        # Left chart: pie
        left_card = QFrame()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(6, 6, 6, 6)
        lbl_left = QLabel("Volunteer Status")
        lbl_left.setFont(QFont("Segoe UI", 12))
        lbl_left.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(lbl_left)
        self.pie_canvas = SimpleChartCanvas(width=4.5, height=4.5, dpi=100)
        pie_card = QFrame()
        pie_card.setStyleSheet("background:white; border-radius:8px;")
        pie_card_layout = QVBoxLayout()
        pie_card_layout.setContentsMargins(18,18,18,18)
        pie_card_layout.addWidget(self.pie_canvas)
        pie_card.setLayout(pie_card_layout)
        left_layout.addWidget(pie_card)
        left_card.setLayout(left_layout)
        charts.addWidget(left_card, 1)

        # Right chart: bars
        right_card = QFrame()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(6, 6, 6, 6)
        lbl_right = QLabel("Events per Project")
        lbl_right.setFont(QFont("Segoe UI", 12))
        lbl_right.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(lbl_right)
        self.bar_canvas = SimpleChartCanvas(width=8, height=4.5, dpi=100)
        bar_card = QFrame()
        bar_card.setStyleSheet("background:white; border-radius:8px;")
        bar_card_layout = QVBoxLayout()
        bar_card_layout.setContentsMargins(18,18,18,18)
        bar_card_layout.addWidget(self.bar_canvas)
        bar_card.setLayout(bar_card_layout)
        right_layout.addWidget(bar_card)
        right_card.setLayout(right_layout)
        charts.addWidget(right_card, 1)

        root.addLayout(charts)

        # Refresh button bottom-right (like screenshot)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        refresh = QPushButton("\u21bb  Refresh")
        refresh.setObjectName("refreshBtn")
        refresh.setFixedSize(120, 48)
        refresh.clicked.connect(self.load_data)
        btn_row.addWidget(refresh)
        root.addLayout(btn_row)

        self.setLayout(root)

    def _make_stat_box(self, label_text, value_text):
        # Outer container (transparent) with fixed width to match spacing
        outer = QFrame()
        outer.setObjectName("statBox")
        outer.setProperty("class", "statBox")
        outer.setFixedWidth(260)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        label = QLabel(label_text)
        label.setProperty("class", "statLabel")
        label.setFont(QFont("Segoe UI", 10))
        label.setAlignment(Qt.AlignLeft)

        inner = QFrame()
        inner.setProperty("class", "statInner")
        inner_layout = QVBoxLayout()
        inner_layout.setContentsMargins(12, 8, 12, 8)
        inner_layout.setSpacing(8)

        # numeric value row
        val = QLabel(value_text)
        val.setProperty("class", "statValue")
        val.setFont(QFont("Segoe UI", 18, QFont.Bold))
        val.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        # faint horizontal bars (two thin lines to represent the light bars in screenshot)
        bars_widget = QWidget()
        bars_widget.setProperty("class", "statBars")
        bars_layout = QVBoxLayout()
        bars_layout.setContentsMargins(0, 0, 0, 0)
        bars_layout.setSpacing(6)

        bar1 = QFrame()
        bar1.setProperty("class", "bar")
        bar1.setFixedHeight(8)
        bar2 = QFrame()
        bar2.setProperty("class", "bar")
        bar2.setFixedHeight(8)

        bars_layout.addWidget(bar1)
        bars_layout.addWidget(bar2)
        bars_widget.setLayout(bars_layout)

        inner_layout.addWidget(val)
        inner_layout.addWidget(bars_widget)
        inner.setLayout(inner_layout)

        layout.addWidget(label)
        layout.addWidget(inner)
        outer.setLayout(layout)

        # attach reference to update numeric value
        outer.value_label = val
        return outer

    def load_data(self):
        # Read counts and chart data from db/adapter — same logic as before
        db = self.db
        if db is None:
            try:
                if self.adapter and hasattr(self.adapter, "db"):
                    db = self.adapter.db
            except Exception:
                db = None

        try:
            vols = projects = events = assignments = 0

            if db is not None:
                try:
                    if hasattr(db, "volunteers"):
                        vols = db.volunteers.count_documents({}) if hasattr(db.volunteers, "count_documents") else db.volunteers.count()
                    if hasattr(db, "projects"):
                        projects = db.projects.count_documents({}) if hasattr(db.projects, "count_documents") else db.projects.count()
                    if hasattr(db, "events"):
                        events = db.events.count_documents({}) if hasattr(db.events, "count_documents") else db.events.count()
                    if hasattr(db, "volunteer_project"):
                        assignments = db.volunteer_project.count_documents({}) if hasattr(db.volunteer_project, "count_documents") else db.volunteer_project.count()
                except Exception:
                    try:
                        if hasattr(self.adapter, "list_volunteers"):
                            vols = len(self.adapter.list_volunteers() or [])
                        if hasattr(self.adapter, "list_projects"):
                            projects = len(self.adapter.list_projects() or [])
                        if hasattr(self.adapter, "list_events"):
                            events = len(self.adapter.list_events() or [])
                        if hasattr(self.adapter, "list_volunteer_project"):
                            assignments = len(self.adapter.list_volunteer_project() or [])
                    except Exception:
                        pass

            # set stat numbers
            try:
                self.stat_vols.value_label.setText(str(vols))
                self.stat_projects.value_label.setText(str(projects))
                self.stat_events.value_label.setText(str(events))
                self.stat_assign.value_label.setText(str(assignments))
            except Exception:
                pass

            # PIE: volunteer status
            status_labels = []
            status_values = []
            try:
                if db is not None and hasattr(db, "volunteers"):
                    pipeline = [
                        {"$group": {"_id": {"$ifNull": ["$status", "UNKNOWN"]}, "count": {"$sum": 1}}},
                        {"$sort": {"count": -1}}
                    ]
                    rows = list(db.volunteers.aggregate(pipeline))
                    status_labels = [str(r["_1"] if "_1" in r else r["_id"]) for r in rows] if False else [str(r["_id"]) for r in rows]
                    status_values = [int(r["count"]) for r in rows]
                else:
                    rows = self.adapter.list_volunteers() if self.adapter and hasattr(self.adapter, "list_volunteers") else []
                    active = sum(1 for r in rows if (isinstance(r, (list, tuple)) and len(r) > 4 and str(r[4]).upper() == "ACTIVE") or (isinstance(r, dict) and r.get("status","").upper()=="ACTIVE"))
                    other = len(rows) - active
                    status_labels = ["ACTIVE", "OTHER"]
                    status_values = [active, other]
            except Exception:
                status_labels, status_values = [], []

            self._draw_pie(status_labels, status_values)

            # BAR: events per project
            project_labels = []
            event_counts = []
            try:
                if db is not None and hasattr(db, "events"):
                    proj_count = {}
                    for e in db.events.find():
                        pid = e.get("project_id") or e.get("project") or ""
                        proj_count[pid] = proj_count.get(pid, 0) + 1
                    for pid, cnt in proj_count.items():
                        pname = pid
                        try:
                            if db is not None and hasattr(db, "projects"):
                                p = db.projects.find_one({"_id": pid}) or {}
                                pname = p.get("project_name", pname)
                        except Exception:
                            pass
                        project_labels.append(str(pname))
                        event_counts.append(int(cnt))
                else:
                    events_rows = self.adapter.list_events() if self.adapter and hasattr(self.adapter, "list_events") else []
                    proj_count = {}
                    for e in events_rows:
                        pid = ""
                        if isinstance(e, (list, tuple)) and len(e) > 2:
                            pid = e[2]
                        elif isinstance(e, dict):
                            pid = e.get("project_id", "")
                        proj_count[pid] = proj_count.get(pid, 0) + 1
                    for pid, cnt in proj_count.items():
                        pname = pid
                        try:
                            if hasattr(self.adapter, "find_project_by_id"):
                                p = self.adapter.find_project_by_id(pid) or {}
                                pname = p.get("project_name", pname)
                        except Exception:
                            pass
                        project_labels.append(str(pname))
                        event_counts.append(int(cnt))
            except Exception:
                project_labels, event_counts = [], []

            self._draw_bar(project_labels, event_counts)

        except Exception:
            traceback.print_exc()

    def _draw_pie(self, labels, values):
        ax = self.pie_canvas.fig.subplots()
        ax.clear()
        if not labels or sum(values) == 0:
            ax.text(0.5, 0.5, "No volunteer data", ha="center", va="center", fontsize=12)
            self.pie_canvas.draw()
            return
        explode = [0.03] * len(labels)
        wedges, texts, autotexts = ax.pie(values, labels=labels, autopct="%1.0f%%", startangle=90, explode=explode)
        for a in autotexts:
            a.set_color("white")
            a.set_fontsize(10)
        ax.axis("equal")
        self.pie_canvas.draw()

    def _draw_bar(self, labels, values):
        ax = self.bar_canvas.fig.subplots()
        ax.clear()
        if not labels:
            ax.text(0.5, 0.5, "No events data", ha="center", va="center", fontsize=12)
            self.bar_canvas.draw()
            return
        x = list(range(len(labels)))
        ax.bar(x, values, align="center", color="#0b63a6")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=10)
        ax.set_ylabel("Number of Events")
        top_margin = max(0.1, max(values) * 0.06) if values else 0.1
        for idx, v in enumerate(values):
            ax.text(idx, v + top_margin, str(v), ha="center", va="bottom", fontsize=9)
        ax.set_xlim(-0.5, max(0.5, len(labels) - 0.5))
        self.bar_canvas.draw()
