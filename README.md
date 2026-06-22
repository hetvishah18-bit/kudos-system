# Kudos System

A simple spec-driven Kudos feature for an internal employee portal.

## Features

- Give kudos to colleagues
- View public feed of recent visible kudos
- Admin moderation
- Hide inappropriate kudos
- Delete inappropriate kudos
- SQLite database
- Unit tests

## Setup

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

Run tests:

```bash
python -m unittest discover tests
```

## Deliverables

This repository includes:

- Full project source code
- `SPECIFICATION.md`
