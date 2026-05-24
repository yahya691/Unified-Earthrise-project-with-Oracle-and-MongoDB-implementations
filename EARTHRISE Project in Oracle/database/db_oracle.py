# database/db_oracle.py
import oracledb as cx_Oracle
from datetime import datetime, date

class OracleDB:
    def __init__(self):
        self.conn = None

    def connect(self, user='earthrise', password='password123', dsn='localhost:1522/orcl2'):

        try:
            self.conn = cx_Oracle.connect(user=user, password=password, dsn=dsn)

            print("Connected to Oracle Database")
        except cx_Oracle.DatabaseError as e:
            raise

    def get_cursor(self):
        if not self.conn:
            raise RuntimeError("Not connected to database")
        return self.conn.cursor()

    def commit(self):
        if self.conn:
            try:
                self.conn.commit()
            except Exception:
                pass

    def close(self):
        try:
            if self.conn:
                self.conn.close()
        except Exception:
            pass

    # -------------------------
    # Generic helper to run SELECT and return list-of-lists
    # -------------------------
    def _select_all_as_lists(self, table_name=None, extra_sql=None, params=None):

        cur = self.get_cursor()
        try:
            if extra_sql:
                if params:
                    cur.execute(extra_sql, params)
                else:
                    cur.execute(extra_sql)
            else:
                if not table_name:
                    raise ValueError("table_name required if extra_sql not provided")
                cur.execute(f"SELECT * FROM {table_name}")
            rows = cur.fetchall()
            result = []
            for r in rows:
                converted = []
                for v in r:
                    if isinstance(v, (datetime, date)):
                        converted.append(v.strftime("%Y-%m-%d %H:%M:%S") if isinstance(v, datetime) else v.strftime("%Y-%m-%d"))
                    else:
                        converted.append(v)
                result.append(converted)
            return result
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # VOLUNTEERS
    # -------------------------
    def list_volunteers(self):
        return self._select_all_as_lists(table_name="volunteers")

    def add_volunteer(self, full_name, email, phone, password, status="ACTIVE"):

        cur = self.get_cursor()
        try:
            cur.execute("SELECT get_next_id('volunteers','volunteer_id','V') FROM dual")
            new_id = cur.fetchone()[0]
            sql = """
                INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status)
                VALUES (:vid, :full_name, :email, :phone, :password, :status)
            """
            cur.execute(sql, {
                "vid": new_id,
                "full_name": full_name,
                "email": email,
                "phone": phone,
                "password": password,
                "status": status
            })
            self.commit()
            return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_volunteer(self, volunteer_id, **fields):
        if not fields:
            return False
        assignments = []
        params = {}
        for i, (k, v) in enumerate(fields.items()):
            assignments.append(f"{k} = :{k}")
            params[k] = v
        params["vid"] = volunteer_id
        sql = f"UPDATE volunteers SET {', '.join(assignments)} WHERE volunteer_id = :vid"
        cur = self.get_cursor()
        try:
            cur.execute(sql, params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_volunteer(self, volunteer_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM volunteers WHERE volunteer_id = :1", (volunteer_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def authenticate_user(self, email, password):

        cur = self.get_cursor()
        try:
            cur.execute("""
                SELECT volunteer_id, full_name, status
                FROM volunteers
                WHERE email = :email AND password = :password
            """, {"email": email, "password": password})
            r = cur.fetchone()
            if not r:
                return None
            return {
                "volunteer_id": r[0],
                "full_name": r[1],
                "status": r[2]
            }
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def get_volunteer(self, volunteer_id):

        cur = self.get_cursor()
        try:
            cur.execute("""
                SELECT volunteer_id, full_name, email, phone, password, status
                FROM volunteers
                WHERE volunteer_id = :1
            """, (volunteer_id,))
            r = cur.fetchone()
            if not r:
                return None
            return {
                "_id": r[0],
                "full_name": r[1],
                "email": r[2],
                "phone": r[3],
                "password": r[4],
                "status": r[5]
            }
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # ORGANIZATIONS
    # -------------------------
    def list_organizations(self):
        return self._select_all_as_lists(table_name="organizations")

    def add_organization(self, name, email=None, phone=None, address=None, status="ACTIVE"):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT get_next_id('organizations','org_id','O') FROM dual")
            new_id = cur.fetchone()[0]
            cur.execute("""
                INSERT INTO organizations (org_id, org_name, email, phone, address, status)
                VALUES (:id, :name, :email, :phone, :address, :status)
            """, {"id": new_id, "name": name, "email": email, "phone": phone, "address": address, "status": status})
            self.commit()
            return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_organization(self, org_id, name=None, email=None, phone=None, address=None, status=None):
        fields = {}
        if name is not None:
            fields["org_name"] = name
        if email is not None:
            fields["email"] = email
        if phone is not None:
            fields["phone"] = phone
        if address is not None:
            fields["address"] = address
        if status is not None:
            fields["status"] = status
        if not fields:
            return False
        set_clause = ", ".join([f"{k}=:{k}" for k in fields.keys()])
        params = fields.copy()
        params["id"] = org_id
        cur = self.get_cursor()
        try:
            cur.execute(f"UPDATE organizations SET {set_clause} WHERE org_id = :id", params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_organization(self, org_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM organizations WHERE org_id = :1", (org_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # PROJECTS
    # -------------------------
    def list_projects(self):
        return self._select_all_as_lists(table_name="projects")

    def add_project(self, org_id, name, desc, start_date, end_date=None, status="PLANNED"):

        cur = self.get_cursor()
        try:
            cur.execute("SELECT get_next_id('projects','project_id','P') FROM dual")
            new_id = cur.fetchone()[0]
            def _to_oracle_date(v):
                if v is None:
                    return None
                if isinstance(v, (datetime, date)):
                    return v
                return datetime.strptime(v, "%Y-%m-%d")
            sdt = _to_oracle_date(start_date)
            edt = _to_oracle_date(end_date) if end_date else None

            try:
                cur.execute("""
                    INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status)
                    VALUES (:id, :org, :pname, :pdesc, :start_date, :end_date, :status)
                """, {"id": new_id, "org": org_id, "pname": name, "pdesc": desc, "start_date": sdt, "end_date": edt, "status": status})
                self.commit()
                return new_id

            except Exception as e_named:
                # log for diagnosis
                print("db.add_project: named-bind insert failed:", e_named)
                print("db.add_project: Named-bind params:", {
                    "id": new_id, "org": org_id, "pname": name, "pdesc": desc,
                    "start_date": start_date, "end_date": end_date, "status": status
                })

                def esc(s):
                    if s is None:
                        return None
                    return str(s).replace("'", "''")

                name_lit = esc(name)
                desc_lit = esc(desc)
                org_lit = esc(org_id)
                status_lit = esc(status)

                if start_date:
                    sdate = start_date if isinstance(start_date, str) else sdt.strftime("%Y-%m-%d")
                    start_sql = f"TO_DATE('{sdate}', 'YYYY-MM-DD')"
                else:
                    start_sql = "NULL"

                if end_date:
                    edate = end_date if isinstance(end_date, str) else edt.strftime("%Y-%m-%d")
                    end_sql = f"TO_DATE('{edate}', 'YYYY-MM-DD')"
                else:
                    end_sql = "NULL"

                literal_sql = (
                    "INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) "
                    f"VALUES ('{new_id}', '{org_lit}', '{name_lit}', '{desc_lit}', {start_sql}, {end_sql}, '{status_lit}')"
                )

                print("db.add_project: falling back to literal SQL:", literal_sql)
                cur.execute(literal_sql)
                try:
                    self.commit()
                except Exception:
                    pass
                return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_project(self, project_id, **fields):
        if not fields:
            return False
        if "start_date" in fields and isinstance(fields["start_date"], str):
            fields["start_date"] = datetime.strptime(fields["start_date"], "%Y-%m-%d")
        if "end_date" in fields and isinstance(fields["end_date"], str):
            fields["end_date"] = datetime.strptime(fields["end_date"], "%Y-%m-%d")
        set_clause = ", ".join([f"{k}=:{k}" for k in fields.keys()])
        params = fields.copy()
        params["id"] = project_id
        cur = self.get_cursor()
        try:
            cur.execute(f"UPDATE projects SET {set_clause} WHERE project_id = :id", params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_project(self, project_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM projects WHERE project_id = :1", (project_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def find_project_by_id(self, project_id):
        cur = self.get_cursor()
        try:
            cur.execute("""
                SELECT project_id, org_id, project_name, description, start_date, end_date, status
                FROM projects WHERE project_id = :1
            """, (project_id,))
            r = cur.fetchone()
            if not r:
                return None
            return {
                "_id": r[0],
                "org_id": r[1],
                "project_name": r[2],
                "description": r[3],
                "start_date": r[4].strftime("%Y-%m-%d") if isinstance(r[4], (datetime, date)) else r[4],
                "end_date": r[5].strftime("%Y-%m-%d") if isinstance(r[5], (datetime, date)) else r[5],
                "status": r[6]
            }
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # EVENTS
    # -------------------------
    def list_events(self):
        return self._select_all_as_lists(table_name="events")

    def add_event(self, project_id, name, location, event_date, status="SCHEDULED"):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT get_next_id('events','event_id','E') FROM dual")
            new_id = cur.fetchone()[0]
            dt = event_date
            if isinstance(event_date, str):
                dt = datetime.strptime(event_date, "%Y-%m-%d")
            cur.execute("""
                INSERT INTO events (event_id, project_id, event_name, event_date, location, status)
                VALUES (:id, :proj, :name, :evtdate, :loc, :status)
            """, {"id": new_id, "proj": project_id, "name": name, "evtdate": dt, "loc": location, "status": status})
            self.commit()
            return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_event(self, event_id, **fields):
        if not fields:
            return False
        if "event_date" in fields and isinstance(fields["event_date"], str):
            fields["event_date"] = datetime.strptime(fields["event_date"], "%Y-%m-%d")
        set_clause = ", ".join([f"{k}=:{k}" for k in fields.keys()])
        params = fields.copy()
        params["id"] = event_id
        cur = self.get_cursor()
        try:
            cur.execute(f"UPDATE events SET {set_clause} WHERE event_id = :id", params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_event(self, event_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM events WHERE event_id = :1", (event_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # RESOURCES
    # -------------------------
    def list_resources(self):
        return self._select_all_as_lists(table_name="resources")

    def add_resource(self, project_id, name, qty, desc):

        cur = self.get_cursor()
        try:
            cur.execute("SELECT get_next_id('resources','resource_id','R') FROM dual")
            new_id = cur.fetchone()[0]

            try:
                cur.execute("""
                    INSERT INTO resources (resource_id, project_id, resource_name, quantity, description)
                    VALUES (:id, :proj, :name, :qty, :pdesc)
                """, {"id": new_id, "proj": project_id, "name": name, "qty": qty, "pdesc": desc})
                self.commit()
                return new_id

            except Exception as e_named:
                print("db.add_resource: named-bind insert failed:", e_named)
                print("db.add_resource: Named-bind params:", {"id": new_id, "proj": project_id, "name": name, "qty": qty, "pdesc": desc})

                def esc(s):
                    if s is None:
                        return None
                    return str(s).replace("'", "''")

                name_lit = esc(name)
                desc_lit = esc(desc)
                proj_lit = esc(project_id)
                qty_lit = esc(qty)

                literal_sql = (
                    "INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) "
                    f"VALUES ('{new_id}', '{proj_lit}', '{name_lit}', '{qty_lit}', '{desc_lit}')"
                )

                print("db.add_resource: falling back to literal SQL:", literal_sql)
                cur.execute(literal_sql)
                try:
                    self.commit()
                except Exception:
                    pass
                return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_resource(self, resource_id, **fields):
        if not fields:
            return False
        set_clause = ", ".join([f"{k}=:{k}" for k in fields.keys()])
        params = fields.copy()
        params["id"] = resource_id
        cur = self.get_cursor()
        try:
            cur.execute(f"UPDATE resources SET {set_clause} WHERE resource_id = :id", params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_resource(self, resource_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM resources WHERE resource_id = :1", (resource_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # VOLUNTEER <-> PROJECT ASSIGNMENTS
    # -------------------------
    def get_user_projects(self, volunteer_id):

        cur = self.get_cursor()
        try:
            cur.execute("""
                SELECT project_id FROM volunteer_project WHERE volunteer_id = :1 ORDER BY join_date
            """, (volunteer_id,))
            rows = cur.fetchall()
            return [[r[0]] for r in rows]
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def list_volunteer_project(self):

        sql = """
            SELECT vp.vp_id,
                   vp.volunteer_id,
                   NVL(v.full_name, '') AS full_name,
                   vp.project_id,
                   NVL(p.project_name, '') AS project_name,
                   '' AS role,
                   vp.join_date
            FROM volunteer_project vp
            LEFT JOIN volunteers v ON vp.volunteer_id = v.volunteer_id
            LEFT JOIN projects p ON vp.project_id = p.project_id
            ORDER BY vp.join_date
        """
        return self._select_all_as_lists(extra_sql=sql)

    def add_volunteer_project(self, volunteer_id, project_id, role=None, **kwargs):

        cur = self.get_cursor()
        try:
            cur.execute("SELECT COUNT(1) FROM volunteer_project WHERE volunteer_id=:1 AND project_id=:2", (volunteer_id, project_id))
            if cur.fetchone()[0] > 0:
                return None  

            cur.execute("SELECT get_next_id('volunteer_project','vp_id','VP') FROM dual")
            new_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date)
                VALUES (:id, :vid, :pid, SYSDATE)
            """, {"id": new_id, "vid": volunteer_id, "pid": project_id})
            self.commit()
            return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_volunteer_project(self, vp_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM volunteer_project WHERE vp_id = :1", (vp_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # EVENT ATTENDANCE
    # -------------------------
    def list_event_attendance(self):
        return self._select_all_as_lists(table_name="event_attendance")

    def add_event_attendance(self, volunteer_id, event_id, status="PENDING"):

        cur = self.get_cursor()
        try:
            # avoid duplicates
            cur.execute("SELECT COUNT(1) FROM event_attendance WHERE volunteer_id=:1 AND event_id=:2", (volunteer_id, event_id))
            if cur.fetchone()[0] > 0:
                return None

            cur.execute("SELECT get_next_id('event_attendance','ea_id','EA') FROM dual")
            new_id = cur.fetchone()[0]
            cur.execute("""
                INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date)
                VALUES (:id, :vid, :eid, :status, SYSDATE)
            """, {"id": new_id, "vid": volunteer_id, "eid": event_id, "status": status})
            self.commit()
            return new_id
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def update_attendance(self, ea_id, **fields):
        if not fields:
            return False
        set_clause = ", ".join([f"{k}=:{k}" for k in fields.keys()])
        params = fields.copy()
        params["id"] = ea_id
        cur = self.get_cursor()
        try:
            cur.execute(f"UPDATE event_attendance SET {set_clause} WHERE ea_id = :id", params)
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def delete_event_attendance(self, ea_id):
        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM event_attendance WHERE ea_id = :1", (ea_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    # Compatibility alias for UI
    # -------------------------
    def delete_attendance(self, ea_id):

        try:
            if hasattr(self, "delete_event_attendance"):
                return self.delete_event_attendance(ea_id)
        except Exception:
            pass

        cur = self.get_cursor()
        try:
            cur.execute("DELETE FROM event_attendance WHERE ea_id = :1", (ea_id,))
            self.commit()
            return True
        finally:
            try:
                cur.close()
            except Exception:
                pass

    # -------------------------
    #  counts for dashboard
    # -------------------------
    def count_volunteers(self):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT COUNT(1) FROM volunteers")
            return cur.fetchone()[0]
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def count_projects(self):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT COUNT(1) FROM projects")
            return cur.fetchone()[0]
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def count_events(self):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT COUNT(1) FROM events")
            return cur.fetchone()[0]
        finally:
            try:
                cur.close()
            except Exception:
                pass

    def count_assignments(self):
        cur = self.get_cursor()
        try:
            cur.execute("SELECT COUNT(1) FROM volunteer_project")
            return cur.fetchone()[0]
        finally:
            try:
                cur.close()
            except Exception:
                pass
