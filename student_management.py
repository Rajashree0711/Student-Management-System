
import json

students = []
class Student:

    def __init__(self, name, roll_no, cgpa, subjects):

        self.name = name
        self.roll_no = roll_no
        self.cgpa = cgpa
        self.subjects = subjects
def load_students():

    global students

    try:
        with open("students.json", "r") as file:
            data = json.load(file)

    except FileNotFoundError:
        students = []
        print("No existing student file found. Starting fresh!")
        return
    
    except json.JSONDecodeError:
        students = []
        print("Error: Student file contains invalid JSON!")
        return

    students = []

    for item in data:

        student = Student(
            item["name"],
            item["roll_no"],
            item["cgpa"],
            item["subjects"]
        )

        students.append(student)

    print("Student records loaded successfully!")

def add_student(name, roll_no, cgpa, subjects):
    name = name.strip()
    roll_no = roll_no.strip().upper()
    subjects = [subject.strip() for subject in subjects if subject.strip()]

    if not name or not roll_no or not subjects:
        print("Invalid student details!")
        return

    if not 0 <= cgpa <= 10:
        print("CGPA must be between 0 and 10!")
        return

    # Check for duplicate roll number
    for student in students:
        if student.roll_no == roll_no:
            print("Student already exists!")
            return

    # Create a Student object
    student = Student(name, roll_no, cgpa, subjects)

    # Add the object to the students list
    students.append(student)

    print("Student added successfully!")


def search_student(roll_no):

    # Search through the students list
    for student in students:

        # Check whether roll number matches
        if student.roll_no == roll_no:

            return student

    # Return None if student is not found
    return None

def remove_student(roll_no):

    # Find the student using roll number
    student = search_student(roll_no)

    # Check whether student exists
    if student is None:
        print("Student not found!")
        return

    # Remove the Student object from the list
    students.remove(student)

    print("Student removed successfully!")

def update_student(roll_no, name, cgpa, subjects):

    roll_no = roll_no.strip().upper()
    name = name.strip()
    subjects = [subject.strip() for subject in subjects if subject.strip()]

    if not name or not subjects:
        print("Invalid student details!")
        return

    if not 0 <= cgpa <= 10:
        print("CGPA must be between 0 and 10!")
        return

    student = search_student(roll_no)

    if student is None:
        print("Student not found!")
        return

    student.name = name
    student.cgpa = cgpa
    student.subjects = subjects

    print("Student updated successfully!")

def save_students():

    data = []

    for student in students:
        data.append({
            "name": student.name,
            "roll_no": student.roll_no,
            "cgpa": student.cgpa,
            "subjects": student.subjects
        })

    with open("students.json", "w") as file:
        json.dump(data, file, indent=4)

    print("Student records saved successfully!")

def view_students():

    if not students:
        print("No student records found!")
        return

    for student in students:
        print("\n-------------------------")
        print("Name:", student.name)
        print("Roll Number:", student.roll_no)
        print("CGPA:", student.cgpa)
        print("Subjects:", ", ".join(student.subjects))
        print("-------------------------")

def main():

    # Load existing student records
    load_students()

    while True:

        print("1. Add Student")
        print("2. Search Student")
        print("3. Update Student")
        print("4. Remove Student")
        print("5. View All Students")
        print("6. Save Students")
        print("7. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":

            name = input("Enter student name: ").strip()
            if not name:
                print("Student name cannot be empty!")
                continue
            roll_no = input("Enter roll number: ").strip().upper()
            if not roll_no:
                print("Roll number cannot be empty!")
                continue
            while True:
                try:
                    cgpa = float(input("Enter CGPA: "))

                    if 0 <= cgpa <= 10:
                        break

                    else:
                        print("CGPA must be between 0 and 10!")

                except ValueError:
                    print("Invalid input! Please enter a numeric CGPA.")

            subjects = input("Enter subjects separated by commas: ").split(",")

            # Remove extra spaces from subject names
            subjects = [subject.strip() for subject in subjects if subject.strip()]

            if not subjects:
                print("At least one subject is required!")
                continue

            add_student(name, roll_no, cgpa, subjects)

        elif choice == "2":

            roll_no = input("Enter roll number: ").strip().upper()
            if not roll_no:
                print("Roll number cannot be empty!")
                continue

            student = search_student(roll_no)

            if student is None:
                print("Student not found!")

            else:
                print("\nStudent Found!")
                print("Name:", student.name)
                print("Roll Number:", student.roll_no)
                print("CGPA:", student.cgpa)
                print("Subjects:", ", ".join(student.subjects))

        elif choice == "3":

            roll_no = input("Enter roll number to update: ").strip().upper()

            if not roll_no:
                print("Roll number cannot be empty!")
                continue

            student = search_student(roll_no)

            if student is None:
                print("Student not found!")
                continue

            print("Current Name:", student.name)
            name = input("Enter new name: ").strip()

            if not name:
                print("Student name cannot be empty!")
                continue

            while True:
                try:
                    cgpa = float(input("Enter new CGPA: "))

                    if 0 <= cgpa <= 10:
                        break
                    else:
                        print("CGPA must be between 0 and 10!")

                except ValueError:
                    print("Invalid input! Enter a numeric CGPA.")

            subjects = input("Enter new subjects separated by commas: ").split(",")
            subjects = [subject.strip() for subject in subjects if subject.strip()]

            if not subjects:
                print("At least one subject is required!")
                continue

            update_student(roll_no, name, cgpa, subjects)

        elif choice == "4":

            roll_no = input("Enter roll number to remove: ").strip().upper()

            if not roll_no:
                print("Roll number cannot be empty!")
                continue

            remove_student(roll_no)

        elif choice == "5":
            view_students()

        elif choice == "6":
            save_students()

        elif choice == "7":
            print("Exiting Student Management System!")
            break

        else:
            print("Invalid choice! Please try again.")
if __name__ == "__main__":
    main()
