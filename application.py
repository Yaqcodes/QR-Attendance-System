import os
import re

from cs50 import SQL
import json
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for, make_response
from flask_bcrypt import Bcrypt
from flask_mail import Mail, Message
from flask_session import Session
from tempfile import mkdtemp
from werkzeug.exceptions import default_exceptions, HTTPException, InternalServerError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
import datetime

from helpers import apology, login_required, matric_check, checkdoublemark, get_distance, existence_check, is_admin

# Generates a QR code
# https://github.com/lincolnloop/python-qrcode
import qrcode

# For reading uploaded csv files
import csv

import random
import string
import socket


# Configure application
app = Flask(__name__)

# Ensure templates are auto-reloaded
app.config["TEMPLATES_AUTO_RELOAD"] = True
socket.gethostbyname("")

# Ensure responses aren't cached
@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_FILE_DIR"] = mkdtemp()
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
#webver app.config['UPLOAD_FOLDER'] = "abuad-qr-attendance/static/uploads/"
#webver upload_folder = "abuad-qr-attendance/static/uploads"
app.config['UPLOAD_FOLDER'] = "static/uploads/"
upload_folder = "static/uploads"
app.config['MAX_CONTENT_PATH'] = 15000
Session(app)

app = Flask(__name__)
app.config['SECRET_KEY'] = '5791628bb0b13ce0c676dfde280ba245'
bcrypt = Bcrypt(app)
app.config['MAIL_SERVER'] = 'smtp.googlemail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('EMAIL_USER')
app.config['MAIL_PASSWORD'] = os.environ.get('EMAIL_PASS')
mail = Mail(app)

# Configure CS50 Library to use SQLite database
#webver db = SQL("sqlite:///abuad-qr-attendance/attendance.db")
db = SQL("sqlite:///attendance.db")



#TODO: make environment variable ✅
# This variable represents the maximum time a link can stay valid
VALID_TIME = int(db.execute('SELECT value FROM variables WHERE name = :name', name='valid_time')[0]['value'])
# Maximum allowable attendance marking radius, used in mark()
RADIUS = int(db.execute('SELECT value FROM variables WHERE name = :name', name='radius')[0]['value'])
# cookie_timeout, used in mark()
COOKIE_TIMEOUT = int(db.execute('SELECT value FROM variables WHERE name = :name', name='cookie_timeout')[0]['value'])

# domain of website
domain = "yaqcodes.pythonanywhere.com"


@app.route("/")
@login_required
def index():
    # TODO: change this to work with a users table
    # Make sure to store the role in session
    rows = db.execute("SELECT id FROM students WHERE id = :sid",
                      sid=session["user_id"])
    if not rows:
        rows = db.execute(
            "SELECT id FROM staff WHERE id = :tid", tid=session["user_id"])
        if not rows:
            return redirect("/login")
        else:
            return redirect("/courses")
    else:
        return redirect("/attendedgroup")


@app.route("/admin")
@login_required
def admin():
    """Display admin functions"""
    # TODO: alter admin sql to work with new users db table
    
    if session["role"] == 'admin':
        return render_template("admin.html")
    else:
        return apology("You do not have access to this page!", 403)


@app.route("/password", methods=["GET", "POST"])
@login_required
def password():
    """Allow the user to make a password change"""

    if request.method == "GET":
        return render_template("password.html")

    else:
        # Determine whether the user is a student or teacher ✅
        # TODO: Replace student_rows and teacher_rows with cached role call ✅

        # Get old password hash
        # TODO: change this to reflect new user role system ✅
        if session['role'] == 'student':
            old_hash = db.execute(
                "SELECT hash FROM students WHERE id = :id", id=session["user_id"])
        else:
            # admin or staff
            old_hash = db.execute(
                "SELECT hash FROM staff WHERE id = :id", id=session["user_id"])

        # Get entered details
        old = request.form.get("old")
        new = request.form.get("new")
        confirm = request.form.get("confirm")

        # Error flash for empty field
        # TODO: Put all this in a different function in helpers.py
        # TODO: Make all this client side
        if not old:
            flash("Enter old password", "error")
            return render_template("password.html")
        elif not new:
            flash("Enter new password", "error")
            return render_template("password.html")
        elif not confirm:
            flash("Enter password confirmation", "error")
            return render_template("password.html")

        elif len(new) < 8:
            flash("Password must be at least 8 characters", "error")
            return render_template("password.html")

        # Ensure that passwords match
        if confirm != new:
            flash("Passwords do not match!", "error")
            return render_template("password.html")

        # Ensure old and new passwords are not the same
        elif old == new:
            flash("New password too similar to the new one", "error")
            return render_template("password.html")

        # Ensure old password is correct
        elif not check_password_hash(old_hash[0]["hash"], old) and len(old_hash[0]["hash"]) != 0:
            # second condition in above statement is for when there is no hash in the case of resetting a password
            flash("Old password is invalid!", "error")
            return render_template("password.html")

        else:
            # Generate new password hash
            hash = generate_password_hash(new)
            # TODO: reflect new user role system
            if session['role'] == 'student':
                db.execute("UPDATE students SET hash = :hash WHERE id = :id",
                            hash=hash, id=session["user_id"])
            elif session['role'] == 'staff' or session['role'] == 'admin':
                db.execute("UPDATE staff SET hash = :hash WHERE id = :id",
                            hash=hash, id=session["user_id"])
            else:
                return apology("An unknown error occurred", 500)

            # Flash success
            flash("Password successfully changed!", "success")
            return redirect("/")


@app.route("/passwordreset", methods=['GET', 'POST'])
def reset_password():
    if request.method == 'GET':
        return render_template("passwordreset.html")
    else:
        #  this means 'if the link has been verified' 
        if 'hash' in session:
            if session['time'] + datetime.timedelta(minutes=VALID_TIME) < datetime.datetime.now():
                return render_template("resetrequest.html")
            old_hash = session['hash'][0]['hash']
            #  TODO: REWRITE THIS USING SAVED USER DETAILS
            user_type = session['user_type']
            # THIS IS ALL SUPPOSED TO BE JS
            new = request.form.get("new")
            confirm = request.form.get("confirm")
            if not new:
                flash("Enter new password", "error")

                return render_template("passwordreset.html")
            elif not confirm:
                flash("Enter password confirmation", "error")
                return render_template("passwordreset.html")

            elif len(new) < 8:
                flash("Password must be at least 8 characters", "error")
                return render_template("passwordreset.html")

            # Ensure that passwords match
            if confirm != new:
                flash("Passwords do not match!", "error")
                return render_template("passwordrequest.html")
            new_hash = generate_password_hash(new)
            db.execute(f"""UPDATE {user_type} 
                            SET hash = '{new_hash}'
                            WHERE hash = :hash """, hash=old_hash)

            flash('Password changed successfully', 'primary')
            return render_template("login.html")
        else:
            flash("Access denied!", "error")
            return render_template("resetrequest.html")



