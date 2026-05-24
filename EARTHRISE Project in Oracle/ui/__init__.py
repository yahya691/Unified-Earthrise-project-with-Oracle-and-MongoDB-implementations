# Make all UI pages available for import from ui package

from .dashboard_page import DashboardPage
from .projects_page import ProjectsPage
from .volunteers_page import VolunteersPage
from .events_page import EventsPage
from .attendance_page import AttendancePage
from .resources_page import ResourcesPage
from .organizations_page import OrganizationsPage

# Now you can do:
# from ui import ProjectsPage
# instead of: from ui.projects_page import ProjectsPage
