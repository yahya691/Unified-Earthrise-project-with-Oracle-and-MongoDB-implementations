# ui/__init__.py
# Make all UI pages available for import from ui package

from .dashboard_page import DashboardPage
from .projects_page import ProjectsPage
from .volunteers_page import VolunteersPage
from .events_page import EventsPage
from .attendance_page import AttendancePage
from .resources_page import ResourcesPage
from .organizations_page import OrganizationsPage

# user pages
from .user_projects_page import UserProjectsPage
from .user_events_page import UserEventsPage
from .user_profile_page import UserProfilePage
from .signup_page import SignupPage