@app.route("/verify/<link>", methods=['GET', 'POST'])
def link_verification(link):
    """This is going to collect the link received, check validity against the database
        and test it against the current time given the time stored in the database
        If the timedelta is less than the allotted amount, then it will forward us to the resetpassword page else it will
        flash 'link invalid' and take us back to the reset request page"""
    #valid time in minutes pls
    # I need a variable to tell the reset_password whether the person is a student or a teacher
    # I am aware that this is ineffective but I want it to just work for now
    user_type = "students"
    stored_link = db.execute("SELECT * FROM links WHERE link = :link", link=link)
    if len(stored_link) == 0:
        return apology("You do not have access to this page!", 403)
    # delta is an important variable that represents the validity of a link
    delta = datetime.timedelta(minutes=VALID_TIME)
    # TODO: implement this better 
    """This marks the start of a battle with datetime that I lost"""
    pattern = re.compile(r"(\d\d)/(\d\d)/(\d\d\d\d) (\d\d):(\d\d):(\d\d)")
    match = re.match(pattern, stored_link[0]['time'])
    groups = list(match.groups())
    saved_date = datetime.datetime(int(groups[2]),int(groups[0]),int(groups[1]),int(groups[3]),int(groups[4]),int(groups[5]))
    """This marks the end of that battle with me using re instead. A better implementation will be using 'strptime' """
    # if the previous time plus 15 minutes are less than the time now it means we're within the alloted time
    if (saved_date + delta) > datetime.datetime.now():
        # this finds the hash associated with the given email
        # TODO: REDO USING USER SYSTEM
        hash = db.execute("SELECT hash FROM students WHERE email = :email", email=stored_link[0]['email'])
        if len(hash) == 0:
            hash = db.execute(
                "SELECT hash FROM staff WHERE email = :email", email=stored_link[0]['email'])
            user_type = "staff"
        # if you have checked both staff and students then email is not registered
        if len(hash) == 0:
            flash('The email provided is invalid', 'info')
            return render_template("resetrequest.html")
        session['hash'] = hash
        session['time'] = saved_date
        session['user_type'] = user_type
        return redirect("/passwordreset")
    else:
        flash('Link expired', "error")
        return render_template('resetrequest.html')


def generate_link(email):
    """ This is going to recieve a hash, it is going to then create a random link using the current time and store these in a table
        called 'links'. It returns the link"""
    characters = list(string.ascii_lowercase + string.ascii_uppercase + string.digits)
    link = ''
    current_date = datetime.datetime.now().strftime("%m/%d/%Y %H:%M:%S")

    for i in range(64):
        link += random.choice(characters)
    db.execute(f"""INSERT INTO links VALUES ('{link}','{current_date}','{email}')""")
    return link
    

def send_reset_email(email):
    # we need an email for the application, this works...for now
    app.config['MAIL_SERVER']='smtp.gmail.com'
    app.config['MAIL_PORT'] = 465
    app.config['MAIL_USERNAME'] = 'yusufnajlawal@gmail.com'
    # TODO: Password must be an environment variable
    app.config['MAIL_PASSWORD'] = "jjhkhvlnqnrizgbq"
    app.config['MAIL_USE_TLS'] = False
    app.config['MAIL_USE_SSL'] = True
    mail = Mail(app)
    msg = Message('Password Reset Request',
                  sender='yusufnajlawal@gmail.com',
                  recipients=[email])
    link = generate_link(email)
    msg.body = f'''To reset your password, visit the following link:
    {request.host_url}verify/{link}
    This link is only valid for {VALID_TIME} minutes.

If you did not make this request then simply ignore this email and no changes will be made.
'''
    mail.send(msg)
    return "sent"


@app.route("/reset_password", methods=['GET', 'POST'])
def reset_request():
    if request.method == "GET":
        return render_template("resetrequest.html")
    else:
        send_reset_email(request.form.get('email'))
        flash('An email has been sent with instructions to reset your password.', 'primary')
        return render_template('login.html')


@app.route("/attendedtime")
@login_required
def attendedtime():
    """Display classes that the student has attended singly in chronological order"""

    # Condition to display student data, 0 if there is no data to display. 1 if there is

    if session['role'] != 'student':
        flash("You are not a student!", 'error')
        return redirect("/")

    # TODO: remove this attended variable, make the template show 'no courses' if rows is empty using {% empty %} tag
    attended = 0

    rows = db.execute(
        "SELECT course, code, time FROM attendance JOIN courses ON attendance.course_id = courses.id WHERE student_id = :id ORDER BY time DESC",
        id=session["user_id"])

    # Get student's name
    name_row = db.execute(
        "SELECT name FROM students WHERE id = :id", id=session["user_id"])
    names = name_row[0]["name"]
    names = names.split(" ")
    first = names[1]

    # Notify if student has not attended any classes
    if len(rows) == 0:
        message = "You have not attended any classes!"
        data = [[]]
    else:
        message = "You have attended:"
        attended = 1
        data = db.execute(
            "SELECT name, matric, department FROM students WHERE id = :id", id=session["user_id"])

    return render_template("attendedtime.html", rows=rows, message=message, data=data[0], attended=attended,
                           first=first)


@app.route("/attendedgroup")
@login_required
def attendedgroup():
    """Display classes that the student has attended for each course"""


    if session['role'] != 'student':
        flash("You are not a student!", 'error')
        return redirect("/")

    # Condition to display student data
    attended = 0

    rows = db.execute(
        "SELECT course, code, time FROM attendance JOIN courses ON attendance.course_id = courses.id WHERE student_id = :id ORDER BY time DESC",
        id=session["user_id"])

    # Times is a dictionary of arrays to display classes attended grouped by course {course: [course, times, classes_attended]}
    times = dict()

    # Initialise arrays
    for row in rows:
        times[row["course"]] = []

    # Populate times
    for row in rows:
        times[row["course"]].append(row["time"])

    # Insert course name and number of classes attended
    for course in times:
        code_row = db.execute(
            "SELECT code FROM courses WHERE course LIKE :name", name=course)
        code = code_row[0]["code"]
        times[course].insert(0, len(times[course]))
        times[course].insert(0, course)
        times[course].insert(1, code)

    # Get student's name
    name_row = db.execute(
        "SELECT name FROM students WHERE id = :id", id=session["user_id"])
    names = name_row[0]["name"]
    names = names.split(" ")
    first = names[1]

    # Notify if student has not attended any classes
    if len(rows) == 0:
        message = "You have not attended any classes!"
        data = [[]]
    else:
        message = "You have attended:"
        attended = 1
        data = db.execute(
            "SELECT name, matric, department FROM students WHERE id = :id", id=session["user_id"])

    return render_template("attendedgroup.html", rows=rows, message=message, data=data[0], attended=attended,
                           first=first, times=times)


