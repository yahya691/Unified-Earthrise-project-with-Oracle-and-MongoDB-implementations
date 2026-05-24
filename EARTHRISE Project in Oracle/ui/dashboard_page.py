# ui/dashboard_page.py
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QSizePolicy, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# Matplotlib imports are optional — guard them so the module can still be imported
# even if Matplotlib or the Qt backend isn't available.
try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    _MATPLOTLIB_AVAILABLE = True
except Exception:
    FigureCanvas = None
    Figure = None
    _MATPLOTLIB_AVAILABLE = False

import traceback


if _MATPLOTLIB_AVAILABLE:
    class SimpleChartCanvas(FigureCanvas):
        def __init__(self, width=5, height=3, dpi=100):
            self.fig = Figure(figsize=(width, height), dpi=dpi)
            super().__init__(self.fig)
            self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            # keep tight layout off here so Matplotlib sizing matches container nicely
            try:
                self.fig.tight_layout()
            except Exception:
                pass
else:
    # Fallback placeholder widget so the page still renders when matplotlib is missing.
    from PyQt5.QtWidgets import QLabel
    class SimpleChartCanvas(QLabel):
        def __init__(self, width=5, height=3, dpi=100):
            super().__init__("Chart\n(unavailable)")
            self.setAlignment(Qt.AlignCenter)
            self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        def draw(self):
            # placeholder no-op
            pass


