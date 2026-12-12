
import json

students = []

def load_students():

    global students

    with open("students.json", "r") as file:
        students = json.load(file)

    print("Student records loaded successfully!")


def add_student(name, roll_no, cgpa, subjects):

    # Check for duplicate roll number
    for student in students:
        if student["roll_no"] == roll_no:
            print("Student already exists!")
            return

    # Create a new student dictionary
    student = {
        "name": name,
        "roll_no": roll_no,
        "cgpa": cgpa,
        "subjects": subjects
    }

    # Add student to the list
    students.append(student)

    print("Student added successfully!")


def search_student(roll_no):

    # Search through the students list
    for student in students:

        # Check whether roll number matches
        if student["roll_no"] == roll_no:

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

    # Remove the student from the list
    students.remove(student)

    print("Student removed successfully!")

def save_students():

    with open("students.json", "w") as file:
        json.dump(students, file, indent=4)

    print("Student records saved successfully!")

def view_students():

    # Check whether the student list is empty
    if not students:
        print("No student records found!")
        return

    # Display all student records
    for student in students:
        print("\n-------------------------")
        print("Name:", student["name"])
        print("Roll Number:", student["roll_no"])
        print("CGPA:", student["cgpa"])
        print("Subjects:", ", ".join(student["subjects"]))
        print("-------------------------")

def main():

    # Load existing student records
    load_students()

    while True:

        print("\n===== STUDENT MANAGEMENT SYSTEM =====")
        print("1. Add Student")
        print("2. Search Student")
        print("3. Remove Student")
        print("4. View All Students")
        print("5. Save Students")
        print("6. Exit")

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
                print("Name:", student["name"])
                print("Roll Number:", student["roll_no"])
                print("CGPA:", student["cgpa"])
                print("Subjects:", ", ".join(student["subjects"]))

        elif choice == "3":

            roll_no = input("Enter roll number to remove: ").strip().upper()
            if not roll_no:
                print("Roll number cannot be empty!")
                continue

            remove_student(roll_no)

        elif choice == "4":
            view_students()

        elif choice == "5":
            save_students()

        elif choice == "6":
            print("Exiting Student Management System!")
            break

        else:
            print("Invalid choice! Please try again.")


if __name__ == "__main__":
    main()