@app.route("/admin/inserted")
@login_required
def inserted():
    """Display results of student data insertion"""

    return redirect("/insert")



@app.route("/admin/insert", methods=["GET", "POST"])
@login_required
def insert():
    """Insert student data into database (administrator access only)"""

    if request.method == "GET":
        if session["role"] == 'admin':
            return render_template("insert.html")
        else:
            return apology("You do not have access to this page!", 403)

    else:
        f = request.files['file']

        # if user does not select file
        if f.filename == '':
            flash('No selected file', "error")
            return render_template("insert.html")

        # Save file to /static/uploads
        if f:
            filename = secure_filename(f.filename)
            f.save(os.path.join(upload_folder, filename))
        else:
            return apology("An unknown error occurred", 500)

        # Counts
        duplicate_count = 0
        added_count = 0
        student_count = 0

        # for testing duplicates
        matrics = []
        duplicates = 0
        ids = []

        students = db.execute("SELECT id, name FROM students")
        for row in students:
            ids.append(row["id"])

        # Open CSV file
        try:
            file = f"{upload_folder}/{filename}"
            with open(file, "r") as csvfile:
                reader = csv.DictReader(csvfile)

                try:
                    for row in reader:
                        student_count += 1
                        name = row["Name"]
                        matric = row["Matric"]

                        # MATRIC FORMAT CHECK -- USE REGULAR EXPRESSIONS
                        sid = matric.replace("/", "")
                        sid = sid.upper()

                        password = "password"
                        hash = generate_password_hash(password)

                        # Test for duplicates(Display)
                        if sid in ids:
                            duplicates = 1
                            duplicate_count += 1
                            matrics.append((matric, name))

                        else:
                            ids.append(sid)

                            db.execute(
                                "INSERT INTO students (id, name, matric, hash) VALUES(:sid, :name, :matric, :hash)",
                                sid=sid, name=name, matric=matric, hash=hash)
                            added_count += 1

                except KeyError:
                    flash("Upload a valid student data file!", "error")
                    return render_template("insert.html")

            # Close csv file
            csvfile.close()

            flash("Student Data file successfully uploaded!", "success")
            return render_template("inserted.html", student_count=student_count, added_count=added_count,
                                   duplicate_count=duplicate_count, matrics=matrics, duplicates=duplicates)

        except IOError:
            return apology("Failed to read file", 500)


@app.route("/admin/newstudent", methods=["GET", "POST"])
@login_required
def newstudent():
    """Register new student into database (administrator access only)"""

    if request.method == "GET":
        if session["role"] == 'admin':
            return render_template("newstudent.html")
        else:
            return apology("You do not have access to this page!", 403)

    else:
        """"
        Implement all the checks on the client side
        """
        # Ensure that a name is entered
        name = request.form.get("name")
        if not name:
            # Ensure a name is entered
            flash("You must enter a name", "error")
            return render_template("newstudent.html")

        # Ensure that a matric number is entered
        matric = request.form.get("matric")
        if not matric:
            # Ensure a matric number is entered
            flash("You must enter a Matric Number", "error")
            return render_template("newstudent.html")
        matric = matric.upper()

        # Ensure that an email address is entered
        email = request.form.get("email")
        if not email:
            flash("Enter an e-mail address", "error")
            return render_template("newstudent.html")

        # MATRIC CHECK --> USE REGULAR EXPRESSIONS
        # Ensure format of matric is correct
        if not matric_check(matric):
            flash("Please enter a valid Matric Number!", "error")
            return render_template("newstudent.html")

        dept = request.form.get("dept")
        level = request.form.get("level")

        # rows is an array of all the rows in the users table with the username entered
        rows = db.execute(
            "SELECT * FROM students WHERE matric LIKE :matric", matric=matric)
        if len(rows) != 0:
            # Ensure not more than one user can have the same Matric Number
            flash("This Matric Number is already in use!", "error")
            return render_template("newstudent.html")

        # Generate password hash
        hash = generate_password_hash("password")

        # Ensure that an email address is entered
        email = request.form.get("email")
        if not email:
            flash("Enter an e-mail address", "error")
            return render_template("newstudent.html")

        # MATRIC FORMAT CHECK -- USE REGULAR EXPRESSIONS
        # new student id

        id = matric

        # Insert new user details into database
        db.execute(
            "INSERT INTO students (id, name, matric, department, level, email, hash) VALUES (:id, :name, :matric, :dept, :level, :email, :hash)",
            id=id, name=name, matric=matric, dept=dept, level=level, email=email, hash=hash)

        flash("Student account created", "success")
        return redirect(url_for("index"))