class DashboardPage(QWidget):
    def __init__(self, db=None):
        super().__init__()
        self.db = db
        try:
            self._setup_ui()
        except Exception:
            # catch and display import/setup errors so module import doesn't fail silently
            traceback.print_exc()
            # still try to set minimal UI to avoid breaking imports which expect the class
            try:
                self._setup_minimal_ui()
            except Exception:
                pass

        try:
            # load data in a safe way — callers can override if needed
            self.load_data()
        except Exception:
            traceback.print_exc()

    def _setup_minimal_ui(self):
        """A tiny fallback UI in case the normal setup fails."""
        layout = QVBoxLayout()
        label = QLabel("Dashboard (partial UI due to import error)")
        label.setFont(QFont("Segoe UI", 20, QFont.Bold))
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)
        self.setLayout(layout)

    def _setup_ui(self):
        self.setObjectName("dashboardPage")
        self.setStyleSheet("""
            QWidget#dashboardPage { background: #eef9fc; } 
            QLabel#dashTitle { color: #0b63a6; }
            QWidget.statBox {
                background: rgba(255,255,255,0.85);
                border: 1px solid rgba(11,99,166,0.08);
                border-radius: 10px;
            }
            QLabel.statTitle { color: #2f6f9f; }
            QLabel.statValue { color: #0b63a6; font-weight: 700; }
            QPushButton#refreshBtn {
                background-color: #0b63a6;
                color: white;
                border-radius: 14px;
                padding: 10px 18px;
                font-weight: 700;
            }
            QPushButton#refreshBtn:hover { background-color: #0e74c0; }
        """)

        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(20, 10, 20, 20)
        root_layout.setSpacing(18)

        # Title
        title = QLabel("Dashboard \uD83C\uDF0D")
        title.setObjectName("dashTitle")
        title.setFont(QFont("Segoe UI", 40, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        # small top padding frame to match screenshot feel
        top_frame = QFrame()
        top_frame_layout = QVBoxLayout()
        top_frame_layout.setContentsMargins(0, 8, 0, 0)
        top_frame_layout.addWidget(title)
        top_frame.setLayout(top_frame_layout)
        root_layout.addWidget(top_frame)

        # Stats row - centered with fixed-width rounded boxes
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(26)
        stats_layout.addStretch()

        self.lbl_total_volunteers = self._make_stat_box("Total Volunteers", "0")
        self.lbl_total_projects = self._make_stat_box("Total Projects", "0")
        self.lbl_total_events = self._make_stat_box("Total Events", "0")
        self.lbl_total_assignments = self._make_stat_box("Total Assignments", "0")

        stats_layout.addWidget(self.lbl_total_volunteers)
        stats_layout.addWidget(self.lbl_total_projects)
        stats_layout.addWidget(self.lbl_total_events)
        stats_layout.addWidget(self.lbl_total_assignments)

        stats_layout.addStretch()
        root_layout.addLayout(stats_layout)

        # Charts row: left pie (40%), right bar (60%)
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(18)

        # Left: pie
        left_frame = QFrame()
        left_frame.setStyleSheet("background: transparent;")
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(10, 10, 10, 10)
        lbl_pie_title = QLabel("Volunteer Status")
        lbl_pie_title.setFont(QFont("Segoe UI", 12))
        lbl_pie_title.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(lbl_pie_title)

        self.pie_canvas = SimpleChartCanvas(width=4.5, height=4.5, dpi=100)
        # add a little white card background to mirror screenshot
        pie_card = QFrame()
        pie_card.setStyleSheet("""
            background: white;
            border-radius: 6px;
            border: 1px solid rgba(11,99,166,0.06);
        """)
        pie_card_layout = QVBoxLayout()
        pie_card_layout.setContentsMargins(18, 18, 18, 18)
        pie_card_layout.addWidget(self.pie_canvas)
        pie_card.setLayout(pie_card_layout)

        left_layout.addWidget(pie_card)
        left_frame.setLayout(left_layout)
        charts_layout.addWidget(left_frame, 40)

        # Right: bar chart
        right_frame = QFrame()
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(10, 10, 10, 10)
        lbl_bar_title = QLabel("Events per Project")
        lbl_bar_title.setFont(QFont("Segoe UI", 12))
        lbl_bar_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(lbl_bar_title)

        bar_card = QFrame()
        bar_card.setStyleSheet("""
            background: white;
            border-radius: 6px;
            border: 1px solid rgba(11,99,166,0.06);
        """)
        bar_card_layout = QVBoxLayout()
        bar_card_layout.setContentsMargins(18, 18, 18, 18)

        self.bar_canvas = SimpleChartCanvas(width=9, height=4.5, dpi=100)
        bar_card_layout.addWidget(self.bar_canvas)
        bar_card.setLayout(bar_card_layout)

        right_layout.addWidget(bar_card)
        right_frame.setLayout(right_layout)
        charts_layout.addWidget(right_frame, 60)

        root_layout.addLayout(charts_layout)

        # Bottom-right refresh button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        refresh_btn = QPushButton("\u21bb  Refresh")
        refresh_btn.setObjectName("refreshBtn")
        refresh_btn.setFixedSize(120, 48)
        refresh_btn.clicked.connect(self.load_data)
        btn_row.addWidget(refresh_btn)
        root_layout.addLayout(btn_row)

        self.setLayout(root_layout)

    def _make_stat_box(self, title_text, value_text):
        w = QFrame()
        w.setObjectName("statBox")
        w.setStyleSheet("QWidget#statBox { background: #eaf6fb; border-radius: 10px; padding: 10px; }")
        layout = QVBoxLayout()
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(6)

        title = QLabel(title_text)
        title.setObjectName("statTitle")
        title.setProperty("class", "statTitle")
        title.setFont(QFont("Segoe UI", 10))
        title.setStyleSheet("color: #2f6f9f;")

        value = QLabel(value_text)
        value.setObjectName("statValue")
        value.setFont(QFont("Segoe UI", 14, QFont.Bold))
        value.setStyleSheet("color: #0b63a6;")

        layout.addWidget(title)
        layout.addWidget(value)
        w.setLayout(layout)

        # make them equally sized and visually same as screenshot
        w.setFixedWidth(260)
        w.setFixedHeight(72)

        # attach pointer for updates
        w.value_label = value
        return w

    # --------------------------
    # DATA LOADING & DRAWING
    # --------------------------
    def load_data(self):
        cur = None
        try:
            total_vols = total_projects = total_events = total_assignments = None

            if self.db:
                try:
                    if hasattr(self.db, "count_volunteers"):
                        total_vols = self.db.count_volunteers()
                except Exception:
                    total_vols = None
                try:
                    if hasattr(self.db, "count_projects"):
                        total_projects = self.db.count_projects()
                except Exception:
                    total_projects = None
                try:
                    if hasattr(self.db, "count_events"):
                        total_events = self.db.count_events()
                except Exception:
                    total_events = None
                try:
                    if hasattr(self.db, "count_assignments"):
                        total_assignments = self.db.count_assignments()
                except Exception:
                    total_assignments = None

                try:
                    cur = self.db.get_cursor()
                except Exception:
                    cur = None

            if cur is not None:
                if total_vols is None:
                    try:
                        cur.execute("SELECT COUNT(1) FROM volunteers")
                        total_vols = cur.fetchone()[0]
                    except Exception:
                        total_vols = 0
                if total_projects is None:
                    try:
                        cur.execute("SELECT COUNT(1) FROM projects")
                        total_projects = cur.fetchone()[0]
                    except Exception:
                        total_projects = 0
                if total_events is None:
                    try:
                        cur.execute("SELECT COUNT(1) FROM events")
                        total_events = cur.fetchone()[0]
                    except Exception:
                        total_events = 0
                if total_assignments is None:
                    try:
                        cur.execute("SELECT COUNT(1) FROM volunteer_project")
                        total_assignments = cur.fetchone()[0]
                    except Exception:
                        total_assignments = 0
            else:
                total_vols = 0 if total_vols is None else total_vols
                total_projects = 0 if total_projects is None else total_projects
                total_events = 0 if total_events is None else total_events
                total_assignments = 0 if total_assignments is None else total_assignments

            # update UI
            try:
                self.lbl_total_volunteers.value_label.setText(str(total_vols))
                self.lbl_total_projects.value_label.setText(str(total_projects))
                self.lbl_total_events.value_label.setText(str(total_events))
                self.lbl_total_assignments.value_label.setText(str(total_assignments))
            except Exception:
                pass

            # pie chart: volunteer statuses
            status_labels = []
            status_values = []
            if cur is not None:
                try:
                    cur.execute("SELECT status, COUNT(1) FROM volunteers GROUP BY status")
                    rows = cur.fetchall()
                    for r in rows:
                        status_labels.append(str(r[0] if r[0] is not None else "UNKNOWN"))
                        status_values.append(int(r[1] if r[1] is not None else 0))
                except Exception:
                    try:
                        cur.execute("SELECT COUNT(1) FROM volunteers WHERE status='ACTIVE'")
                        active = cur.fetchone()[0]
                        cur.execute("SELECT COUNT(1) FROM volunteers WHERE status!='ACTIVE' OR status IS NULL")
                        inactive = cur.fetchone()[0]
                        status_labels = ["Active", "Inactive"]
                        status_values = [active, inactive]
                    except Exception:
                        status_labels = ["Active", "Inactive"]
                        status_values = [0, 0]
            else:
                status_labels = []
                status_values = []

            self._draw_pie(status_labels, status_values)

            # bar chart: events per project
            project_labels = []
            event_counts = []
            if cur is not None:
                try:
                    cur.execute("""
                        SELECT p.project_name, COUNT(e.event_id) as cnt
                        FROM projects p
                        LEFT JOIN events e ON p.project_id = e.project_id
                        GROUP BY p.project_name
                        ORDER BY p.project_name
                    """)
                    rows = cur.fetchall()
                    for r in rows:
                        project_labels.append(str(r[0] if r[0] is not None else "Unnamed"))
                        event_counts.append(int(r[1] if r[1] is not None else 0))
                except Exception:
                    project_labels = []
                    event_counts = []
            else:
                project_labels = []
                event_counts = []

            self._draw_bar(project_labels, event_counts)

        finally:
            try:
                if cur:
                    cur.close()
            except Exception:
                pass

    def _draw_pie(self, labels, values):
        # If matplotlib not available, show placeholder text on the canvas label
        if not _MATPLOTLIB_AVAILABLE:
            try:
                if labels and sum(values) > 0:
                    self.pie_canvas.setText("Pie chart\n(unsupported in this env)")
                else:
                    self.pie_canvas.setText("No volunteer data")
            except Exception:
                pass
            return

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
        if not _MATPLOTLIB_AVAILABLE:
            try:
                if not labels:
                    self.bar_canvas.setText("No events data")
                else:
                    self.bar_canvas.setText("Bar chart\n(unsupported in this env)")
            except Exception:
                pass
            return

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
        ax.set_title("")
        # show numbers above bars
        top_margin = max(1, max(values)) * 0.08
        for idx, v in enumerate(values):
            ax.text(idx, v + top_margin, str(v), ha="center", va="bottom", fontsize=9)
        # add thin border like screenshot
        for spine in ax.spines.values():
            spine.set_edgecolor("#222")
            spine.set_linewidth(0.8)
        self.bar_canvas.draw()
