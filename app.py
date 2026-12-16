
import os
import sqlite3
from functools import wraps
from pathlib import Path

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session, g
)
from werkzeug.security import generate_password_hash, check_password_hash


# ==========================================
# 1. APPLICATION SETTINGS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(exist_ok=True)

DATABASE = INSTANCE_DIR / "ns_nordics.db"

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "change-this-to-a-long-random-secret-before-deployment"
)

app.config["DATABASE"] = str(DATABASE)


# ==========================================
# 2. COMPANY INFORMATION
# ==========================================

COMPANY = {
    "name": "NS NORDICS",
    "tagline": "Designing Data Centre of the Future",
    "email": "info@nsnordics.com",
    "linkedin": "https://www.linkedin.com/company/ns-nordics-as/",
    "offices": [
        "Oslo, Norway",
        "Copenhagen, Denmark",
        "Stockholm, Sweden"
    ]
}


# ==========================================
# 3. SERVICES
# ==========================================

SERVICES = [
    "4D Modelling for Data Centres",
    "Commercial Management",
    "Planning & Scheduling",
    "Earned Value Management",
    "BIM with VR Technology",
    "Risk Management",
    "Project Management",
    "Resources Management",
    "Management Consulting"
]


# ==========================================
# 4. PROJECTS
# ==========================================

PROJECTS = [
    {
        "title": "European AI Data Centre Roll-Out",
        "description": "Hypertec and 5C Target UK in 2GW European AI Data Center Roll-Out with Together AI."
    },
    {
        "title": "Hyperscale Data Centre Project",
        "description": "Hyperscale Data Centre Project Management – Belgium."
    },
    {
        "title": "Telenor Consumer Fiber Network",
        "description": "Telenor Consumer Fiber Network Integration – Norway."
    },
    {
        "title": "Data Center in Norway",
        "description": "Data Center in Norway - North Side."
    },
    {
        "title": "M25 J30 Scheme",
        "description": "Highways Agency – M25 J30 Section 278 Scheme."
    },
    {
        "title": "London Olympic",
        "description": "Local Area Traffic Management and Parking & Last Mile."
    },
    {
        "title": "East London Railway",
        "description": "Balfour Beatty Carillion JV - East London Railway."
    },
    {
        "title": "Heathrow Terminal 3 and 5",
        "description": "Upgrading Existing Assets of Terminal 3 and 5."
    },
    {
        "title": "Heathrow Airport Upgrade",
        "description": "Heathrow Airport Upgrade Programme."
    }
]


