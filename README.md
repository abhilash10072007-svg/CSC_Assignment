# CSC Computer Software College website

Responsive marketing website and enquiry API for CSC Sundarapuram and CSC Kuniyamuthur.

## Run locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python backend/app.py
```

Open `http://127.0.0.1:5000`.

The site works with seeded in-memory content while MongoDB is unavailable. To use MongoDB, copy `.env.example` to `.env`, set the connection values, and run:

```bash
cd backend
../.venv/bin/python seed_db.py
```

The editable address, phone, email, hours and map details are deliberately marked in the Centres and Contact pages until CSC supplies final information.

## Receiving enquiries

Every enquiry is saved to MongoDB when configured, or to `backend/enquiries.json` otherwise. The local file is ignored by Git so submissions survive server restarts without being committed.

To read submissions, set an admin token before starting the server:

```bash
export ADMIN_TOKEN="use-a-long-random-secret"
```

Then open `/admin?token=use-a-long-random-secret`. Keep this URL private.

The default recipient is `abhilash10072007@gmail.com` and the default SMTP host is Gmail. To enable delivery, configure a Gmail App Password (not your normal Gmail password):

```bash
export SMTP_USER="abhilash10072007@gmail.com"
export SMTP_PASSWORD="your-16-character-gmail-app-password"
export SMTP_FROM="abhilash10072007@gmail.com"
```

Email delivery is optional; enquiries remain saved and readable in the protected inbox if SMTP is unavailable.
