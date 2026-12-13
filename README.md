# Student Management System

A menu-driven Student Management System developed using Python. This project allows users to manage student records through a simple command-line interface and store data persistently using JSON.

## Features

- **Add Student** – Add student details, including name, roll number, CGPA, and subjects.
- **Search Student** – Find a student using their roll number.
- **Remove Student** – Delete an existing student record.
- **View All Students** – Display all available student records.
- **Save Students** – Save student records to a JSON file.
- **Load Students** – Automatically load previously saved records when the program starts.
- **Duplicate Prevention** – Prevent adding students with an existing roll number.
- **Input Validation** – Validate student names, roll numbers, CGPA, subjects, and menu choices.

## Student Data Model

Each student record is represented as a Python dictionary with the following fields:

| Field      | Description                |
| ---------- | -------------------------- |
| `name`     | Student's name             |
| `roll_no`  | Unique student roll number |
| `cgpa`     | Student's CGPA (0–10)      |
| `subjects` | List of enrolled subjects  |

### Sample Student Record

```json
{
  "name": "Arun",
  "roll_no": "STU001",
  "cgpa": 8.5,
  "subjects": ["Python", "DBMS", "Computer Networks"]
}
```

## Project Structure

```text
Student-Management-System/
│
├── student_management.py
├── students.json
└── README.md
```

## Technologies Used

- Python
- JSON
- Git
- GitHub

## How to Run

### 1. Clone the Repository

```bash
git clone https://github.com/Rajashree0711/Student-Management-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Student-Management-System
```

### 3. Run the Application

```bash
python student_management.py
```

## Concepts Practiced

- Python lists and dictionaries
- Functions and modular programming
- Loops and conditional statements
- CRUD operations (Create, Read, and Delete)
- JSON file handling
- Exception handling
- Input validation
- Git and GitHub version control

## Current Project Status

The application supports adding, searching, removing, and viewing student records, along with saving and loading data through JSON file handling.

Future improvements may include updating student details, calculating average CGPA, and managing subjects.

---

# Student Management System – Day 2

## Day 2 Features

- **Student Class** – Represent student records using a Python class.
- **Object Creation** – Create Student objects using the constructor.
- **Object-Based Operations** – Add, search, remove, and view student records using objects.
- **JSON Conversion** – Convert Student objects into dictionaries for JSON storage.
- **Object Loading** – Convert JSON dictionaries back into Student objects.
- **Data Persistence** – Maintain student records across application restarts.
- **Menu Integration** – Connect object-based operations with the existing menu.

## Student Data Model – Day 2

Each student record is managed using a Python `Student` class with the following attributes:

| Attribute  | Description                |
| ---------- | -------------------------- |
| `name`     | Student's name             |
| `roll_no`  | Unique student roll number |
| `cgpa`     | Student's CGPA (0–10)      |
| `subjects` | List of enrolled subjects  |

### Sample Student Record – Day 2

```python
class Student:
    def __init__(self, name, roll_no, cgpa, subjects):
        self.name = name
        self.roll_no = roll_no
        self.cgpa = cgpa
        self.subjects = subjects
```

## Project Structure

```text
Student-Management-System/
│
├── student_management.py
├── students.json
└── README.md
```

## Technologies Used – Day 2

- Python
- Object-Oriented Programming (OOP)
- JSON
- Git
- GitHub

## Concepts Practiced – Day 2

- Classes and objects
- Constructors (`__init__`)
- Instance attributes
- Object creation and attribute access
- Dictionary-to-object conversion
- Object-to-dictionary conversion
- JSON serialization and deserialization
- Object-based CRUD operations
- Menu-driven programming

## Current Project Status – Day 2

The Student Management System has been refactored using Object-Oriented Programming. Student records are now managed through a custom `Student` class, with JSON-based saving and loading.

Student addition, searching, removal, viewing, and data persistence have been tested successfully.