# ==========================================
# 5. DATABASE CONNECTION
# ==========================================

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS enquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            event_date TEXT,
            location TEXT,
            description TEXT
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS careers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            location TEXT,
            description TEXT
        )
    """)

    db.commit()


with app.app_context():
    init_db()


# ==========================================
# 6. ADMIN LOGIN PROTECTION
# ==========================================

def login_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if "admin_id" not in session:
            flash(
                "Please log in to access the admin panel.",
                "warning"
            )
            return redirect(url_for("admin_login"))

        return view(*args, **kwargs)

    return wrapped_view


# ==========================================
# 7. CREATE ADMIN ACCOUNT
# ==========================================

@app.cli.command("create-admin")
def create_admin():

    import getpass

    username = input("Enter admin username: ").strip()
    password = getpass.getpass("Enter admin password: ")

    if not username or len(password) < 12:
        print(
            "Username is required and password must be at least 12 characters."
        )
        return

    db = get_db()

    try:
        db.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password))
        )

        db.commit()

        print("Admin account created successfully.")

    except sqlite3.IntegrityError:
        print("This username already exists.")


# ==========================================
# 8. HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        company=COMPANY,
        services=SERVICES,
        projects=PROJECTS[:3]
    )


# ==========================================
# 9. ABOUT PAGE
# ==========================================

@app.route("/about")
def about():

    return render_template(
        "about.html",
        company=COMPANY
    )


# ==========================================
# 10. SERVICES PAGE
# ==========================================

@app.route("/services")
def services():

    return render_template(
        "services.html",
        services=SERVICES
    )


# ==========================================
# 11. PROJECTS PAGE
# ==========================================

@app.route("/projects")
def projects():

    return render_template(
        "projects.html",
        projects=PROJECTS
    )


# ==========================================
# 12. EVENTS PAGE
# ==========================================

@app.route("/events")
def events():

    db = get_db()

    event_list = db.execute(
        "SELECT * FROM events ORDER BY event_date"
    ).fetchall()

    return render_template(
        "events.html",
        events=event_list
    )


# ==========================================
# 13. NEWS PAGE
# ==========================================

@app.route("/news")
def news():

    db = get_db()

    news_list = db.execute(
        "SELECT * FROM news ORDER BY created_at DESC"
    ).fetchall()

    return render_template(
        "news.html",
        news=news_list
    )


# ==========================================
# 14. CAREERS PAGE
# ==========================================

@app.route("/careers")
def careers():

    db = get_db()

    jobs = db.execute(
        "SELECT * FROM careers ORDER BY id DESC"
    ).fetchall()

    return render_template(
        "careers.html",
        jobs=jobs
    )


# ==========================================
# 15. CONTACT PAGE
# ==========================================

@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not all([name, email, subject, message]):

            flash(
                "Please complete all contact form fields.",
                "error"
            )

        elif len(name) > 100 or len(email) > 254:

            flash(
                "Please check your name and email length.",
                "error"
            )

        elif "@" not in email:

            flash(
                "Please enter a valid email address.",
                "error"
            )

        elif len(subject) > 200 or len(message) > 5000:

            flash(
                "Your subject or message is too long.",
                "error"
            )

        else:

            db = get_db()

            db.execute("""
                INSERT INTO enquiries
                (name, email, subject, message)
                VALUES (?, ?, ?, ?)
            """, (name, email, subject, message))

            db.commit()

            flash(
                "Thank you! Your enquiry has been submitted.",
                "success"
            )

            return redirect(url_for("contact"))

    return render_template(
        "contact.html",
        company=COMPANY
    )


# ==========================================
# 16. ADMIN LOGIN
# ==========================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()

        admin = db.execute(
            "SELECT * FROM admins WHERE username = ?",
            (username,)
        ).fetchone()

        if admin and check_password_hash(
            admin["password_hash"],
            password
        ):

            session.clear()

            session["admin_id"] = admin["id"]
            session["admin_username"] = admin["username"]

            flash(
                "Welcome to the admin dashboard.",
                "success"
            )

            return redirect(url_for("admin_dashboard"))

        flash(
            "Incorrect username or password.",
            "error"
        )

    return render_template("admin_login.html")


# ==========================================
# 17. ADMIN DASHBOARD
# ==========================================

@app.route("/admin/dashboard")
@login_required
def admin_dashboard():

    db = get_db()

    enquiries = db.execute(
        "SELECT * FROM enquiries ORDER BY created_at DESC"
    ).fetchall()

    total_enquiries = db.execute(
        "SELECT COUNT(*) FROM enquiries"
    ).fetchone()[0]

    total_news = db.execute(
        "SELECT COUNT(*) FROM news"
    ).fetchone()[0]

    total_events = db.execute(
        "SELECT COUNT(*) FROM events"
    ).fetchone()[0]

    return render_template(
        "admin_dashboard.html",
        enquiries=enquiries,
        total_enquiries=total_enquiries,
        total_news=total_news,
        total_events=total_events,
        username=session.get("admin_username")
    )


# ==========================================
# 18. ADMIN LOGOUT
# ==========================================

@app.route("/admin/logout")
@login_required
def admin_logout():

    session.clear()

    flash(
        "You have been logged out.",
        "success"
    )

    return redirect(url_for("admin_login"))


# ==========================================
# 19. ERROR PAGES
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return "<h1>404 - Page Not Found</h1>", 404


@app.errorhandler(500)
def server_error(error):

    return "<h1>500 - Internal Server Error</h1>", 500


# ==========================================
# 20. RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
