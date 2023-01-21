import os
import re
import requests
import urllib.parse

from flask import redirect, render_template, request, session
from math import radians, cos, sin, asin, sqrt
from functools import wraps
from cs50 import SQL
from datetime import datetime

# Configure CS50 Library to use SQLite database
#webver db = SQL("sqlite:///abuad-qr-attendance/attendance.db")
db = SQL("sqlite:///attendance.db")


def apology(message, code=400):
    """Render message as an apology to user."""

    def escape(s):
        """
        Escape special characters.

        https://github.com/jacebrowning/memegen#special-characters
        """
        for old, new in [("-", "--"), (" ", "-"), ("_", "__"), ("?", "~q"),
                         ("%", "~p"), ("#", "~h"), ("/", "~s"), ("\"", "''")]:
            s = s.replace(old, new)
        return s

    return render_template("error.html", top=code, bottom=escape(message)), code


def login_required(f):
    """
    Decorate routes to require login.

    http://flask.pocoo.org/docs/1.0/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function


def checkdoublemark(cookie, course_id, student_id):
    """Check for double attendance marking using user IP address and comparing the time
    A double mark can be a student marking twice or marking for themselves and another student
    - return False for no double mark i.e student is allowed to mark
    - return True (in the form of an integer depending on the error type) for double mark i.e student is not allowed to mark

    - return 1 for student trying to mark twice
    - return 2 for student trying to mark for another student
    - return 3 for student trying to mark twice on another device
    - return True for unknown but unauthorised case (not implemented)
    *** All integer returns are accompanied with a messge to be flashed in a tuple, (integer, message)"""

    # set time limit for which a student will be allowed to mark attendance again for the same class,
    # a typical AUN Class lasts 105 minutes
    time_limit = 2  # minutes
    # time_limit = timedelta(hours=1, minutes=45)

    current_time = datetime.now()
    current_hour = int(current_time.hour)
    current_minutes = int(current_time.minute)
    current_duration = (current_hour * 60) + current_minutes
    current_date = str(current_time.date())

    # Retrieve last attendance mark on the ip and course_id in question
    last_mark = db.execute("SELECT time FROM attendance WHERE student_id=:sid AND course_id=:cid ORDER BY time DESC "
                           "LIMIT 1", sid=student_id, cid=course_id)
    # Check if student is eligible to mark again (i.e no last mark or time_limit has elapsed)
    if last_mark:
        last_time = last_mark[0]["time"]
        last_hour = int(last_time[-8:-6])
        last_minutes = int(last_time[-5:-3])
        last_date = str(last_time[0:10])
        duration = (last_hour * 60) + last_minutes
    else:
        # First attendance mark for the course (no last mark)
        if f'{course_id}' in cookie.keys():
            # Don't allow repeated first marks on the same device
            return 2, "You cannot mark attendance for another student!"  # case 2
        # no doublemark where there is no last mark and no cookie for that course
        print("first false")
        return False

    # Consider cookie data to check double marking
    """The cookie serves as a dictionary that contains the most recent attendance mark data (course id and student id number)
    as key-value pairs, i.e course_id: matric.
    This dictionary is only updated (addition) when the student wants to mark attendance for a new course
    (with or without a different id number i.e for themselves or for another).
    The dictionary will not be updated (overwriting attempt) if the student wants to mark attendance for the same course.
    This case would constitute a double mark. The only time the dictionary will be updated (addition) with a mark of the same course
    is after time_limit has elapsed. By this time, the previous cookie key-value pair of the course in question will have expired"""

    # Cookie key-value pairs disappear after expiry. If we encounter a KeyError, it means time_limit must've elapsed
    if bool(cookie):  # returns False for an empty dict. i.e no cookies have been generated
        try:
            last_matric = cookie[f'{course_id}']
            if last_matric == student_id:
                return 1, "You have already marked attendance!"  # case 1
            else:
                return 2, "You cannot mark attendance for another student!"  # case 2
        except KeyError:
            # cookie key-value pair does not exist (anymore)

            if not last_mark:  # prevent same student marking again on a new device
                print('second false')
                return False

            # As long as time has passed or it is a new day, there is no double mark
            elif ((current_duration - duration) >= time_limit) or (
                    (current_duration - duration) < time_limit and current_date != last_date):
                print('third false')
                return False
            else:
                print('case 3a')
                return 3, "This student has already marked attendance!"  # case 3

    # No cookies have been generated yet (on current device). Assume last valid cookie has expired hence no double mark... YET
    else:
        # Consider the last attendance mark and if time limit has elapsed.
        # This is necessary in a case where a student attempts to mark for a second time on a new device

        # As long as time has passed, or it is a new day, there is no double mark
        if ((current_duration - duration) >= time_limit) or (
                (current_duration - duration) < time_limit and current_date != last_date):
            print('fourth false')
            return False
        else:
            print('case 3b')
            return 3, "This student has already marked attendance!"  # case 3


def matric_check(matric_no):
    pattern = re.compile(r"\d{2}/(ENG|MHS|SMS|SCI|LAW)\d{2}/\d{3}")
    match = re.match(pattern, matric_no.upper())
    if match:
        return True
    else:
        return False


def course_code_check(course_code):
    pattern = re.compile(r'\w\w\w\s\d\d\d')
    match = re.match(pattern, course_code)
    if match:
        return True
    else:
        return False

def get_distance(loc1, loc2):
    """Get the distance from loc1 to loc2
    where locn is a tuple of (latituden, longituden)"""
    lon1 = radians(float(loc1[1]))
    lon2 = radians(float(loc2[1]))
    lat1 = radians(float(loc1[0]))
    lat2 = radians(float(loc2[0]))

    # Haversine formula
    # Note!!! That this implementation may not work on another hemisphere, I assume that all coorginates gotten are North and East
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2

    c = 2 * asin(sqrt(a))

    # Radius of earth in kilometers.
    r = 6371

    # calculate the result in m
    return(c * r * 1000)

def existence_check(item, table, condition_name, condition_value):
    '''This function checks the database if a certain item exists
        It return True only if the item exists given the provided condition(s) and False in any other case'''
    # ENSURE THAT ALL ARGUMENTS ARE STRINGS, (condition_value may be string or integer)

    # Check for LIKE/==, multiple conditions, AND/OR
    try: 
        rows = db.execute(f"SELECT {item} FROM {table} WHERE {condition_name} LIKE '{condition_value}'")
    except RuntimeError:
        raise Exception('Ensure provided arguments are correct')

    if not rows:
        return False
    return rows

def is_admin(user_id):
    # determine whether a user has admin access
    # TODO: rewrite this to use cached data instead of making sql statements ✅
    admin = db.execute("SELECT user_id FROM users WHERE user_id = :id and role='admin' ",
                       id=user_id)

    if len(admin) == 0:
        return False
    return True