@app.route("/admin/newcourse", methods=["GET", "POST"])
@login_required
def newcourse():
    """Enter a new course into database (administrator access only)"""

    if request.method == "GET":
        if session["role"] == 'admin':
            return render_template("newcourse.html")
        else:
            return apology("You do not have access to this page!", 403)

    else:
        name = request.form.get("name")
        if not name:
            # Ensure a name is entered
            flash("You must enter a name", "error")
            return render_template("newcourse.html")

        code = request.form.get("code")
        code = code.upper()

        # Ensure course code does not already exist
        # TODO: USE THE NEWLY CREATED existence_check() function to implement this✅
        course_exists = existence_check('code', 'courses', 'code', code)
        if course_exists:
            if course_exists[0]["code"]:
                flash("Course code already taken!", "error")
                return render_template("newcourse.html")

        if not code:
            # Ensure a course code is entered
            flash("You must enter a course code", "error")
            return render_template("newcourse.html")

        # COURSE CODE FORMAT CHECK --> USE REGULAR EXPRESSIONS
        # NOTICE!
        # I am deleting your elif clauses because they are redundant.
        #  The regular expression will deal with all those cases

        # Insert new course into database
        db.execute("INSERT INTO courses (course, code) VALUES (:course, :code)",
                   course=name, code=code)

        flash("Course created!", "success")
        return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register student"""
    if request.method == "GET":
        return render_template("register.html")
    else:
        matric = request.form.get("matric")
        # TODO: Implement this using client side functions.
        if not matric:
            # Ensure a matric is entered
            flash("You must enter a matric number", "error")
            return render_template("register.html")
        matric = matric.upper()

        email = request.form.get("email")
        if not email:
            # Ensure a matric is entered
            flash("You must enter an email address", "error")
            return render_template("register.html")

        # MATRIC NUMBER FORMAT CHECK --> USE REGULAR EXPRESSIONS
        # Ensure format of matric is correct
        if not matric_check(matric):
            flash("Please enter a valid Matric Number!", "error")
            return render_template("register.html")

        dept = request.form.get("dept")
        level = request.form.get("level")
        name = request.form.get("name")

        # Ensure matric number exists
        # TODO: USE THE existence_check() function to do this instead✅
        matric_exists = existence_check('*', 'students', 'matric', matric)
        if len(matric_exists) == 0:
            # Ensure not more than one user can have the same username
            return apology("Student not in database!")

        # Update student data
        db.execute("UPDATE students SET name = :name, email = :email, department = :dept, level = :level WHERE matric LIKE :matric",
                   dept=dept, level=level, matric=matric, email=email, name=name)

        flash("Registration completed", "success")
        return redirect("/")


@app.route("/admin/staffregister", methods=["GET", "POST"])
def staffregister():
    """Register teacher"""
    if request.method == "GET":
        return render_template("staffregister.html")
    else:
        name = request.form.get("name")
        username = request.form.get("username")

        if not name:
            # Ensure a name is entered
            flash("You must enter a name", "error")
            return render_template("staffregister.html")

        if not username:
            # Ensure a username is entered
            flash("You must enter a username", "error")
            return render_template("staffregister.html")

        # rows is an array of all the rows in the users table with the username entered
        names = db.execute(
            "SELECT * FROM staff WHERE name LIKE :name", name=name)
        users = db.execute(
            "SELECT * FROM staff WHERE username LIKE :username", username=username)

        if len(names) != 0:
            # Ensure each member of staff can have only one account
            return apology("This member already has an account!")

        if len(users) != 0:
            # Ensure not more than one user can have the same username
            flash("This username has already been taken", "error")
            return render_template("staffregister.html")

        password = request.form.get("password")
        if not password:
            # Ensure that a password is entered
            flash("You must enter a password", "error")
            return render_template("staffregister.html")

        if len(password) < 8:
            flash("Password must be at least 8 characters", "error")
            return render_template("staffregister.html")

        confirmation = request.form.get("confirmation")
        if not confirmation:
            # Ensure that the confirmation password is enetered
            flash("Enter password confirmation", "error")
            return render_template("staffregister.html")
        elif confirmation != password:
            # Ensure that the passwords match
            flash("Passwords do not match!", "error")
            return render_template("staffregister.html")

        # Generate password hash
        hash = generate_password_hash(password)

        # Ensure that a starting balance is entered
        email = request.form.get("email")
        if not email:
            flash("Enter an e-mail address", "error")
            return render_template("staffregister.html")

        # Insert new user details into database
        db.execute("INSERT INTO staff (name, username, email, hash) VALUES (:name, :username, :email, :hash)",
                   name=name, username=username, email=email, hash=hash)

        flash("Staff account created", "success")
        return render_template("stafflogin.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log student in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # TODO: Use js client side checks 
        # Ensure username was submitted
        if not request.form.get("matric"):
            flash("Enter your Matric Number!", "error")
            return render_template("login.html")

        # Ensure password was submitted
        elif not request.form.get("password"):
            flash("Enter your password!", "error")
            return render_template("login.html")

        # Query database for matric number
        matric = request.form.get("matric")

        # Ensure format of matric is correct
        if not matric_check(matric):
            flash("Please enter a valid Matric Number!", "error")
            return render_template("login.html")

        rows = db.execute("SELECT * FROM students WHERE matric LIKE :matric",
                          matric=matric)

        # Student not listed in database
        if not rows:
            flash("Student not listed in database, contact admin!", "error")
            return render_template("login.html")

        '''# To reset user password, delete hash from database
        if not rows[0]["hash"]:
            # Remember which user has logged in
            session["user_id"] = rows[0]["id"]
            return redirect("/password")'''

        # Ensure username exists and password is correct
        if not check_password_hash(rows[0]["hash"], request.form.get("password")):
            flash("Invalid matric and/or password!", "error")
            return render_template("login.html")

        # Remember which user has logged in
        # TODO: Store cached variables here
        session["user_id"] = rows[0]["id"]
        session["role"] = 'student'

        # Ensure student has completed registration
        # TODO: registration_complete() function detects if any field in the student table is empty
        dept_row = db.execute(
            "SELECT department FROM students WHERE matric LIKE :matric", matric=matric)
        if not dept_row[0]["department"]:
            flash("Please complete registration before proceeding!", "primary")
            return render_template("register.html")

        # Redirect user to student's attendance page
        flash("Logged in!", "primary")
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/stafflogin", methods=["GET", "POST"])
def stafflogin():
    """Log student in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":

        # Ensure username was submitted
        # TODO: client side input field check
        if not request.form.get("username"):
            flash("You must provide a valid username/e-mail", "error")
            return render_template("stafflogin.html")

        # Ensure password was submitted
        elif not request.form.get("password"):
            flash("You must enter a password", "error")
            return render_template("stafflogin.html")

        # Query database for username/email
        user_exists = existence_check('*', 'staff', 'username', request.form.get("username"))
        if not user_exists:
            user_exists = existence_check('*', 'staff', 'email', request.form.get("username"))

        # TODO: existence_check()✅
        if not user_exists:
            flash("Invalid username and/or password!", "error")
            return render_template("stafflogin.html")

        # To reset user password, delete hash from database
        if not user_exists[0]["hash"]:
            # Remember which user has logged in
            session["user_id"] = user_exists[0]["id"]
            return redirect("/password")

        # Ensure username exists and password is correct
        if len(user_exists) != 1 or not check_password_hash(user_exists[0]["hash"], request.form.get("password")):
            flash("Invalid username and/or password!", "error")
            return render_template("stafflogin.html")

        # Remember which user has logged in
        # TODO: Store chached data here
        session["user_id"] = user_exists[0]["id"]
        if is_admin(user_exists[0]["id"]):
            session["role"] = 'admin'
        else:
            session["role"] = 'staff'

        # Redirect user to staff's courses page
        return redirect("/courses")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("stafflogin.html")


