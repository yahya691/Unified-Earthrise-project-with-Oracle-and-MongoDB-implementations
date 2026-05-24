from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017")
db = client["earthrise"]

# CLEAR OLD DATA
db.volunteers.delete_many({})
db.organizations.delete_many({})
db.projects.delete_many({})
db.events.delete_many({})
db.resources.delete_many({})
db.volunteer_project.delete_many({})
db.event_attendance.delete_many({})

# 1) VOLUNTEERS
volunteers = [
    {"_id": "V01", "full_name": "Ayesha Khan", "email": "ayesha@example.com", "phone": "0300-1112223", "password": "pass123", "status": "ACTIVE"},
    {"_id": "V02", "full_name": "Hamza Ali", "email": "hamza@example.com", "phone": "0315-4445566", "password": "pass123", "status": "ACTIVE"},
    {"_id": "V03", "full_name": "Fatima Raza", "email": "fatima@example.com", "phone": "0333-7778899", "password": "pass123", "status": "ACTIVE"},
]
db.volunteers.insert_many(volunteers)

# 2) ORGANIZATIONS
orgs = [
    {"_id": "O01", "org_name": "Earth Awareness Foundation", "org_contact": "111-123-4567"},
    {"_id": "O02", "org_name": "Green Planet Society", "org_contact": "222-555-8888"},
]
db.organizations.insert_many(orgs)

# 3) PROJECTS
projects = [
    {"_id": "P01", "project_name": "Beach Cleanup Initiative", "start_date": "2025-02-01", "end_date": "2025-02-05", "org_id": "O01", "description": "Cleaning waste from Karachi beaches."},
    {"_id": "P02", "project_name": "Tree Plantation Drive", "start_date": "2025-03-10", "end_date": "2025-03-20", "org_id": "O02", "description": "Planting 2000 trees in public areas."},
]
db.projects.insert_many(projects)

# 4) EVENTS
events = [
    {"_id": "E01", "project_id": "P01", "event_name": "Beach Cleanup Day 1", "location": "Clifton Beach", "event_date": "2025-02-01"},
    {"_id": "E02", "project_id": "P01", "event_name": "Beach Cleanup Day 2", "location": "Clifton Beach", "event_date": "2025-02-02"},
    {"_id": "E03", "project_id": "P02", "event_name": "Tree Plantation Opening Day", "location": "Safari Park", "event_date": "2025-03-10"},
]
db.events.insert_many(events)

# 5) RESOURCES
resources = [
    {"_id": "R01", "project_id": "P01", "resource_name": "Trash Bags", "quantity": 150, "description": "Biodegradable bags"},
    {"_id": "R02", "project_id": "P01", "resource_name": "Gloves", "quantity": 200, "description": "Heavy-duty gloves"},
    {"_id": "R03", "project_id": "P02", "resource_name": "Shovels", "quantity": 50, "description": "Used for planting"},
]
db.resources.insert_many(resources)

# 6) VOLUNTEER-PROJECT ASSIGNMENTS
vol_proj = [
    {"_id": "VP01", "volunteer_id": "V01", "project_id": "P01", "role": "Team Lead"},
    {"_id": "VP02", "volunteer_id": "V02", "project_id": "P01", "role": "Member"},
    {"_id": "VP03", "volunteer_id": "V03", "project_id": "P02", "role": "Member"},
]
db.volunteer_project.insert_many(vol_proj)

# 7) ATTENDANCE
attendance = [
    {"_id": "EA01", "volunteer_id": "V01", "event_id": "E01", "attendance_status": "PRESENT", "attendance_date": "2025-02-01"},
    {"_id": "EA02", "volunteer_id": "V02", "event_id": "E01", "attendance_status": "ABSENT", "attendance_date": "2025-02-01"},
    {"_id": "EA03", "volunteer_id": "V03", "event_id": "E03", "attendance_status": "PENDING", "attendance_date": "2025-03-10"},
]
db.event_attendance.insert_many(attendance)

print("🌍 EarthRise database seeded successfully!")
