# QR Attendance System 2.0

A production-ready, location-verified attendance tracking system that eliminates fraud through geolocation fencing and provides comprehensive workforce accountability for field operations.

![Mobile Login Interface](images/mobile-UI-Login.jpg)

---

## Overview

This system solves a critical problem in workforce management: **ensuring that attendance records reflect actual physical presence at designated locations**. Built for real-world deployment, this application was successfully used for an entire academic year and received institutional approval, demonstrating its reliability and robustness in production environments.

The system combines QR code technology with precise geolocation verification to create an attendance tracking solution that cannot be gamed. Workers must physically be at the designated location to mark attendance, making it impossible to clock in remotely or falsify presence records.

---

## The Problem It Solves

Traditional attendance systems suffer from a fundamental flaw: they cannot verify that a person is actually where they claim to be. This creates opportunities for:

- **Ghost attendance** 👻: Workers marking attendance without being present
- **Remote clock-ins** 📍: Attendance marked from unauthorized locations
- **Proxy marking** 🔄: One person marking attendance for multiple workers
- **Time theft** ⏰: Workers claiming to be at work when they're elsewhere

This system eliminates these vulnerabilities through location-based verification, ensuring that every attendance record corresponds to verified physical presence.

---

## Key Features

### 🔒 Anti-Fraud Geolocation Fencing

**The system's core security feature**: Workers cannot mark attendance unless they are physically within a 70-meter radius of the designated venue. The system uses the Haversine formula to calculate precise distances between the worker's GPS coordinates and the venue location, rejecting any attendance attempts made from outside the allowed perimeter.

![Geolocation Radius Visualization](images/Geolocation-Radius.png)

**How it works:**
- When generating a QR code, the administrator sets the exact GPS coordinates of the venue
- Workers scan the QR code and their device's GPS location is captured
- The system calculates the distance between the worker's location and the venue
- Attendance is only recorded if the worker is within the 70-meter radius
- If outside the radius, the system displays the exact distance and rejects the attendance mark

This geofencing technology makes it impossible for workers to mark attendance remotely or from unauthorized locations, providing farm managers and administrators with complete confidence in attendance records.

### 📊 Administrative Dashboard

The system includes a comprehensive dashboard for managers and administrators to:

- **View attendance records** by course/assignment or by individual worker
- **Export data** to CSV format for further analysis or payroll processing
- **Monitor attendance patterns** with detailed timestamps and location verification
- **Track individual performance** with per-worker attendance summaries
- **Generate reports** showing attendance grouped by assignment or chronological order

The dashboard provides both high-level overviews and granular detail views, allowing administrators to quickly identify attendance trends, verify worker presence, and make data-driven decisions about workforce management.

### ✅ Proven Reliability

This system was deployed in a production environment handling attendance tracking for multiple groups and hundreds of users. The system received institutional approval, demonstrating its ability to:

- Handle high-volume usage reliably 🚀
- Maintain data integrity over extended periods 📊
- Provide consistent performance under real-world conditions ⚡
- Scale to meet organizational needs 📈


### 🛡️ Multi-Layer Fraud Prevention

Beyond geolocation fencing, the system implements multiple layers of security:

1. **Double-marking prevention**: Workers cannot mark attendance twice for the same session, even across different devices
2. **Time-based restrictions**: Attendance windows are enforced to prevent marking outside designated periods
3. **Cookie-based validation**: Prevents repeated marking attempts within the same session
4. **Database-level checks**: Server-side validation ensures data integrity regardless of client-side manipulation

### 📱 QR Code-Based Workflow

The system uses QR codes to streamline the attendance process:

![QR Code Scanning Demo](images/Scanning-Demo.png)

- **One-time QR generation**: Administrators generate a unique QR code for each session/assignment
- **Quick scanning**: Workers simply scan the code with their mobile device
- **Automatic location capture**: GPS coordinates are automatically captured during the scan
- **Instant verification**: Attendance is verified and recorded in real-time

This approach eliminates manual data entry errors and speeds up the attendance process while maintaining security.

### 👥 Role-Based Access Control

The system supports three distinct user roles:

- **Workers**: Can mark attendance and view their own records
- **Managers/Administrators**: Can generate QR codes, view all attendance data, and manage assignments
- **System Administrators**: Full access including user management and system configuration

