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

from helpers import apology, login_required, matric_check, course_code_check, checkdoublemark, get_distance, existence_check

# Generates a QR code
# https://github.com/lincolnloop/python-qrcode
import qrcode

# For reading uploaded csv files
import csv

import random2 as random
import string
import socket

db = SQL("sqlite:///attendance.db")

matric = '18/ENG05/056'
radius = existence_check('*', 'students', 'matric', matric)
# radius = db.execute(f"SELECT value FROM variables WHERE name='{'radius'}'")
print(radius)
for n in range(2):
    print(n)