@app.route("/courses")
@login_required
def courses():
    """Display the courses that a teacher teaches"""

    # Get teacher's id
    #✅ TODO: store and retrieve this from cache
    if session['role'] == 'student':
        flash("You are not a member of staff!", 'error')
        return redirect("/")
    staff_id = session['user_id']

    message = "Your Courses"

    # Get courses that teacher teaches along with state
    # state = 0: Not Collecting Attendance
    # state = 1: Collecting Attendance
    rows = db.execute(
        "SELECT teacher_id, course_id, course, code, state FROM courses INNER JOIN teachers ON courses.id = "
        "teachers.course_id WHERE teacher_id = :id", id=staff_id)

    # If the teacher does not have any courses yet, do not include the remove button
    if not rows:
        message = "You do not have any courses yet!"

    length = len(rows)

    return render_template("courses.html", rows=rows, message=message, length=length)


@app.route("/changestate/<teacher_id>/<course_id>/<state>", methods=["POST"])
@login_required
def changestate(teacher_id, course_id, state):
    """Change the state of a teacher's course"""

    if int(state) == 0:
        new_state = 1
    else:
        new_state = 0

    db.execute("UPDATE teachers SET state = :s WHERE teacher_id = :tid AND course_id = :cid",
               s=new_state, tid=teacher_id, cid=course_id)

    return redirect(url_for("courses"))


@app.route("/courses/add", methods=["GET", "POST"])
@login_required
def add():
    """Allow a teacher to add courses that he teaches"""

    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")
        return render_template("add.html")

    else:
        # Code of course to be added
        code = request.form.get("code")

        # Get added course's id
        course_exists = existence_check('id', 'courses', 'code', code)

        # Ensure course exists
        # TODO: existence_check()✅
        if not course_exists:
            flash("This course does not exist yet!", "error")
            return render_template("add.html")
        else:
            course_id = course_exists[0]["id"]

        # Ensure teacher does not already have this course
        check = db.execute("SELECT course_id FROM teachers WHERE teacher_id = :teacher_id AND course_id = :course_id",
                           teacher_id=session["user_id"], course_id=course_id)

        if len(check) > 0:
            flash("You already coordinate this course!", "error")
            return render_template("add.html")

        else:
            # Add the new course to the teacher table as a course that he/she teaches
            db.execute(
                "INSERT INTO teachers (course_id, teacher_id) VALUES (:course_id, :teacher_id)", course_id=course_id,
                teacher_id=session["user_id"])

    flash("Course successfully added!", "success")
    return redirect("/")


@app.route("/courses/remove", methods=["GET", "POST"])
@login_required
def remove():
    """Allow the teacher to remove a course that he/she may no longer teach"""

    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")\

        # Get list of courses that the teacher teaches
        rows = db.execute(
            "SELECT course, code FROM courses JOIN teachers ON courses.id = teachers.course_id WHERE teacher_id = :id",
            id=session["user_id"])

        return render_template("remove.html", rows=rows)

    else:

        # Get name of course to be removed
        code = request.form.get("code")

        # Get the id of the course to be added
        course_exists = existence_check('id', 'courses', 'code', code)

        # Ensure course exists
        # TODO: existence_check()✅
        if not course_exists:
            flash("This course does not exist yet!", "error")
            return render_template("remove.html")
        else:
            course_id = course_exists[0]["id"]

        # Ensure it is a course the teacher teaches
        check = db.execute("SELECT course_id FROM teachers WHERE course_id = :cid AND teacher_id = :tid",
                           cid=course_id, tid=session["user_id"])

        if len(check) == 0:
            flash("You do not teach this course!", "error")
            return render_template("remove.html")

        else:
            # Remove course from list of courses that teacher teaches
            db.execute(
                "DELETE FROM teachers WHERE teacher_id = :teacher_id AND course_id = :course_id",
                teacher_id=session["user_id"], course_id=course_id)

    flash("Course successfully removed!", "success")
    return redirect("/")


