# Student Management System

A menu-driven Student Management System built using Python. It allows users to manage student records and store them persistently using JSON.

## Features

- **Add Student** – Add a new student with name, roll number, CGPA, and subjects.
- **Search Student** – Find a student using their roll number.
- **Remove Student** – Remove an existing student record.
- **View All Students** – Display all stored student records.
- **Save Students** – Save student records to a JSON file.
- **Load Students** – Load previously saved records when the program starts.
- **Duplicate Prevention** – Prevent adding students with an existing roll number.
- **Input Validation** – Validate names, roll numbers, CGPA values, subjects, and menu choices.

## Student Data Model

Each student record is stored as a Python dictionary containing:

| Field    | Description                |
| -------- | -------------------------- |
| name     | Student's name             |
| roll_no  | Unique student roll number |
| cgpa     | CGPA between 0 and 10      |
| subjects | List of enrolled subjects  |

### Sample Record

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

1. Clone the repository:

   ```bash
   git clone https://github.com/Rajashree0711/Student-Management-System.git
   ```

2. Navigate to the project directory:

   ```bash
   cd Student-Management-System
   ```

3. Run the program:

   ```bash
   python student_management.py
   ```

## Learning Objectives

This project demonstrates practical use of:

- Python lists and dictionaries
- Functions and modular programming
- Loops and conditional statements
- CRUD operations (Create, Read, and Delete)
- JSON file handling
- Exception handling and input validation
- Git and GitHub version control

## Project Status

**Day 5 – First Working Version Completed**

The project currently supports adding, searching, removing, viewing, saving, and loading student records.
