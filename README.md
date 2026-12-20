# Job Portal & Recruitment Platform

A beginner-friendly Python Full Stack internship project built with Flask, SQLite, HTML, CSS, Bootstrap-style responsive layout, and Jinja templates.

## Features
- Browse and search job listings
- View job details
- Employer can post a job
- Candidate can submit an application and attach PDF/DOC/DOCX resume
- Employer dashboard lists their jobs and applications
- SQLite database automatically initializes with sample jobs
- Basic form validation and flash messages

## Run locally
1. Install Python 3.10+.
2. Open this folder in VS Code.
3. In the terminal run:
   ```bash
   python -m venv venv
   ```
4. Activate environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Start app:
   ```bash
   python app.py
   ```
7. Open `http://127.0.0.1:5000`

## Demo walkthrough
1. Home page: show job cards and search.
2. Open a job and show details.
3. Apply with candidate name/email/phone and optional resume.
4. Post a new job from the navigation.
5. Open Employer Dashboard and enter the employer email used in the job post (sample: `careers@technova.example`) to view applications.

## Important limitations
This is an educational demo, not production-ready. It does not include secure login, email verification, password handling, anti-spam controls, or deployment hardening. Employer dashboard is email-filtered and should not be used with real private data until proper authentication is added. Change the Flask secret key before deployment.