@app.route("/mark/<course_id>/<matric>/<teacher_id>", methods=["GET", "POST"])
def mark(course_id, matric, teacher_id):
    """Mark Attendance for a course
    type 1 -- general qr code with known course code, matric = 0
    type 2 -- unique qr code unknown course code (i.e 0), known student
    """

    # set time limit for which a student will be allowed to mark attendance again for the same class,
    # a typical AUN Class lasts 105 minutes
    # TODO: store time_limit in database under variables ✅
    time_limit = COOKIE_TIMEOUT   # set_cookies.max_age takes seconds

    # Type 1 -- also covers for a case of unique attendance sheet for specific class where both cid and matric are
    # defined in qr

    # TYPE 1
    if int(course_id) != 0:
        # Get the code of the course
        course_row = db.execute(
            "SELECT code, course FROM courses WHERE id = :cid", cid=course_id)

        if not course_row:
            # TODO: throw error instead?
            course_code = "class"
            course_name = ""

        course_code = course_row[0]["code"]
        course_name = course_row[0]["course"]

    # TODO: remove all code for type two

    # Type 2
    message = ""
    if str(matric) != 0:
        # get first name
        sid = matric.upper()
        sid = sid.replace("/", "")
        name_row = db.execute(
            "SELECT name FROM students WHERE id LIKE :sid", sid=sid)
        if not name_row:
            first_name = sid
            message = "NOTE: Student not listed in database, see admin immediately to avoid losing attendance data"
        else:
            if not name_row[0]['name']:     # for demo, registered student with no name
                first_name = sid
            else:
                names = name_row[0]["name"]
                names = names.split()
                first_name = names[1]

    if request.method == "GET":

        # TYPE 1
        if str(matric) == "0":
            # Check if attendance has been enabled for course through its state
            state_row = db.execute(
                "SELECT state from teachers WHERE course_id=:cid AND teacher_id = :tid", cid=course_id, tid=teacher_id)
            if not state_row:
                flash("No teacher takes this course", "error")
                return redirect("/")
            state = state_row[0]["state"]
            if int(state) == 0:
                message = "NOT COLLECTING ATTENDANCE FOR THIS CLASS YET! ❌"
                return render_template("marked.html", message=message, state=state)

            first_name = ""
            return render_template("markattendance.html", code=course_code, matric=str(matric), cid=course_id,
                                   tid=teacher_id, name=first_name, course_name=course_name)

        # TYPE 2
        else:
            course_code = ""
            name_row = db.execute(
                "SELECT name FROM students WHERE id LIKE :matric", matric=matric)
            if not name_row:
                flash("Student not found in database!", "error")
                return redirect("/")
            return render_template("markattendance.html", code=course_code, matric=str(matric), cid=course_id,
                                   tid=session['user_id'], name=first_name)

    else:
        date = datetime.datetime.now()
        # Max allowable radius from venue in which students can mark attendance (meters)
        # TODO: store RADIUS as a database variable instead ✅

        # get venue location
        class_location_row = db.execute("SELECT location from teachers where course_id = :cid AND teacher_id = :tid", cid=course_id, tid=teacher_id)[0]['location']
        class_location = class_location_row.split(", ")

        # TYPE 1
        if str(matric) == "0":
            # Check if attendance has been enabled for course through its state
            course_exists = existence_check('state', 'teachers', 'course_id', course_id)
            if not course_exists:
                flash("No teacher takes this course", "error")
            if int(course_exists[0]['state']) == 0:
                message = "NOT COLLECTING ATTENDANCE FOR THIS CLASS YET! ❌"
                return render_template("marked.html", message=message, state=state)
            


            # Get student location and matric number
            sid = request.form.get("matric")
            student_location = request.form.get('location')
            if student_location:
                student_location = student_location.split(', ')
                if len(student_location) < 2:
                    # This means that the location failed to be found
                    flash("Ensure your location is on!", "error")
                    return redirect(f"/mark/{course_id}/0/{teacher_id}")

            else:
                flash("Ensure your location is on!", "error")
                return redirect(f"/mark/{course_id}/0/{teacher_id}")

            if sid:
                if not matric_check(sid):
                    flash("Please enter a valid Matric Number!", "error")
                    return redirect(f"/mark/{course_id}/0/{teacher_id}")
            else:
                flash("Please enter a Matric Number!", "error")
                return redirect(f"/mark/{course_id}/0/{teacher_id}")
            # TODO: duplicate check??
            if len(student_location) != 2:
                flash("Please enter coordinates!", "error")
                return redirect(f"/mark/{course_id}/0/{teacher_id}")
            elif get_distance(class_location, student_location) > RADIUS:
                flash(f"Ensure you are at class venue!\nDistance from class: {round(get_distance(class_location, student_location))}m", "error")
                return redirect(f"/mark/{course_id}/0/{teacher_id}")


            # NOTICE! No need, my school doesn't use this type of Id number

            sid = sid.replace("/", "")
            sid = sid.upper()

            # Get the code and name of the course
            course_row = db.execute(
                "SELECT code FROM courses WHERE id = :cid", cid=course_id)
            if not course_row:
                course_code = "class"
            else:
                course_code = course_row[0]["code"]

            # Get name of student
            name_row = db.execute(
                "SELECT name FROM students WHERE id LIKE :sid", sid=sid)
            if name_row[0]['name']:   # student registered with None name
                message = ""
                names = name_row[0]["name"]
                names = names.split()
                first_name = names[1]
            else:
                first_name = sid

            # prepare page response
            resp = make_response(render_template(
                "marked.html", course=course_code, name=first_name, message=message, state=1))

            # Check for double marking
            doublemark = checkdoublemark(request.cookies, course_id, sid)

            if not doublemark:
                # Flash and show distance (for debugging)
                # flash(f"Attendance Marked! Distance from class: {round(get_distance(class_location, student_location))}m", "success")
                # return redirect(f"/mark/{course_id}/0/{teacher_id}")
                resp.set_cookie(
                    f"{course_id}",
                    value=sid,
                    max_age=time_limit
                )
                db.execute("INSERT into attendance (student_id, course_id, time) VALUES (:sid, :cid, :time)",
                           sid=sid, cid=course_id, time=date)

            else:
                flash(doublemark[1], 'error')
                return redirect(f"/mark/{course_id}/0/{teacher_id}")

            flash(f"Attendance Marked!", "success")
            return resp

        # TODO: remove this portion of code
        else:
            course_code = request.form.get("code")
            # Get the id of the course to be added
            course_row = db.execute(
                "SELECT id FROM courses WHERE code LIKE :code", code=course_code)

            # Ensure course exists
            if not course_row:
                flash("This course does not exist yet!", "error")
                return redirect(f"/mark/0/{matric}/{teacher_id}")
            cid = course_row[0]["id"]
            sid = (str(matric)).upper()
            sid = sid.replace("/", "")

            # Check if attendance has been enables for course through its state
            state_row = db.execute(
                "SELECT state from teachers WHERE course_id=:cid", cid=cid)
            if not state_row:
                flash("No teacher takes this course", "error")
                return redirect("/")
            state = state_row[0]["state"]
            if int(state) == 0:
                message = "NOT COLLECTING ATTENDANCE FOR THIS CLASS YET! ❌"
                return render_template("marked.html", message=message, state=state)

            # get first name
            name_row = db.execute(
                "SELECT name FROM students WHERE id LIKE :matric", matric=matric.upper())
            if not name_row:
                first_name = sid
                message = "NOTE: Student not listed in database, see admin immediately to avoid losing attendance data"
            else:
                # for demo, registered student with None name
                if not name_row[0]['name']:
                    first_name = sid
                else:
                    message = ""
                    names = name_row[0]["name"]
                    names = names.split()
                    first_name = names[1]

            # prepare page response
            resp = make_response(render_template("marked.html", course=course_code.upper(), name=first_name, message=message,
                                                 state=state))

            # Check for double marking
            doublemark = checkdoublemark(request.cookies, str(cid), sid)

            if not doublemark:
                resp.set_cookie(
                    f"{cid}",
                    value=sid,
                    max_age=time_limit
                )

                db.execute("INSERT into attendance (student_id, course_id, time) VALUES (:sid, :cid, :time)",
                           sid=sid, cid=cid, time=date)

            else:
                flash(doublemark[1], 'error')
                return redirect(f"/mark/0/{sid}/{teacher_id}")

            flash(f"Attendance Marked!", "success")
            return resp


