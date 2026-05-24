# EarthRise Volunteer Management System

The **EarthRise Volunteer Management System** is a dual-architecture database application designed to assist environmental NGOs in organizing projects, managing volunteers, and tracking environmental impact (e.g., trees planted, waste collected).

This project demonstrates the transition from a traditional relational database model to a modern NoSQL document-based model while maintaining a consistent user interface and functionality across both systems.

## Project Structure

* `/mongo-implementation/`: Contains the MongoDB (NoSQL) version of the system.
* `/oracle-implementation/`: Contains the Oracle SQL (Relational) version of the system.
* `README.md`: Project documentation and setup guide.

## Key Features

* **Volunteer Module**: Registration, profile management, and participation tracking.
* **Admin Module**: Project creation, task assignment, scheduling, and impact reporting.
* **Database Flexibility**: Implementation of identical business logic using two distinct database technologies (SQL vs. MongoDB).

---

## 🛠️ Prerequisites & Setup

To run this application, you must have the required database environments installed on your machine.

### 1. Oracle SQL Setup (Phase 1)

To run the Oracle implementation:

1. Ensure you have **Oracle Database** and an IDE (like SQL Developer or VS Code with an Oracle extension) installed.
2. Import the provided schema/scripts into your Oracle instance.
3. **Database Connection**: You must update the connection configuration file (e.g., `db_config.py` or `Connection.java`) with your local credentials:
* **Username**: `your_username`
* **Password**: `your_password`
* **JDBC/Connection URL**: `jdbc:oracle:thin:@localhost:1521:xe` (Adjust based on your local setup).



### 2. MongoDB Setup (Phase 2)

To run the MongoDB implementation:

1. Ensure **MongoDB** is running locally or via **MongoDB Atlas**.
2. Use **MongoDB Compass** to import the provided JSON collections.
3. **Database Connection**: Update the connection string in your configuration file:
* **Connection String**: `mongodb://localhost:27017`
* **Database Name**: `EarthRiseDB`



---

## 🚀 How to Run

1. **Clone the repository**:
```bash
git clone https://github.com/yahya691/EARTHRISE-Database-Systems.git

```


2. **Configure Environment**: Install dependencies:
```bash
pip install -r requirements.txt

```


3. **Connect Database**: As noted in the Setup section, please ensure your local Oracle/MongoDB services are active and your connection strings in the configuration files are updated with your personal credentials.
4. **Launch the App**:
```bash
python app.py

```



## Tools & Technologies

* **Database**: Oracle SQL (Relational) & MongoDB (NoSQL/Document).
* **Backend**: Python (Flask) / Java.
* **Frontend**: HTML/CSS/Bootstrap.
* **Documentation**: MS Word for project proposals and reporting.

---

### 💡 Tips for your README:

* **The "Connection" warning:** I explicitly included the instructions for users to update their credentials in the setup section. This is a standard professional practice to ensure they don't use your hardcoded credentials.


* 
**Phase Distinction:** By separating the setup instructions, you make it very clear to your professor or future users that they have two distinct ways to run your code.


* **Cleanliness:** Keep your configuration files out of the repository if they contain real passwords; just keep a template file (e.g., `config.example.py`) for the user to fill out.