Each role has appropriate permissions, ensuring that sensitive data is only accessible to authorized personnel.

---

## How It Works

### For Workers

1. **Scan QR Code** 📱: When arriving at the designated location, workers scan the QR code displayed or provided by the administrator
2. **Location Verification** ✅: The system automatically captures GPS coordinates and verifies the worker is within the allowed radius
3. **Attendance Recorded** 📝: If location is verified, attendance is immediately recorded with a timestamp
4. **View Records** 👀: Workers can log in to view their personal attendance history

### For Administrators

1. **Set Up Venue** 📍: Define the GPS coordinates for the work location (either by selecting from a venue database or entering custom coordinates)
2. **Generate QR Code** 🎯: Create a unique QR code for the session/assignment
3. **Display QR Code** 📺: Share the QR code with workers (display on screen, print, or share digitally)
4. **Monitor Attendance** 📊: Use the dashboard to view real-time attendance records
5. **Export Data** 💾: Download attendance reports in CSV format for payroll or analysis

---

## Architecture Overview

The system is built using a **Flask-based web application** architecture, providing both web-based and mobile-friendly interfaces. The application follows a three-tier architecture:

### Presentation Layer
- **Web Interface**: Responsive HTML templates that work on desktop and mobile devices
- **QR Code Display**: Dynamic QR code generation and display
- **Dashboard Views**: Interactive tables and reports for viewing attendance data

### Business Logic Layer
- **Authentication System**: Secure login with password hashing (Werkzeug)
- **Geolocation Verification**: Distance calculation using the Haversine formula
- **Fraud Prevention Logic**: Multi-layer validation including double-marking checks and time restrictions
- **Session Management**: Secure session handling for authenticated users

### Data Layer
- **SQLite Database**: Lightweight, reliable database for storing all system data
- **Normalized Schema**: Well-structured tables for users, courses/assignments, attendance records, and venues
- **Data Integrity**: Foreign key relationships and validation ensure consistent data

---

## System Architecture Diagram

The following diagram illustrates the system's architecture, showing how components interact and data flows through the system:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE LAYER                          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────┐              ┌──────────────┐                        │
│  │   Workers    │              │ Administrators│                        │
│  │  (Mobile/Web)│              │   (Web UI)    │                        │
│  └──────┬───────┘              └──────┬───────┘                        │
│         │                              │                                 │
│         │ Scan QR Code                 │ Generate QR Code                │
│         │ View Attendance              │ View Dashboard                  │
│         │                              │ Export Reports                  │
│         └──────────────┬───────────────┘                                 │
│                        │                                                  │
└────────────────────────┼──────────────────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────┐      │
│  │                    Flask Web Application                       │      │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │      │
│  │  │   HTML       │  │   QR Code    │  │  JavaScript  │        │      │
│  │  │  Templates    │  │  Generator  │  │ Geolocation  │        │      │
│  │  └──────────────┘  └──────────────┘  └──────────────┘        │      │
│  └──────────────────────────────────────────────────────────────┘      │
│                                                                           │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        BUSINESS LOGIC LAYER                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    Flask Application Routes                       │   │
│  │                                                                   │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │   │
│  │  │  Authentication │  │  QR Processing   │  │  Attendance     │ │   │
│  │  │  & Session      │  │  & Generation    │  │  Management     │ │   │
│  │  │  Management     │  │                  │  │                 │ │   │
│  │  └──────────────────┘  └──────────────────┘  └─────────────────┘ │   │
│  │                                                                   │   │
│  │  ┌─────────────────────────────────────────────────────────────┐ │   │
│  │  │         Geolocation Verification Engine                     │ │   │
│  │  │  ┌──────────────────┐         ┌──────────────────┐         │ │   │
│  │  │  │  GPS Coordinate  │────────▶│  Haversine       │         │ │   │
│  │  │  │  Capture         │         │  Distance Calc    │         │ │   │
│  │  │  └──────────────────┘         └──────────────────┘         │ │   │
│  │  │                                                             │ │   │
│  │  │         ┌──────────────────────────────────────┐            │ │   │
│  │  │         │  Geofencing Validation               │            │ │   │
│  │  │         │  (70m radius check)                  │            │ │   │
│  │  │         └──────────────────────────────────────┘            │ │   │
│  │  └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                   │   │
│  │  ┌─────────────────────────────────────────────────────────────┐ │   │
│  │  │         Fraud Prevention Layer                               │ │   │
│  │  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │ │   │
│  │  │  │ Double-Mark  │  │ Time Window  │  │ Cookie-Based│      │ │   │
│  │  │  │  Prevention   │  │  Validation  │  │  Tracking   │      │ │   │
│  │  │  └──────────────┘  └──────────────┘  └──────────────┘      │ │   │
│  │  └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                   │   │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐ │   │
│  │  │  Data Validation │  │  Report          │  │  User           │ │   │
│  │  │  & Sanitization  │  │  Generation      │  │  Management     │ │   │
│  │  └──────────────────┘  └──────────────────┘  └─────────────────┘ │   │
│  │                                                                   │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                           │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           DATA LAYER                                    │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    SQLite Database                                 │   │
│  │                                                                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │   │
│  │  │   users      │  │  courses    │  │  attendance  │            │   │
│  │  │  (workers/   │  │  (assign-   │  │  (records    │            │   │
│  │  │   staff)     │  │   ments)    │  │   with       │            │   │
│  │  └──────────────┘  └──────────────┘  │   timestamps)│            │   │
│  │                                       └──────────────┘            │   │
│  │                                                                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │   │
│  │  │   venues     │  │  teachers   │  │  links       │            │   │
│  │  │  (locations  │  │  (admin-    │  │  (password   │            │   │
│  │  │   with GPS)  │  │   course    │  │   reset)     │            │   │
│  │  └──────────────┘  │   mapping)  │  └──────────────┘            │   │
│  │                    └──────────────┘                              │   │
│  │                                                                   │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SERVICES                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ┌──────────────┐              ┌──────────────┐                        │
│  │  Browser     │              │  Email       │                        │
│  │  Geolocation │              │  Service     │                        │
│  │  API         │              │  (SMTP)      │                        │
│  └──────────────┘              └──────────────┘                        │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