@ app.route("/generate", methods=["GET", "POST"])
@ login_required
def generate():
    """To generate a QR code for a class"""


    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")

        venues = db.execute(
        "SELECT venue_id, name FROM venues"
        )
        return render_template("generate.html", venues=venues)

    else:
        code = request.form.get("code")
        class_no = request.form.get("class")
        venue = request.form.get("venue")

        # Ensure the user enters a course code and class number and venue
        if int(venue) == 0:
            flash("Select a venue", "error")
            return redirect("/generate")
        elif not code:
            flash("Enter a course code", "error")
            return redirect("/generate")
        elif not class_no:
            flash("Enter a class number", "error")
            return redirect("/generate")

        # get venue location
        if int(venue) == 1000:
            location = request.form.get('location')
        else:
            location = db.execute("SELECT location from venues where venue_id = :v", v=venue)[0]['location']
            # latitude, longitude = location.split(", ")

        # Get the id of the course to be added
        course_row = db.execute(
            "SELECT id FROM courses WHERE code LIKE :code", code=code)

        # Ensure course exists
        if not course_row:
            flash("This course does not exist yet!", "error")
            return redirect("/generate")

        course_id = course_row[0]["id"]

        link = f"{domain}{url_for('mark', course_id=course_id, matric='0', teacher_id=session['user_id'])}"

        # Only teachers that teach the course should be able to create QR codes
        check = db.execute("SELECT course_id FROM teachers WHERE course_id = :cid AND teacher_id = :tid",
                           cid=course_id, tid=session["user_id"])

        if len(check) == 0:
            flash("You do not teach this course!", "error")
            return redirect("/generate")

        code = code.replace(" ", "_")

        name = f"{code}_{class_no}"
        #webver path = f"abuad-qr-attendance/static/images/qr/{name}.png"
        path = f"static/images/qr/{name}.png"
        img = qrcode.make(link)
        img.save(path)
        passed_path = f"static/images/qr/{name}.png"

        # Automatically set the state of the course to 1 (collect responses) and update class location
        db.execute("UPDATE teachers SET state = :s, location = :l WHERE teacher_id = :tid AND course_id = :cid", s=1,
                   l=location, tid=session["user_id"], cid=course_id)

        return render_template("qr.html", path=passed_path, course_id=course_id, teacher_id=session["user_id"], matric=0, url=link)


@ app.route("/qr", methods=["GET", "POST"])
@ login_required
def qr():
    """Display the generated QR code with an option to download"""

    return redirect("/generate")


@ app.route("/displayed", methods=["GET", "POST"])
@ login_required
def displayed():
    """Display the attendance for a certain course"""

    return redirect("/display")


@ app.route("/display", methods=["GET", "POST"])
@ login_required
def display():
    """Display the attendance for a certain course"""

    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")

        return render_template("display.html")

    else:
        # type is one of the return values. 1 for only matric entered (admin only), 2 otherwise
        type = 1
        matric = request.form.get("matric")
        matric = matric.upper()
        """subdata is a dictionary of matrics which are dictionaries mapped to two other dictionaries;
        data, containing student data for that matric and courses, containing and array of timestamps for the a course"""
        subdata = dict()

        # Display all student attendance (admin access only)
        # TODO: check cached data
        admin = db.execute("SELECT id FROM admin WHERE id = :id",
                           id=session["user_id"])

        # MATRIC NUMBER FORMAT CHECK -- USE REGULAR EXPRESSIONS
        # Ensure format of matric is correct if enetered at all
        if matric and not matric_check(matric):
            flash("Please enter a valid Matric Number!", "error")
            return render_template("display.html")

        code = request.form.get("code")
        code = code.upper()

        if not code:
            if not admin:
                flash("Enter a course code", "error")
                return render_template("display.html")

            # Display specific student attendace
            elif admin and matric:
                # Search database for matric number
                mat_test = db.execute("SELECT * FROM students WHERE matric LIKE :matric",
                                      matric=matric)
                if not mat_test:
                    flash("Matric Number does not exist", "error")
                    return render_template("display.html")

                rows = db.execute(
                    "SELECT name, matric, department, time, course FROM students JOIN attendance ON "
                    "attendance.student_id = students.id JOIN courses ON attendance.course_id = courses.id WHERE "
                    "matric LIKE :mat ORDER BY course DESC, time DESC",
                    mat=matric)

                # If student has no attendance
                if not rows:
                    message = f"{matric} has no attendance yet!"
                    attended = 0
                    return render_template("displayed.html", code=matric, rows=rows, message=message, attended=attended,
                                           subdata=subdata, type=type)

                # Initialise subdata
                for row in rows:
                    """subdata is a dictionary with matric number keys mapped to two dictionaries; one for the data of
                    that matric and the other has course names as keys mapped to an array of times attended"""
                    subdata[row["matric"]] = dict()
                    subdata[row["matric"]]["courses"] = dict()
                    subdata[row["matric"]]["data"] = {
                        "name": "",
                        "matric": "",
                        "department": ""
                    }

                for row in rows:
                    # first element before timestamps is name of course
                    subdata[row["matric"]]["courses"][row["course"]] = []
                    subdata[row["matric"]]["courses"][row["course"]].append(
                        row["course"])

                # populate subdata with timestamps
                for row in rows:
                    course = row["course"]
                    time = row["time"]
                    matric = row["matric"]
                    subdata[matric]["courses"][course].append(time)
                    subdata[matric]["data"]["name"] = row["name"]
                    subdata[matric]["data"]["matric"] = matric
                    subdata[matric]["data"]["department"] = row["department"]

                # append total number of classes attended (i.e length -1 bcs of name at beginning of list)
                for class_attended in subdata[matric]["courses"]:
                    total = len(subdata[matric]
                                ["courses"][class_attended]) - 1
                    subdata[matric]["courses"][class_attended].insert(
                        0, total)

                attended = 1
                type = 1
                message = f"Attendance for {matric}:"

                return render_template("displayed.html", code=matric, rows=rows, message=message, attended=attended,
                                       subdata=subdata, type=type)

            elif admin and not matric:
                flash("Enter Course Code or Matric Number", "error")
                return render_template("display.html")

        else:
            # Get entered course's id
            course_row = db.execute(
                "SELECT id FROM courses WHERE code LIKE :code", code=code)

            # Ensure that course exists
            if not course_row:
                flash("This course does not exist!", "error")
                return render_template("display.html")

            cid = course_row[0]["id"]

            # Ensure it is a course the teacher teaches
            check = db.execute("SELECT course_id FROM teachers WHERE course_id = :cid AND teacher_id = :tid",
                               cid=cid, tid=session["user_id"])

            if len(check) == 0:
                flash("You do not teach this course!", "error")
                return render_template("display.html")

            if not matric:
                rows = db.execute(
                    "SELECT name, matric, department, time FROM students JOIN attendance ON attendance.student_id = students.id WHERE course_id = :cid ORDER BY department DESC, matric ASC",
                    cid=cid)
                message = f"Attendance for {code}:"

            else:
                rows = db.execute(
                    "SELECT name, matric, department, time FROM students JOIN attendance ON attendance.student_id = students.id WHERE course_id = :cid AND matric LIKE :mat ORDER BY time DESC",
                    mat=matric, cid=cid)
                message = f"{matric} Attendance for {code}:"

            # Initialise times
            for row in rows:
                """subdata is a dictionary with matric number keys mapped to two dictionaries; one for the data of
                that matric and the other has course names as keys mapped to an array of times attended"""
                subdata[row["matric"]] = dict()
                subdata[row["matric"]]["courses"] = []
                subdata[row["matric"]]["data"] = {
                    "name": "",
                    "matric": "",
                    "department": "",
                    "total": 0
                }

            # populate subdata with timestamps
            for row in rows:
                time = row["time"]
                matric = row["matric"]
                subdata[matric]["courses"].append(time)
                subdata[matric]["data"]["name"] = row["name"]
                subdata[matric]["data"]["matric"] = matric
                subdata[matric]["data"]["department"] = row["department"]
                subdata[matric]["data"]["total"] += 1

            attended = 1
            type = 2
            if len(rows) == 0:
                if not matric:
                    message = f"There has been no attendance for {code} yet!"
                else:
                    message = f"{matric} has not attended {code} yet!"
                attended = 0

            return render_template("displayed.html", code=code, rows=rows, message=message, attended=attended,
                                   subdata=subdata, type=type)


