# HackStart 2026

A single-page Flask site for RIT's first-year innovation hackathon. Students choose a track, confirm eligibility, and register. MySQL stores one registration per email address.

## Run locally on Windows

Install Python 3.10 or later and start a MySQL 8 server. In PowerShell, open this project folder and install the Python packages.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
mysql -u root -p
```

At the MySQL prompt, run the schema and create the application account. Replace the sample password with your own secret.

```sql
SOURCE schema.sql
CREATE USER 'hackstart_app'@'127.0.0.1' IDENTIFIED BY 'replace-with-a-unique-password';
GRANT SELECT, INSERT ON hackstart.registrations TO 'hackstart_app'@'127.0.0.1';
GRANT SELECT, INSERT, DELETE ON hackstart.checkins TO 'hackstart_app'@'127.0.0.1';
EXIT
```

Back in PowerShell, supply the same password when prompted and start the app.

```powershell
$env:MYSQL_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'MySQL app password' -AsSecureString)).Password
.\.venv\Scripts\python app.py
```

Open [HackStart on localhost](http://127.0.0.1:5050). The page and its artwork are served locally. Registration needs a working database connection.

The defaults are host `127.0.0.1`, port `3306`, database `hackstart`, and user `hackstart_app`. Set `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`, or `MYSQL_USER` to override them. Set `PORT` to change the local web port.

For hosting, use a Python WSGI host with the application entry point `app:app`, HTTPS, and a persistent MySQL database. Set database credentials in the host's environment.

## Organizer portal

Open [Student check-in](http://127.0.0.1:5050/admin) or use **Organizer sign-in** in the event footer. To set or change the shared organizer password, run this from the project directory and enter at least 12 characters when prompted.

```powershell
.\.venv\Scripts\python -m flask --app app admin set-password
```

The command stores a salted hash in the ignored `.local` directory. A password change takes effect immediately and invalidates existing organizer sessions.

For an existing database, rerun `SOURCE schema.sql` and both grants above as a database administrator. The schema adds a check-in table alongside the existing registrations. Each student starts with “Awaiting check-in.” The portal can search by name or email, filter by attendance, and record or undo an individual check-in.

For a hosted installation, provide a persistent random `FLASK_SECRET_KEY` shared by all workers and set `COOKIE_SECURE=1` for HTTPS. You can supply the Werkzeug-generated password hash through `ADMIN_PASSWORD_HASH` instead of the local file.