### Architecture Flow: Attendance Marking Process

The following sequence illustrates the complete flow when a worker marks attendance:

```
1. Worker scans QR code
   │
   ▼
2. Browser captures GPS coordinates (via Geolocation API)
   │
   ▼
3. Worker enters identification number
   │
   ▼
4. Request sent to Flask application with:
   - Worker ID
   - GPS coordinates (lat, lon)
   - Course/Assignment ID
   │
   ▼
5. Authentication & Session Validation
   │
   ▼
6. Geolocation Verification:
   ├─ Retrieve venue coordinates from database
   ├─ Calculate distance using Haversine formula
   └─ Verify worker is within 70m radius
   │
   ├─ [If OUTSIDE radius] → Reject with distance message
   │
   └─ [If WITHIN radius] → Continue
       │
       ▼
7. Fraud Prevention Checks:
   ├─ Check for double-marking (cookie validation)
   ├─ Verify time window restrictions
   └─ Database timestamp validation
   │
   ├─ [If fraud detected] → Reject with error message
   │
   └─ [If valid] → Continue
       │
       ▼
8. Record Attendance:
   ├─ Insert record into attendance table
   ├─ Store timestamp
   ├─ Set session cookie
   └─ Log IP address (for audit)
   │
   ▼
9. Return confirmation to worker
```

### Architecture Flow: Administrator Dashboard Access

```
1. Administrator logs in
   │
   ▼
2. Authentication & Authorization Check
   │
   ▼
3. Load Dashboard Data:
   ├─ Query attendance records
   ├─ Aggregate by course/assignment
   ├─ Aggregate by worker
   └─ Calculate statistics
   │
   ▼
4. Render Dashboard View:
   ├─ Display attendance tables
   ├─ Show filtering options
   └─ Provide export functionality
   │
   ▼
5. Administrator Actions:
   ├─ View attendance by course
   ├─ View attendance by worker
   ├─ Export CSV reports
   └─ Generate new QR codes
```

### Key Architectural Components

**Client-Side Components:**
- **HTML Templates**: Responsive UI for all user interactions
- **JavaScript Geolocation**: Captures GPS coordinates with high accuracy
- **QR Code Scanner**: Mobile device camera integration
- **Session Management**: Client-side cookie handling

