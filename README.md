# Student Management System

A menu-driven Student Management System developed using Python. This project allows users to manage student records through a simple command-line interface and store data persistently using JSON.

## Features

- **Add Student** – Add student details, including name, roll number, CGPA, and subjects.
- **Search Student** – Find a student using their roll number.
- **Update Student** – Modify an existing student's name, CGPA, and subjects.
- **Remove Student** – Delete an existing student record using their roll number.
- **View All Students** – Display all available student records.
- **Save Students** – Save student records to a JSON file.
- **Load Students** – Automatically load previously saved records when the program starts.
- **Duplicate Prevention** – Prevent adding students with an existing roll number.
- **Input Validation** – Validate student names, roll numbers, CGPA, subjects, and user inputs.
- **Error Handling** – Handle missing files and invalid JSON data.

## Student Data Model

Each student record is represented using a Python `Student` class with the following attributes:

| Attribute  | Description                |
| ---------- | -------------------------- |
| `name`     | Student's name             |
| `roll_no`  | Unique student roll number |
| `cgpa`     | Student's CGPA (0–10)      |
| `subjects` | List of enrolled subjects  |

### Sample Student Record

```python
class Student:
    def __init__(self, name, roll_no, cgpa, subjects):
        self.name = name
        self.roll_no = roll_no
        self.cgpa = cgpa
        self.subjects = subjects
```

### Sample JSON Record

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

## Application Menu

```text
===== STUDENT MANAGEMENT SYSTEM =====

1. Add Student
2. Search Student
3. Update Student
4. Remove Student
5. View All Students
6. Save Students
7. Exit
```

## Data Persistence

Student records are stored in `students.json`.

- Student objects are converted into dictionaries before being saved.
- JSON serialization is used to store student records.
- Saved dictionaries are converted back into `Student` objects when the application starts.
- Student records remain available across application restarts.

## Testing

The following test cases were successfully verified:

| Test Case                            | Expected Result              | Status |
| ------------------------------------ | ---------------------------- | ------ |
| Add a new student                    | Student added successfully   | Passed |
| Add duplicate roll number            | Duplicate rejected           | Passed |
| Search existing and missing students | Correct search result        | Passed |
| Update student details               | Details updated successfully | Passed |
| Remove a student                     | Student removed successfully | Passed |
| Save and restart application         | Records loaded correctly     | Passed |

## Concepts Practiced

- Python lists and objects
- Functions and modular programming
- Loops and conditional statements
- Object-Oriented Programming (OOP)
- Classes, objects, and constructors
- Instance attributes
- CRUD operations (Create, Read, Update, Delete)
- JSON serialization and deserialization
- Dictionary-to-object and object-to-dictionary conversion
- File handling
- Exception handling
- Input validation
- Menu-driven application development
- Git and GitHub version control

## Current Project Status

The Student Management System supports complete CRUD operations using Python Object-Oriented Programming.

Student records can be added, searched, updated, removed, saved to JSON, and loaded automatically when the application restarts.

All five primary CRUD test cases and JSON persistence verification were completed successfully.
