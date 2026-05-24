-- ========================================
-- EARTHRISE DATABASE SCHEMA & SAMPLE DATA
-- ========================================

-- 1 Organizations
CREATE TABLE organizations (
    org_id VARCHAR2(10) PRIMARY KEY,
    org_name VARCHAR2(150) NOT NULL,
    email VARCHAR2(120) UNIQUE,
    phone VARCHAR2(20),
    address VARCHAR2(200),
    status VARCHAR2(20) DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'INACTIVE'))
);

-- 2 Volunteers
CREATE TABLE volunteers (
    volunteer_id VARCHAR2(10) PRIMARY KEY,
    full_name VARCHAR2(150) NOT NULL,
    email VARCHAR2(120) UNIQUE NOT NULL,
    phone VARCHAR2(20),
    password VARCHAR2(200) NOT NULL,
    status VARCHAR2(20) DEFAULT 'ACTIVE'
        CHECK (status IN ('ACTIVE', 'INACTIVE'))
);

-- 3 Projects
CREATE TABLE projects (
    project_id VARCHAR2(10) PRIMARY KEY,
    org_id VARCHAR2(10) NOT NULL,
    project_name VARCHAR2(200) NOT NULL,
    description VARCHAR2(400),
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR2(20) DEFAULT 'PLANNED'
        CHECK (status IN ('PLANNED', 'ACTIVE', 'COMPLETED', 'CANCELLED')),
    CONSTRAINT fk_project_org FOREIGN KEY (org_id)
        REFERENCES organizations(org_id) ON DELETE CASCADE
);

-- 4 Events
CREATE TABLE events (
    event_id VARCHAR2(10) PRIMARY KEY,
    project_id VARCHAR2(10) NOT NULL,
    event_name VARCHAR2(200) NOT NULL,
    event_date DATE NOT NULL,
    location VARCHAR2(200),
    status VARCHAR2(20) DEFAULT 'SCHEDULED'
        CHECK (status IN ('SCHEDULED', 'DONE', 'CANCELLED')),
    CONSTRAINT fk_event_project FOREIGN KEY (project_id)
        REFERENCES projects(project_id) ON DELETE CASCADE
);

-- 5 Volunteer_Project (Many-to-Many)
CREATE TABLE volunteer_project (
    vp_id VARCHAR2(10) PRIMARY KEY,
    volunteer_id VARCHAR2(10) NOT NULL,
    project_id VARCHAR2(10) NOT NULL,
    join_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_vp_volunteer FOREIGN KEY (volunteer_id)
        REFERENCES volunteers(volunteer_id) ON DELETE CASCADE,
    CONSTRAINT fk_vp_project FOREIGN KEY (project_id)
        REFERENCES projects(project_id) ON DELETE CASCADE,
    CONSTRAINT unique_volunteer_project UNIQUE (volunteer_id, project_id)
);

-- 6 Event_Attendance (Many-to-Many)
CREATE TABLE event_attendance (
    ea_id VARCHAR2(10) PRIMARY KEY,
    volunteer_id VARCHAR2(10) NOT NULL,
    event_id VARCHAR2(10) NOT NULL,
    attendance_status VARCHAR2(20) DEFAULT 'PENDING'
        CHECK (attendance_status IN ('PENDING', 'ATTENDED', 'ABSENT')),
    attendance_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_ea_volunteer FOREIGN KEY (volunteer_id)
        REFERENCES volunteers(volunteer_id) ON DELETE CASCADE,
    CONSTRAINT fk_ea_event FOREIGN KEY (event_id)
        REFERENCES events(event_id) ON DELETE CASCADE,
    CONSTRAINT unique_volunteer_event UNIQUE (volunteer_id, event_id)
);

-- 7 Resources
CREATE TABLE resources (
    resource_id VARCHAR2(10) PRIMARY KEY,
    project_id VARCHAR2(10) NOT NULL,
    resource_name VARCHAR2(150) NOT NULL,
    quantity NUMBER CHECK (quantity >= 1),
    description VARCHAR2(300),
    CONSTRAINT fk_resource_project FOREIGN KEY (project_id)
        REFERENCES projects(project_id) ON DELETE CASCADE
);

-- ========================================
-- FUNCTION: Auto-generate IDs
-- ========================================
CREATE OR REPLACE FUNCTION get_next_id (
    p_table_name  IN VARCHAR2,  -- Table name
    p_id_column   IN VARCHAR2,  -- ID column name
    p_prefix      IN VARCHAR2   -- Prefix like 'V', 'P', 'E', 'VP', 'R'
) RETURN VARCHAR2
IS
    l_next_num NUMBER;
    l_next_id  VARCHAR2(10);
    l_sql      VARCHAR2(1000);