**Server-Side Components:**
- **Flask Routes**: HTTP request handling and routing
- **Authentication Module**: Password hashing, session validation
- **Geolocation Engine**: Distance calculation and geofencing validation
- **Fraud Prevention Module**: Multi-layer validation logic
- **Data Access Layer**: Database query abstraction

**Data Storage:**
- **SQLite Database**: Relational data storage with ACID compliance
- **File System**: QR code image storage
- **Session Storage**: Temporary session data

**External Integrations:**
- **Browser Geolocation API**: GPS coordinate acquisition
- **Email Service (SMTP)**: Password reset functionality

This architecture ensures separation of concerns, security at multiple layers, and scalability for production deployment.

---

## Technical Details

### Technology Stack

- **Backend Framework**: Flask (Python)
- **Database**: SQLite
- **Authentication**: Werkzeug password hashing with session management
- **QR Code Generation**: Python qrcode library
- **Geolocation**: Browser Geolocation API with high-accuracy mode
- **Distance Calculation**: Haversine formula for precise GPS distance measurement

### Database Schema

The system uses a normalized database schema with the following core tables:

- **users** (students/staff): Stores worker information including identification numbers, names, and authentication credentials
- **courses**: Defines assignments, tasks, or work locations
- **attendance**: Core table linking workers to courses with timestamps and location data
- **venues**: Predefined location coordinates for common work sites
- **teachers**: Junction table linking administrators to their assigned courses/assignments

### Security Features

- **Password Hashing**: All passwords are hashed using Werkzeug's secure hashing functions
- **Session Management**: Server-side session storage with automatic expiration
- **Input Validation**: All user inputs are validated and sanitized
- **SQL Injection Prevention**: Parameterized queries prevent SQL injection attacks
- **Location Verification**: Server-side validation of GPS coordinates prevents client-side manipulation

### Geolocation Implementation

The geolocation system uses the browser's native Geolocation API with the following configuration:

- **High Accuracy Mode**: Enabled to ensure precise location capture
- **Real-time Updates**: Continuous location monitoring during attendance marking
- **Accuracy Display**: Shows location accuracy to users (requires <20m accuracy)
- **Fallback Handling**: Graceful error handling when location services are unavailable

Distance calculation uses the Haversine formula, which calculates the great-circle distance between two points on a sphere given their longitudes and latitudes. This provides accurate distance measurements for geofencing purposes.

### Anti-Fraud Mechanisms

1. **Geolocation Fencing**: Primary defense - requires physical presence within 70m radius
2. **Cookie-Based Tracking**: Prevents same-device double-marking within a session
3. **Database Timestamp Checks**: Prevents cross-device double-marking within time windows
4. **Time-Limited Sessions**: QR codes and attendance windows have expiration times
5. **IP Address Logging**: Tracks the source of attendance marks for audit purposes

---

## Installation and Setup

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or download the repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure the database**:
   The system uses SQLite, which creates the database file automatically on first run. Ensure the application has write permissions in the project directory.

4. **Set up environment variables** (for email functionality):
   ```bash
   export EMAIL_USER=your_email@gmail.com
   export EMAIL_PASS=your_app_password
   ```

5. **Run the application**:
   ```bash
   python application.py
   ```

6. **Access the application**:
   Open your browser and navigate to `http://localhost:5000`

### Initial Configuration

1. **Create an admin account**: Use the admin registration endpoint to create the first administrator account
2. **Set up venues**: Add common work locations with their GPS coordinates to the venues table
3. **Create user accounts**: Import workers/staff using the CSV import feature or manual registration
4. **Define assignments**: Create courses/assignments that workers will be tracking attendance for

---

## Usage Guide

### Generating QR Codes

1. Log in as an administrator/manager
2. Navigate to the "Generate QR Code" section
3. Select or enter the course/assignment
4. Choose a venue from the database or enter custom GPS coordinates
5. Click "Generate" to create the QR code
6. Display or share the QR code with workers

### Marking Attendance

1. Workers scan the QR code using their mobile device
2. Enter their identification number when prompted
3. Ensure location services are enabled
4. The system automatically verifies location and records attendance
5. Workers receive immediate confirmation of successful attendance marking

### Viewing Attendance Records

**For Workers:**
- Log in to view personal attendance history
- View records grouped by assignment or chronologically
- Export personal attendance records

