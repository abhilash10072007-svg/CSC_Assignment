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
