# QR-Attendance-2.0

This is a web application that I developed to enhance the attendance-signing experience in my school.

The base version (1.0) was built on Flask (a python web development framework), Google Forms, Google Sheets and a SQLite Database.
To collect attendance, the lecturer may choose to generate a general QR code to be displayed for the entire class or print a QR code
sheet with a unique code for each student using google sheets. Minimal knowledge on using google sheets is required to create unique
QR Codes. The QR Codes link to a google form where the student submits a response. These responses are then to be downloaded by the
instructor and uploaded to the website for the students to be able to view.
In the version 2.0, dependency on Google Forms is completely circumvented. QR Codes link directly to the website where students mark their attendance if they are within range of the classroom.
attendance.
  
The database consists of seven tables. Namely;
-admin, a table containing the ids of staff with admin access.
-attendance, a table matching the id of a course attended to the student attending at the time of attendance with the ip address used.
-courses, a table of the names of classes that students take
-sqlite_sequence
-staff, a table containing staff id, names and password hashes
-students, a table containing student names, matriculation numbers, and password hashes
-teachers, a table that matches the id of a lecturer to the id of courses that he/she teaches and the "state" of each course. 


It should be noted that this application does not store passwords for security purposes. But a hash of the password, using a werkzeug’s hash function.
For more information, visit https://werkzeug.palletsprojects.com/en/1.0.x/utils/