**For Administrators:**
- View attendance by assignment/course
- View attendance by individual worker
- Export comprehensive reports in CSV format
- Filter and search attendance records

---

## API Endpoints

### Authentication
- `POST /login` - Worker login
- `POST /stafflogin` - Administrator login
- `GET /logout` - Logout current user
- `POST /password` - Change password
- `POST /reset_password` - Request password reset

### Attendance Operations
- `GET /mark/<course_id>/<matric>/<teacher_id>` - Display attendance marking form
- `POST /mark/<course_id>/<matric>/<teacher_id>` - Submit attendance mark with location verification
- `GET /attendedgroup` - View worker's attendance grouped by assignment
- `GET /attendedtime` - View worker's attendance chronologically

### Administrative Functions
- `GET /generate` - Display QR code generation form
- `POST /generate` - Generate QR code for a session
- `GET /display` - Display attendance viewing interface
- `POST /display` - View attendance records with filtering options
- `GET /courses` - View administrator's assigned courses
- `POST /changestate/<teacher_id>/<course_id>/<state>` - Enable/disable attendance collection

### User Management
- `POST /admin/insert` - Bulk import users via CSV
- `POST /admin/newstudent` - Create individual user account
- `POST /admin/newcourse` - Create new assignment/course

---

## Configuration

### Geolocation Settings

The geofencing radius can be adjusted in `application.py`:
```python
radius = 70  # Maximum allowable distance in meters
```

### Session Timeout

Attendance marking windows are controlled by the `time_limit` variable:
```python
time_limit = 60 * 105  # Duration in seconds (105 minutes)
```

### Email Configuration

Email settings for password reset are configured in `application.py`:
```python
app.config['MAIL_SERVER'] = 'smtp.googlemail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
```

---

## File Structure

```
QR-Attendance-2.0/
├── application.py          # Main Flask application
├── helpers.py              # Utility functions (geolocation, validation)
├── requirements.txt        # Python dependencies
├── attendance.db           # SQLite database (created on first run)
├── images/                 # README documentation images
│   ├── Geolocation-Radius.png
│   ├── Scanning-Demo.png
│   └── mobile-UI-Login.jpg
├── templates/              # HTML templates
│   ├── layout.html
│   ├── login.html
│   ├── markattendance.html
│   ├── generate.html
│   ├── displayed.html
│   └── ...
├── static/                 # Static assets
│   ├── styles.css
│   ├── geolocation.js     # Client-side geolocation handling
│   └── ...
└── README.md              # This file
```

---

## Security Considerations

- **Password Storage**: All passwords are hashed using Werkzeug's secure hashing, never stored in plain text
- **Session Security**: Sessions are stored server-side with automatic expiration
- **Input Sanitization**: All user inputs are validated and sanitized before database operations
- **SQL Injection Prevention**: All database queries use parameterized statements
- **Location Verification**: GPS coordinates are verified server-side; client-side manipulation cannot bypass geofencing
- **HTTPS Recommended**: For production deployment, use HTTPS to encrypt data in transit

---

## Limitations and Future Enhancements

### Current Limitations

- Requires internet connection for QR code scanning (though location can be cached)
- GPS accuracy depends on device capabilities and environmental factors
- 70-meter radius may need adjustment based on venue size and requirements

### Potential Enhancements

- Offline mode with local caching and sync
- Adjustable geofencing radius per venue
- Push notifications for attendance reminders
- Integration with payroll systems
- Mobile app for improved user experience
- Advanced analytics and reporting dashboards

---

## Troubleshooting

### Location Not Detected

- Ensure location services are enabled on the device
- Grant location permissions to the browser
- Check that the device has GPS capabilities
- Verify internet connection for location services

### Attendance Marking Fails

- Verify you are within the 70-meter radius of the venue
- Check that location accuracy is less than 20 meters
- Ensure the QR code session is still active
- Confirm you haven't already marked attendance for this session

### QR Code Not Generating

- Verify administrator permissions
- Check that the course/assignment exists
- Ensure venue location is properly configured
- Verify file system write permissions for QR code storage


## Support

For issues, questions, or contributions, please refer to the project repository or contact the development team.

---

## Acknowledgments

This system was developed to address real-world attendance tracking challenges and has been successfully deployed in production environments, demonstrating its reliability and effectiveness in workforce management applications.
