# main_window.py
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QStackedWidget,
    QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame
)
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

# UI PAGES
from ui.login_page import LoginPage
from ui.volunteers_page import VolunteersPage
from ui.projects_page import ProjectsPage
from ui.events_page import EventsPage
from ui.attendance_page import AttendancePage
from ui.organizations_page import OrganizationsPage
from ui.resources_page import ResourcesPage
from ui.volunteer_project_page import VolunteerProjectPage
from ui.user_projects_page import UserProjectsPage
from ui.user_events_page import UserEventsPage
from ui.user_profile_page import UserProfilePage
from ui.dashboard_page import DashboardPage  

from database.db_oracle import OracleDB


class SidebarButton(QPushButton):
    """Simple sidebar button; styling is driven primarily by ui/style.py."""
    def __init__(self, label):
        super().__init__(label)
        self.setObjectName("sidebarBtn")
        self.setFixedHeight(44)
        self.setCursor(Qt.PointingHandCursor)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("🌍 EarthRise Management System")
        self.setGeometry(100, 50, 1300, 750)

        # DB Connection
        self.db = OracleDB()
        try:
            self.db.connect()
        except Exception:
            pass

        # Logged-in user info
        self.current_role = None
        self.current_user_name = None
        self.current_volunteer_id = None

        # pages dictionaries
        self.admin_pages = {}
        self.user_pages = {}
        self.user_registration_page = None

        # Layout structure
        main_layout = QHBoxLayout()
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Sidebar (left)
        self.sidebar = QVBoxLayout()
        self.sidebar.setContentsMargins(10, 10, 10, 10)
        self.sidebar.setSpacing(10)

        self.sidebar_frame = QFrame()
        self.sidebar_frame.setObjectName("sidebar")
        self.sidebar_frame.setLayout(self.sidebar)
        self.sidebar_frame.setFixedWidth(230)

        self.content_frame = QFrame()
        self.content_frame.setObjectName("contentFrame")
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(12, 12, 12, 12)
        content_layout.setSpacing(0)
        self.content_frame.setLayout(content_layout)

        # Pages stack (right side)
        self.pages = QStackedWidget()
        self.pages.setObjectName("pagesStack")

        # Add login page as the starting page
        self.login_page = LoginPage(self.on_login_success)
        self.pages.addWidget(self.login_page)

        # add pages to content frame
        content_layout.addWidget(self.pages)

        # Add sidebar + content frame to main layout
        main_layout.addWidget(self.sidebar_frame)
        main_layout.addWidget(self.content_frame)

        # Sidebar buttons store
        self.sidebar_buttons = {}

        # Build initial sidebar (guest)
        self.setup_sidebar()

    ##################################################
    # LOGIN SUCCESS HANDLER
    ##################################################
    def on_login_success(self, role, name, volunteer_id=None):
        """
        Called by LoginPage or SignupPage after a successful login/registration.
        role: "admin" or "user"
        name: display name (may be None for quick-create)
        volunteer_id: volunteer id string or None (if not registered yet)
        """
        self.current_role = role
        self.current_user_name = name
        self.current_volunteer_id = volunteer_id

        # Setup sidebar and pages for this role
        self.setup_sidebar()
        if role == "admin":
            self.setup_admin_pages()
        else:
            self.setup_user_pages()

    ##################################################
    # SIDEBAR CREATION
    ##################################################
    def setup_sidebar(self):
        # Clear previous sidebar widgets
        for i in reversed(range(self.sidebar.count())):
            w = self.sidebar.itemAt(i).widget()
            if w:
                w.deleteLater()

        # TITLE
        title = QLabel("🌍 EarthRise")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setObjectName("pageTitle")
        self.sidebar.addWidget(title)

        # ROLE LABEL
        role_label = QLabel(f"Role: {self.current_role.upper() if self.current_role else 'GUEST'}")
        role_label.setFont(QFont("Segoe UI", 11))
        role_label.setStyleSheet("margin-left:8px; color: #6b6f77;")
        self.sidebar.addWidget(role_label)

        self.sidebar.addWidget(self.spacer())

        # Dynamic menu
        self.sidebar_buttons.clear()

        if self.current_role == "admin":
            menu_items = {
                "Dashboard": "dashboard",
                "Projects": "projects",
                "Events": "events",
                "Resources": "resources",
                "Volunteers": "volunteers",
                "Organizations": "organizations",
                "Assignments": "volunteer_project",
                "Attendance": "attendance",
            }
        elif self.current_role == "user":
            # If user is not registered yet, show Register button.
            if self.current_volunteer_id is None:
                menu_items = {
                    "Register": "register"
                }
            else:
                menu_items = {
                    "My Projects": "projects",
                    "My Events": "events",
                    "Edit Profile": "profile"
                }
        else:
            menu_items = {}

        for label, key in menu_items.items():
            btn = SidebarButton(label)
            btn.clicked.connect(lambda _, k=key: self.switch_page(k))
            btn.setObjectName("sidebarBtn")
            self.sidebar.addWidget(btn)
            self.sidebar_buttons[key] = btn

        self.sidebar.addWidget(self.spacer())

        # LOGOUT button (only show when logged-in)
        if self.current_role:
            logout_btn = SidebarButton("🚪 Logout")
            logout_btn.setObjectName("logout")
            logout_btn.setStyleSheet("""
                QPushButton#logout {
                    background-color: #b30000; color: white; font-weight: 700; border-radius:8px;
                }
                QPushButton#logout:hover { background-color: #cc0000; }
            """)
            logout_btn.clicked.connect(self.logout)
            self.sidebar.addWidget(logout_btn)

        for w in self.sidebar_frame.findChildren(QPushButton):
            if not w.objectName():
                w.setObjectName("sidebarBtn")

    ##################################################
    # ADMIN PAGES
    ##################################################
    def setup_admin_pages(self):
        self.clear_pages()

        # Create admin pages and store references
        self.admin_pages = {
            "dashboard": DashboardPage(self.db),
            "projects": ProjectsPage(),
            "events": EventsPage(),
            "resources": ResourcesPage(),
            "volunteers": VolunteersPage(self.db),
            "organizations": OrganizationsPage(),
            "volunteer_project": VolunteerProjectPage(),
            "attendance": AttendancePage(),
        }

        for page in self.admin_pages.values():
            self.pages.addWidget(page)

        if "dashboard" in self.admin_pages:
            self.pages.setCurrentWidget(self.admin_pages["dashboard"])
        else:
            self.pages.setCurrentWidget(self.admin_pages.get("volunteers"))

    ##################################################
    # USER PAGES
    ##################################################
    def setup_user_pages(self):
        """
        Create or show user pages. If volunteer not registered yet, show registration page.
        """
        self.clear_pages()

        if self.current_volunteer_id is None:
            self.user_registration_page = VolunteersPage(self.db, volunteer_id=None, is_registration=True)
            try:
                self.user_registration_page.btn_add.clicked.connect(self.complete_registration)
            except Exception:
                pass

            self.pages.addWidget(self.user_registration_page)
            self.pages.setCurrentWidget(self.user_registration_page)
            return

        self.user_pages = {
            "projects": UserProjectsPage(self.current_volunteer_id),
            "events": UserEventsPage(self.current_volunteer_id),
            "profile": UserProfilePage(self.current_volunteer_id),
        }

        for page in self.user_pages.values():
            self.pages.addWidget(page)

        self.pages.setCurrentWidget(self.user_pages["projects"])

    ##################################################
    # SWITCH PAGE (handles both admin and user keys)
    ##################################################
    def switch_page(self, key):
        if key == "register":
            if not self.user_registration_page:
                self.user_registration_page = VolunteersPage(self.db, volunteer_id=None, is_registration=True)
                try:
                    self.user_registration_page.btn_add.clicked.connect(self.complete_registration)
                except Exception:
                    pass
                self.pages.addWidget(self.user_registration_page)
            self.pages.setCurrentWidget(self.user_registration_page)
            return

        # Admin flow
        if self.current_role == "admin":
            if key in self.admin_pages:
                self.pages.setCurrentWidget(self.admin_pages[key])
            else:
                self.setup_admin_pages()
                if key in self.admin_pages:
                    self.pages.setCurrentWidget(self.admin_pages[key])
            return

        # User flow (user registered)
        if self.current_role == "user":
            if not getattr(self, "user_pages", None) or "projects" not in self.user_pages:
                if self.current_volunteer_id is None:
                    self.switch_page("register")
                    return
                self.user_pages = {
                    "projects": UserProjectsPage(self.current_volunteer_id),
                    "events": UserEventsPage(self.current_volunteer_id),
                    "profile": UserProfilePage(self.current_volunteer_id),
                }
                for p in self.user_pages.values():
                    self.pages.addWidget(p)

            if key in self.user_pages:
                self.pages.setCurrentWidget(self.user_pages[key])
            else:
                if key == "projects" and self.current_volunteer_id:
                    up = UserProjectsPage(self.current_volunteer_id)
                    self.user_pages["projects"] = up
                    self.pages.addWidget(up)
                    self.pages.setCurrentWidget(up)
            return

    ##################################################
    # COMPLETE REGISTRATION -> move to user pages
    ##################################################
    def complete_registration(self):

        try:
            vols = self.db.list_volunteers()
            if vols:
                last = vols[-1][0]  # volunteer id column
                self.current_volunteer_id = last
                self.setup_sidebar()
                self.setup_user_pages()
        except Exception as e:
            print("Error completing registration:", e)

    ##################################################
    # LOGOUT
    ##################################################
    def logout(self):
        
        # reset state
        self.current_role = None
        self.current_user_name = None
        self.current_volunteer_id = None
        self.admin_pages = {}
        self.user_pages = {}
        self.user_registration_page = None

        self.clear_pages()

        try:
            self.login_page = LoginPage(self.on_login_success)
        except Exception as e:
            print("Failed to create LoginPage on logout:", e)
            raise

        self.pages.addWidget(self.login_page)
        self.pages.setCurrentWidget(self.login_page)

        # Rebuild sidebar (shows guest info)
        self.setup_sidebar()


    ##################################################
    # UTIL: clear stacked widget pages
    ##################################################
    def clear_pages(self):
        for i in range(self.pages.count() - 1, -1, -1):
            w = self.pages.widget(i)
            self.pages.removeWidget(w)
            try:
                w.deleteLater()
            except Exception:
                pass

    def spacer(self):
        s = QLabel("")
        s.setMaximumHeight(20)
        return s


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