BEGIN
    -- Get next numeric value
    l_sql := 'SELECT NVL(MAX(TO_NUMBER(REGEXP_REPLACE(' || p_id_column || ', ''[^0-9]'', ''''))),0) + 1 FROM ' || p_table_name;
    EXECUTE IMMEDIATE l_sql INTO l_next_num;

    -- Concatenate prefix and number (2 digits)
    l_next_id := p_prefix || TO_CHAR(l_next_num, 'FM00');

    RETURN l_next_id;
END get_next_id;
/

-- ========================================
-- SAMPLE DATA
-- ========================================

-- Organizations
INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'EarthCare Foundation','contact@earthcare.org','0300-1234567','123 Green Street, Islamabad','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'Clean Planet Initiative','info@cleanplanet.org','0312-7654321','45 Eco Lane, Lahore','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'SaveNature NGO','hello@savenature.org','0321-9876543','67 Forest Road, Karachi','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'Eco Warriors','team@ecowarriors.org','0333-1112233','12 Riverbank, Peshawar','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'Green Future Org','support@greenfuture.org','0345-9988776','88 Hilltop Ave, Quetta','INACTIVE');

-- Volunteers
INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Ali Khan','ali.khan@example.com','0301-1234567','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Sara Ahmed','sara.ahmed@example.com','0302-2345678','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Usman Iqbal','usman.iqbal@example.com','0303-3456789','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Ayesha Malik','ayesha.malik@example.com','0304-4567890','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Hassan Raza','hassan.raza@example.com','0305-5678901','pass123','ACTIVE');

-- Projects
INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O01', 'Tree Plantation Drive','Planting trees in urban areas', TO_DATE('2025-12-01','YYYY-MM-DD'), TO_DATE('2025-12-15','YYYY-MM-DD'),'PLANNED');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O02', 'River Cleanup Campaign','Cleaning the river banks', TO_DATE('2025-12-05','YYYY-MM-DD'), TO_DATE('2025-12-20','YYYY-MM-DD'),'ACTIVE');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O03', 'Plastic Free Initiative','Raising awareness about plastic', TO_DATE('2025-11-25','YYYY-MM-DD'), TO_DATE('2025-12-10','YYYY-MM-DD'),'PLANNED');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O04', 'Park Beautification','Beautifying local parks', TO_DATE('2025-12-02','YYYY-MM-DD'), TO_DATE('2025-12-12','YYYY-MM-DD'),'PLANNED');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O05', 'Wildlife Awareness Program','Promoting wildlife conservation', TO_DATE('2025-12-03','YYYY-MM-DD'), TO_DATE('2025-12-18','YYYY-MM-DD'),'ACTIVE');

-- Events
INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P01','Tree Plantation Day 1', TO_DATE('2025-12-02','YYYY-MM-DD'),'Islamabad Park','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P02','River Bank Cleaning', TO_DATE('2025-12-06','YYYY-MM-DD'),'Lahore River','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P03','Plastic Awareness Workshop', TO_DATE('2025-11-26','YYYY-MM-DD'),'Karachi Hall','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P04','Park Planting', TO_DATE('2025-12-03','YYYY-MM-DD'),'Peshawar Park','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P05','Wildlife Talk', TO_DATE('2025-12-04','YYYY-MM-DD'),'Quetta Auditorium','SCHEDULED');

-- Volunteer_Project
INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V01','P01', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V02','P02', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V03','P03', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V04','P04', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V05','P05', SYSDATE);

-- Event_Attendance
INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V01','E01','ATTENDED',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V02','E02','ATTENDED',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V03','E03','ABSENT',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V04','E04','ATTENDED',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V05','E05','PENDING',SYSDATE);

-- Resources
INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P01','Shovels',20,'For planting trees');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P02','Gloves',50,'For cleaning activities');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P03','Posters',100,'Awareness materials');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P04','Paints',30,'For park decorations');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P05','Brochures',200,'Wildlife conservation info');


-----------------------------------------------------------
--new data
-----------------------------------------------------------

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'BlueEarth Society','contact@blueearth.org','0306-1122334','90 Eco Street, Islamabad','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'GreenLife Trust','info@greenlife.org','0311-9988775','12 Lake View Road, Lahore','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'NatureGuard Pakistan','hello@natureguard.org','0322-4455667','55 Sunset Boulevard, Karachi','ACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'EcoHope Volunteers','team@ecohope.org','0334-7766554','37 Hill Park, Peshawar','INACTIVE');

INSERT INTO organizations (org_id, org_name, email, phone, address, status) VALUES
(get_next_id('organizations','org_id','O'), 'PurePlanet Org','support@pureplanet.org','0343-8899001','18 Peace Valley, Quetta','ACTIVE');



INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Bilal Sheikh','bilal.sheikh@example.com','0306-9988776','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Kiran Fatima','kiran.fatima@example.com','0307-8877665','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Muneeb Arshad','muneeb.arshad@example.com','0308-7788990','pass123','INACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Nimra Javed','nimra.javed@example.com','0309-6677889','pass123','ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Farhan Yousuf','farhan.yousuf@example.com','0301-5566774','pass123','ACTIVE');




INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O06','Beach Cleanup','Removing waste from beaches', TO_DATE('2025-12-10','YYYY-MM-DD'), TO_DATE('2025-12-20','YYYY-MM-DD'),'ACTIVE');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O07','Water Conservation Drive','Promoting efficient water usage', TO_DATE('2025-12-08','YYYY-MM-DD'), TO_DATE('2025-12-28','YYYY-MM-DD'),'PLANNED');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O08','Green Schools Initiative','Plantation in schools', TO_DATE('2025-12-12','YYYY-MM-DD'), TO_DATE('2025-12-22','YYYY-MM-DD'),'PLANNED');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O09','Forest Restoration','Restoring damaged forests', TO_DATE('2025-11-30','YYYY-MM-DD'), TO_DATE('2025-12-25','YYYY-MM-DD'),'ACTIVE');

INSERT INTO projects (project_id, org_id, project_name, description, start_date, end_date, status) VALUES
(get_next_id('projects','project_id','P'), 'O10','Recycling Awareness Program','Educating public on recycling', TO_DATE('2025-12-01','YYYY-MM-DD'), TO_DATE('2025-12-18','YYYY-MM-DD'),'PLANNED');




INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P06','Beach Cleanup Day', TO_DATE('2025-12-11','YYYY-MM-DD'),'Karachi Beach','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P07','Water Saving Seminar', TO_DATE('2025-12-15','YYYY-MM-DD'),'Lahore Hall','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P08','School Plantation Event', TO_DATE('2025-12-13','YYYY-MM-DD'),'Islamabad Model School','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P09','Forest Revival Workshop', TO_DATE('2025-12-05','YYYY-MM-DD'),'Murree Hills','SCHEDULED');

INSERT INTO events (event_id, project_id, event_name, event_date, location, status) VALUES
(get_next_id('events','event_id','E'), 'P10','Recycling Lecture', TO_DATE('2025-12-03','YYYY-MM-DD'),'Quetta University','SCHEDULED');



INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V06','P06', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V07','P07', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V08','P08', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V09','P09', SYSDATE);

INSERT INTO volunteer_project (vp_id, volunteer_id, project_id, join_date) VALUES
(get_next_id('volunteer_project','vp_id','VP'), 'V10','P10', SYSDATE);



INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V06','E06','ATTENDED',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V07','E07','ABSENT',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V08','E08','ATTENDED',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V09','E09','PENDING',SYSDATE);

INSERT INTO event_attendance (ea_id, volunteer_id, event_id, attendance_status, attendance_date) VALUES
(get_next_id('event_attendance','ea_id','EA'), 'V10','E10','ATTENDED',SYSDATE);



INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P06','Trash Bags',200,'For beach cleanup');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P07','Water Bottles',300,'For seminar participants');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P08','Saplings',150,'For tree plantation in schools');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P09','Tool Kits',40,'For forest restoration tasks');

INSERT INTO resources (resource_id, project_id, resource_name, quantity, description) VALUES
(get_next_id('resources','resource_id','R'), 'P10','Recycling Bins',25,'For awareness sessions');





--new volunteers
INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Zain Ali', 'zain.ali@example.com', '0306-1112234', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Mariam Shah', 'mariam.shah@example.com', '0307-2223345', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Hamza Tariq', 'hamza.tariq@example.com', '0308-3334456', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Laiba Noor', 'laiba.noor@example.com', '0309-4445567', 'pass123', 'INACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Rehan Saeed', 'rehan.saeed@example.com', '0310-5556678', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Fatima Irfan', 'fatima.irfan@example.com', '0311-6667789', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Ahmed Raza', 'ahmed.raza@example.com', '0312-7778899', 'pass123', 'INACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Sana Javed', 'sana.javed@example.com', '0313-8889900', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Haris Mehmood', 'haris.mehmood@example.com', '0314-9990011', 'pass123', 'ACTIVE');

INSERT INTO volunteers (volunteer_id, full_name, email, phone, password, status) VALUES
(get_next_id('volunteers','volunteer_id','V'), 'Nida Qureshi', 'nida.qureshi@example.com', '0315-1234001', 'pass123', 'ACTIVE');





SELECT * FROM event_attendance;
SELECT * FROM events;
SELECT * FROM resources;
SELECT * FROM projects;
SELECT * FROM volunteers;
SELECT * FROM organizations;
SELECT * FROM volunteer_project;





