# Student Management System

## Project Overview

The Student Management System is a Python-based application designed to store, organize, and manage student information efficiently.

The application maintains student records, including personal details, roll numbers, CGPA, and subjects.

## Features

1. **Add Student** – Add new student records.
2. **View Students** – Display all registered students.
3. **Search Student** – Search for students using their roll number.
4. **Update Student** – Modify existing student information.
5. **Delete Student** – Remove student records.
6. **Calculate CGPA** – Calculate or display student academic performance.
7. **Manage Subjects** – Store and manage student subjects.

## Data Model

Each student record contains the following fields:

| Field    | Data Type | Description                    |
| -------- | --------- | ------------------------------ |
| name     | String    | Student name                   |
| roll_no  | String    | Unique student roll number     |
| cgpa     | Float     | Cumulative Grade Point Average |
| subjects | List      | List of enrolled subjects      |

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
├── README.md
└── students.json
```

## Technologies Used

- Python
- JSON
- Git
- GitHub

## Project Goal

To develop a simple and organized student management application using Python, with JSON-based data storage.
