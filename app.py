from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB = os.path.join(os.path.dirname(__file__), "jobportal.db")
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, company TEXT NOT NULL, location TEXT NOT NULL,
            job_type TEXT NOT NULL, description TEXT NOT NULL, skills TEXT NOT NULL,
            employer_email TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT, job_id INTEGER NOT NULL,
            candidate_name TEXT NOT NULL, email TEXT NOT NULL, phone TEXT NOT NULL,
            resume TEXT, cover_letter TEXT, applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(job_id) REFERENCES jobs(id))""")
        if conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 0:
            conn.executemany("""INSERT INTO jobs(title,company,location,job_type,description,skills,employer_email)
                VALUES(?,?,?,?,?,?,?)""", [
                ("Python Developer Intern", "TechNova", "Pune / Remote", "Internship",
                 "Build web features using Python and Flask. Work with a small development team.",
                 "Python, Flask, SQL, HTML, CSS", "careers@technova.example"),
                ("Junior Web Developer", "BrightWorks", "Pune", "Full-time",
                 "Develop and maintain responsive websites and backend services.",
                 "Python, JavaScript, Bootstrap, SQLite", "jobs@brightworks.example"),
                ("Data Analyst Trainee", "DataBridge", "Remote", "Internship",
                 "Clean datasets, prepare reports, and support business analysis.",
                 "Python, Pandas, Excel, SQL", "hr@databridge.example")
            ])

@app.route("/")
def index():
    keyword = request.args.get("q", "").strip()
    with db() as conn:
        if keyword:
            jobs = conn.execute("""SELECT * FROM jobs WHERE title LIKE ? OR company LIKE ?
                OR skills LIKE ? OR location LIKE ? ORDER BY id DESC""",
                (f"%{keyword}%",)*4).fetchall()
        else:
            jobs = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    return render_template("index.html", jobs=jobs, keyword=keyword)

@app.route("/jobs/<int:job_id>")
def job_detail(job_id):
    with db() as conn:
        job = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    if not job:
        flash("Job not found.", "error")
        return redirect(url_for("index"))
    return render_template("job_detail.html", job=job)

@app.route("/jobs/post", methods=["GET", "POST"])
def post_job():
    if request.method == "POST":
        fields = [request.form.get(k, "").strip() for k in
                  ("title", "company", "location", "job_type", "description", "skills", "employer_email")]
        if not all(fields):
            flash("Please fill in all required fields.", "error")
        else:
            with db() as conn:
                conn.execute("""INSERT INTO jobs(title,company,location,job_type,description,skills,employer_email)
                    VALUES(?,?,?,?,?,?,?)""", fields)
            flash("Job posted successfully!", "success")
            return redirect(url_for("index"))
    return render_template("post_job.html")

@app.route("/jobs/<int:job_id>/apply", methods=["GET", "POST"])
def apply_job(job_id):
    with db() as conn:
        job = conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    if not job:
        flash("Job not found.", "error")
        return redirect(url_for("index"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        cover = request.form.get("cover_letter", "").strip()
        resume_file = request.files.get("resume")
        resume_name = ""
        if resume_file and resume_file.filename:
            safe_name = secure_filename(resume_file.filename)
            ext = safe_name.rsplit(".", 1)[-1].lower() if "." in safe_name else ""
            if ext not in ALLOWED_EXTENSIONS:
                flash("Resume must be PDF, DOC, or DOCX.", "error")
                return render_template("apply.html", job=job)
            resume_name = safe_name
            resume_file.save(os.path.join(app.config["UPLOAD_FOLDER"], resume_name))
        if not name or not email or not phone:
            flash("Name, email, and phone are required.", "error")
        else:
            with db() as conn:
                conn.execute("""INSERT INTO applications(job_id,candidate_name,email,phone,resume,cover_letter)
                    VALUES(?,?,?,?,?,?)""", (job_id, name, email, phone, resume_name, cover))
            flash("Application submitted successfully!", "success")
            return redirect(url_for("index"))
    return render_template("apply.html", job=job)

@app.route("/employer")
def employer_dashboard():
    email = request.args.get("email", "").strip()
    if not email:
        return render_template("employer_login.html")
    with db() as conn:
        jobs = conn.execute("SELECT * FROM jobs WHERE employer_email=? ORDER BY id DESC", (email,)).fetchall()
        applications = conn.execute("""SELECT applications.*, jobs.title AS job_title
            FROM applications JOIN jobs ON jobs.id=applications.job_id
            WHERE jobs.employer_email=? ORDER BY applications.applied_at DESC""", (email,)).fetchall()
    return render_template("employer_dashboard.html", email=email, jobs=jobs, applications=applications)

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
