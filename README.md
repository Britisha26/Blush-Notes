<h1 align="center">Blush Notes</h1>

<p align="center">A private notes app with accounts, search, colours and an archive, built with Flask and SQLAlchemy.</p>

<p align="center">
  <img src="https://github.com/Britisha26/Blush-Notes/actions/workflows/tests.yml/badge.svg" alt="Test status">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white" alt="Python 3.10 or newer">
  <img src="https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white" alt="Flask 3.1">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
</p>

![A page of colourful notes, with search and a colour filter](docs/notes.png)

## Overview

Blush Notes is a full-stack web app for keeping lists and ideas. It covers the whole journey: signing up, writing and organising notes, downloading them and deleting the account.

It began in 2022 as a simple app for adding and deleting notes, and has since been rebuilt with more features, stronger security and automated tests.

| Landing page | Editor |
| --- | --- |
| ![The landing page](docs/landing.png) | ![The note editor with five colour choices](docs/edit.png) |

## Features

- Write, edit and delete notes in five colours
- Pin important notes and archive finished ones
- Search by text and filter by colour
- Download every note as JSON
- Change your password or delete your account

## Engineering highlights

- **Private notes.** Every query is limited to the logged-in user. Asking for someone else's note gives the same 404 as one that doesn't exist, and tests cover every action.
- **Safer accounts.** Passwords are hashed, failed logins don't reveal whether an email is registered, and redirects can't leave the site.
- **Protected forms.** Every change is a POST request with a CSRF token.
- **No secrets in the code.** The secret key comes from an environment variable or a private file created on first run.
- **Clear structure.** An application factory with separate blueprints for accounts and notes.
- **Tested.** 26 automated tests run on every push with GitHub Actions.

## Tech stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask, Flask-Login, Flask-WTF |
| Database | SQLite through SQLAlchemy |
| Frontend | Jinja templates, custom responsive CSS, a little plain JavaScript |
| Quality | pytest, GitHub Actions |

## Data model

```mermaid
erDiagram
    USER ||--o{ NOTE : writes
    USER {
        int id
        string email
        string password
        string first_name
    }
    NOTE {
        int id
        string title
        text data
        string colour
        bool pinned
        bool archived
        datetime created
        datetime updated
    }
```

## Getting started

```bash
git clone https://github.com/Britisha26/Blush-Notes.git
cd Blush-Notes
python -m venv .venv
.venv\Scripts\activate        # macOS or Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
flask --app main run
```

Open http://127.0.0.1:5000. The database is created on first run. Run the tests with `pytest`.

## Settings

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Signs sessions. Set this when deploying. |
| `DATABASE_URL` | Database address. Defaults to a local SQLite file. |
| `HTTPS_ONLY` | Set to `1` in production so cookies are only sent over HTTPS. |

## What I'd add next

Password reset by email, a limit on repeated login attempts, and database migrations.

Built by [Tisha](https://github.com/Britisha26).
