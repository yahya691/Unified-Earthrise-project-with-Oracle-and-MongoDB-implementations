# db_mongo.py
import os
from pymongo import MongoClient


class OracleDB:

    def __init__(self):
        self.uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
        self.db_name = os.environ.get("MONGO_DB", "earthrise")
        self.client = None
        self.db = None

    def connect(self):
        self.client = MongoClient(self.uri)
        self.db = self.client[self.db_name]

    ###########################################################################
    # VOLUNTEERS
    ###########################################################################
    def list_volunteers(self):
        volunteers = []
        for v in self.db.volunteers.find():
            volunteers.append([
                v.get("_id"),
                v.get("full_name"),
                v.get("email"),
                v.get("phone"),
                v.get("password"),
                v.get("status")
            ])
        volunteers.sort(key=lambda x: x[0])
        return volunteers

    def add_volunteer(self, full_name, email, phone, password, status="ACTIVE"):
        existing = list(self.db.volunteers.find().sort("_id", 1))
        if existing:
            last_id = existing[-1]["_id"]
            try:
                new_num = int(last_id[1:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"V{new_num:02d}"
        else:
            new_id = "V01"

        doc = {
            "_id": new_id,
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "password": password,
            "status": status
        }
        self.db.volunteers.insert_one(doc)
        return new_id

    def update_volunteer(self, volunteer_id, **fields):
        if not fields:
            return False
        self.db.volunteers.update_one({"_id": volunteer_id}, {"$set": fields})
        return True

    def delete_volunteer(self, volunteer_id):
        self.db.volunteers.delete_one({"_id": volunteer_id})
        self.db.volunteer_project.delete_many({"volunteer_id": volunteer_id})
        self.db.event_attendance.delete_many({"volunteer_id": volunteer_id})
        return True

    def authenticate_user(self, email, password):
        """Case-insensitive email match."""
        v = self.db.volunteers.find_one({"email": email, "password": password})
        if not v:
            return None
        return {
            "volunteer_id": v.get("_id"),
            "full_name": v.get("full_name"),
            "status": v.get("status")
        }

    def get_volunteer(self, volunteer_id):
        v = self.db.volunteers.find_one({"_id": volunteer_id})
        if not v:
            return None
        return {
            "_id": v.get("_id"),
            "full_name": v.get("full_name"),
            "email": v.get("email"),
            "phone": v.get("phone"),
            "password": v.get("password"),
            "status": v.get("status")
        }

    ###########################################################################
    # ORGANIZATIONS
    ###########################################################################
    def list_organizations(self):
        data = []
        for o in self.db.organizations.find():
            data.append([
                o.get("_id"),
                o.get("org_name"),
                o.get("org_email"),
                o.get("org_phone")
            ])
        return data

    def add_organization(self, name, email=None, phone=None):
        existing = list(self.db.organizations.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[1:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"O{new_num:02d}"
        else:
            new_id = "O01"

        doc = {"_id": new_id, "org_name": name, "org_email": email, "org_phone": phone}
        self.db.organizations.insert_one(doc)
        return new_id

    def update_organization(self, org_id, name=None, email=None, phone=None):
        fields = {}
        if name is not None:
            fields["org_name"] = name
        if email is not None:
            fields["org_email"] = email
        if phone is not None:
            fields["org_phone"] = phone
        if fields:
            self.db.organizations.update_one({"_id": org_id}, {"$set": fields})
            return True
        return False

    def delete_organization(self, org_id):
        self.db.organizations.delete_one({"_id": org_id})
        return True

    ###########################################################################
    # PROJECTS
    ###########################################################################
    def list_projects(self):
        data = []
        for p in self.db.projects.find():
            data.append([
                p.get("_id"),
                p.get("project_name"),
                p.get("description"),
                p.get("org_id"),
                p.get("start_date"),
                p.get("end_date")
            ])
        return data

    def add_project(self, name, desc, org_id, start, end):
        existing = list(self.db.projects.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[1:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"P{new_num:02d}"
        else:
            new_id = "P01"

        doc = {
            "_id": new_id,
            "project_name": name,
            "description": desc,
            "org_id": org_id,
            "start_date": start,
            "end_date": end
        }
        self.db.projects.insert_one(doc)
        return new_id

    def update_project(self, project_id, **fields):
        if not fields:
            return False
        self.db.projects.update_one({"_id": project_id}, {"$set": fields})
        return True

    def delete_project(self, project_id):
        self.db.projects.delete_one({"_id": project_id})
        self.db.events.delete_many({"project_id": project_id})
        self.db.resources.delete_many({"project_id": project_id})
        self.db.volunteer_project.delete_many({"project_id": project_id})
        return True

    def find_project_by_id(self, project_id):
        p = self.db.projects.find_one({"_id": project_id})
        if not p:
            return None
        return {
            "_id": p.get("_id"),
            "project_name": p.get("project_name"),
            "description": p.get("description"),
            "org_id": p.get("org_id"),
            "start_date": p.get("start_date"),
            "end_date": p.get("end_date")
        }

    ###########################################################################
    # EVENTS
    ###########################################################################
    def list_events(self):
        data = []
        for e in self.db.events.find():
            data.append([
                e.get("_id"),
                e.get("event_name"),
                e.get("project_id"),
                e.get("location"),
                e.get("event_date"),
                e.get("status", "") 
            ])
        return data

    def add_event(self, project_id, name, location, date):
        existing = list(self.db.events.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[1:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"E{new_num:02d}"
        else:
            new_id = "E01"

        doc = {
            "_id": new_id,
            "project_id": project_id,
            "event_name": name,
            "location": location,
            "event_date": date,
            "status": "PLANNED"  
        }
        self.db.events.insert_one(doc)
        return new_id

    def update_event(self, event_id, **fields):
        if not fields:
            return False
        self.db.events.update_one({"_id": event_id}, {"$set": fields})
        return True

    def delete_event(self, event_id):
        self.db.events.delete_one({"_id": event_id})
        self.db.event_attendance.delete_many({"event_id": event_id})
        return True

    ###########################################################################
    # RESOURCES
    ###########################################################################
    def list_resources(self):
        data = []
        for r in self.db.resources.find():
            data.append([
                r.get("_id"),
                r.get("project_id"),
                r.get("resource_name"),
                r.get("quantity"),
                r.get("description")
            ])
        return data

    def add_resource(self, project_id, name, qty, desc):
        existing = list(self.db.resources.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[1:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"R{new_num:02d}"
        else:
            new_id = "R01"

        doc = {
            "_id": new_id,
            "project_id": project_id,
            "resource_name": name,
            "quantity": qty,
            "description": desc
        }
        self.db.resources.insert_one(doc)
        return new_id

    def update_resource(self, res_id, **fields):
        if not fields:
            return False
        self.db.resources.update_one({"_id": res_id}, {"$set": fields})
        return True

    def delete_resource(self, res_id):
        self.db.resources.delete_one({"_id": res_id})
        return True

    ###########################################################################
    # VOLUNTEER PROJECT ASSIGNMENTS
    ###########################################################################
    def get_user_projects(self, volunteer_id):
        rows = []
        for p in self.db.volunteer_project.find({"volunteer_id": volunteer_id}):
            rows.append([p.get("project_id")])
        return rows

    def get_user_events(self, volunteer_id):
        """
        Return a list of event ids that the volunteer is registered for.
        Returned format matches the UI expectation: list of [event_id] rows.
        """
        rows = []
        for r in self.db.event_attendance.find({"volunteer_id": volunteer_id}):
            rows.append([r.get("event_id")])
        return rows

    def list_volunteer_project(self):
        """Return list of assignments with volunteer and project info."""
        rows = []
        for vp in self.db.volunteer_project.find():
            vid = vp.get("volunteer_id")
            pid = vp.get("project_id")
            volunteer = self.db.volunteers.find_one({"_id": vid}) or {}
            project = self.db.projects.find_one({"_id": pid}) or {}
            rows.append([
                vp.get("_id"),
                vid,
                volunteer.get("full_name", ""),
                pid,
                project.get("project_name", ""),
                vp.get("role", "")
            ])
        return rows

    def add_volunteer_project(self, volunteer_id, project_id, role="Member"):
        existing = list(self.db.volunteer_project.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[2:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"VP{new_num:02d}"
        else:
            new_id = "VP01"

        doc = {
            "_id": new_id,
            "volunteer_id": volunteer_id,
            "project_id": project_id,
            "role": role
        }
        self.db.volunteer_project.insert_one(doc)
        return new_id

    def update_volunteer_project(self, vp_id, **fields):
        """Allow updating assignment fields (e.g. role)."""
        if not fields:
            return False
        self.db.volunteer_project.update_one({"_id": vp_id}, {"$set": fields})
        return True

    def delete_volunteer_project(self, vp_id):
        self.db.volunteer_project.delete_one({"_id": vp_id})
        return True

    ###########################################################################
    # EVENT ATTENDANCE
    ###########################################################################
    def list_event_attendance(self):
        rows = []
        for a in self.db.event_attendance.find():
            rows.append([
                a.get("_id"),
                a.get("volunteer_id"),
                a.get("event_id"),
                a.get("attendance_status"),
                a.get("attendance_date")
            ])
        return rows

    def add_event_attendance(self, volunteer_id, event_id, status="PENDING"):
        existing = list(self.db.event_attendance.find().sort("_id", 1))
        if existing:
            last = existing[-1]["_id"]
            try:
                new_num = int(last[2:]) + 1
            except Exception:
                new_num = len(existing) + 1
            new_id = f"EA{new_num:02d}"
        else:
            new_id = "EA01"

        doc = {
            "_id": new_id,
            "volunteer_id": volunteer_id,
            "event_id": event_id,
            "attendance_status": status,
            "attendance_date": ""
        }
        self.db.event_attendance.insert_one(doc)
        return new_id

    def update_attendance(self, att_id, **fields):
        if not fields:
            return False
        self.db.event_attendance.update_one({"_id": att_id}, {"$set": fields})
        return True

    def delete_attendance(self, att_id):
        self.db.event_attendance.delete_one({"_id": att_id})
        return True
