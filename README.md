# abuad-qr-attendance

This is a web application that I developed to enhance the attendance-signing experience in my school.
The current system that the school uses for tracking student attendance involves the students passing around a hard copy of an attendance spreadsheet with the names and matriculation numbers (a form of student id) of all the students that registered for the class being attended. This system works, as it is what the school has used since its inception, although it comes with some problems. Most of which are inherent in physical document handling.

This web application works by incorporating Google Forms, Google Sheets, a SQL Database and a User Interface for Lecturers and Students.
To collect attendance, the lecturer may choose to generate a general QR code to be displayed for the entire class or print a QR code sheet with a unique code for each student using google sheets. Minimal knowledge on using google sheets is required.
 
The students sign attendance by scanning their unique QR code or the general one that the lecturer may choose to display. This code redirects them to a google forms link that automatically fills their matric number for them if their unique code is used. Although they will have to manually select their own matric numbers if a general code is used. The lecturer should make sure that the form collects only one response per user and lock the form after the class ends to ensure students sign attendance only while the class is being held. Minimal knowledge on using google forms is also required.
 
After the class, the lecturer is to download the form responses in .csv format and upload them via the web application. This automatically updates the database with the attendance for each student for that class.
 
  It should be noted that lecturers can only generate QR codes only for courses that they teach. The same applies when uploading attendance data and displaying the attendance for a course. Admins have access to all these features and can even display student complete student attendance (including all the courses the student offers) and can even enter new students into the database by accessing the "/new" and "/insert" routes to enter a single student or multiple students at once.
The database consists of seven tables. Namely;
-admin, a table containing the ids of staff with admin access.
-attendance, a table matching the id of a course attended to the student attending at the time of attendance
-courses, a table of the names of classes that students take
-sqlite_sequence
-staff, a table containing staff id, names and password hashes
-students, a table containing student names, matriculation numbers, and password hashes
-teachers, a table that matches the id of a lecturer to the id of courses that he/she teaches


It should be noted that this application does not store passwords for security purposes. But a hash of the password, using a werkzeug’s hash function.
For more information, visit https://werkzeug.palletsprojects.com/en/1.0.x/utils/