@ app.route("/upload", methods=["GET", "POST"])
@ login_required
def upload():
    """Upload attendance csv file gotten from google forms submissions"""

    # app.config['UPLOAD_FOLDER'] = 'static/uploads'

    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")

        return render_template("upload.html")

    else:
        file = request.files['file']
        code = request.form.get("code")

        # Ensure code is entered
        if not code:
            flash("Enter a course code!", "error")
            return render_template("upload.html")

        # Get entered course's id
        course_row = db.execute(
            "SELECT id FROM courses WHERE code LIKE :code", code=code)
        # Ensure course exists
        if not course_row:
            flash("This course does not exist!", "error")
            return render_template("upload.html")

        # If course exists, retreive its id
        cid = course_row[0]["id"]

        # Ensure it is a course the teacher teaches
        check = db.execute("SELECT course_id FROM teachers WHERE course_id = :cid AND teacher_id = :tid",
                           cid=cid, tid=session["user_id"])

        if len(check) == 0:
            flash("You do not teach this course!", "error")
            return render_template("upload.html")

        # if user does not select file
        if file.filename == '':
            flash('No selected file', "error")
            return render_template("upload.html")

        # Save file to /static/uploads
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(upload_folder, filename))
        else:
            return apology("An unknown error occurred", 500)

        # Open CSV file
        try:
            file = f"{upload_folder}/{filename}"
            with open(file, "r") as csvfile:

                # Create DictReader
                reader = csv.DictReader(csvfile)

                try:
                    # Iterate over CSV file
                    for row in reader:

                        # Get matric number and time
                        matric = row["Matric Number"]
                        time = row["Timestamp"]

                        if not matric and time:
                            continue

                        # Get student id
                        id_row = db.execute(
                            "SELECT id FROM students WHERE matric LIKE :matno LIMIT 1", matno=matric)

                        # Skip students not in database
                        if len(id_row) == 0:
                            continue

                        sid = id_row[0]["id"]

                        db.execute(
                            "INSERT INTO attendance (student_id, course_id, time, ip) VALUES (:sid, :cid, :time, :ip)", sid=sid,
                            cid=cid, time=time[0:22], ip=0)

                except KeyError:
                    flash("Upload a valid student attendance file!", "error")
                    return render_template("upload.html")

            # Close csv file
            csvfile.close()

            flash("Attendance file successfully uploaded!", "success")
            return redirect("/")
        except IOError:
            return apology("Failed to read file", 500)


@ app.route("/requests", methods=["GET", "POST"])
def requests():
    if request.method == "GET":
        if session['role'] == 'student':
            flash("You are not a member of staff!", 'error')
            return redirect("/")
            
        student_requests = db.execute(
                "select student_id,requests.state,date,name,c.course,code,c.id as course_id,request_id from requests inner join teachers on teachers.course_id = requests.course inner join staff s on teachers.teacher_id = s.id inner join courses c on c.id = requests.course where teachers.teacher_id = :tid order by date desc",tid=session.get("user_id"))
        return render_template("requests.html", student_requests=student_requests)
    else:
        state = request.form.get("state")
        request_id = request.form.get("request_id")
        student_id = request.form.get("student_id")
        course_id = request.form.get("course_id")
        if state == "accepted":
            db.execute("UPDATE requests set state = :state where request_id = :request_id", state=state,request_id=request_id)
            db.execute("INSERT INTO attendance (student_id, course_id,time) VALUES (:student_id,:course_id,:time)", student_id=student_id,course_id=course_id,time=datetime.datetime.now())
            flash('Attendance request accepted', 'success')
            return redirect('requests')
        else:
            flash('Attendance request rejected', 'error')
            db.execute("UPDATE requests set state = :state where request_id = :request_id", state=state,request_id=request_id)
            return redirect('requests')


@ app.route("/attendance_request", methods=["GET", "POST"])
def attendance_request():
    if request.method == "GET":
        if session['role'] == 'student':
            return render_template("attendance_request.html")
        else: 
            return apology("You do not have access to this page", 403)
    else:
        # Get the course_code from the input field
        course_code = request.form['course_code']

        # Execute the SELECT query to retrieve the course
        course = db.execute("SELECT c.id,t.state FROM courses c inner join teachers t on c.id = t.course_id WHERE code LIKE :course_code", course_code=course_code)

        # If the course was not found, flash an error message
        if not course:
            flash('Error: course not found', 'error')
            return render_template("attendance_request.html")
            
        # course = course[0]

        # Loop through all teachers that teach the course
        for instance in course:
            if int(instance['state']) == 1:
                student_id = session.get("user_id")
                course_id = instance['id']
                sql = 'INSERT INTO requests (student_id, course, state) VALUES (:student_id, :course_id, "posted")'
                db.execute(sql,course_id=course_id,student_id=student_id)
                flash("Attendance requests successfully sent.", "success")
                return redirect("/")
        
        flash(f'Error: attendance closed for {course_code}', 'error')
        return render_template("attendance_request.html")


def errorhandler(e):
    """Handle error"""
    if not isinstance(e, HTTPException):
        e = InternalServerError()
    return apology(e.name, e.code)


# Listen for errors
for code in default_exceptions:
    app.errorhandler(code)(errorhandler)

# Run Flask
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8000, debug=True)

