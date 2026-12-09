# Poster Management & WhatsApp Distribution

A Django web app for marketing teams. It stores product posters by product type, shows them in a responsive gallery, and sends personalised posters to a list of customers on WhatsApp through the Twilio API, using a CSV upload.

![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Twilio](https://img.shields.io/badge/Twilio-WhatsApp-F22F46?logo=twilio&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

## Features

- **Poster gallery** — responsive list of posters, sorted by product type
- **Add posters and products** — upload new posters and add products
- **Personalised posters** — adds each customer's name as a footer on the poster image (Pillow)
- **CSV upload** — import a customer list (name and phone number) in one step (pandas)
- **WhatsApp delivery** — sends posters as WhatsApp media messages via Twilio
- **Phone number cleanup** — formats numbers before sending
- **Login and registration** for staff users

## How it works

```
Upload poster  →  Upload customer CSV  →  Add name footer to each poster  →  Send on WhatsApp (Twilio)
```

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 5.2 |
| Frontend | Django templates, CSS, JavaScript, django-widget-tweaks |
| Image processing | Pillow |
| Data import | pandas |
| Messaging | Twilio WhatsApp API |
| Database | SQLite |

## Getting started

```bash
git clone https://github.com/Dev-Santhosh-steven/Poster_Project.git
cd Poster_Project
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000

## Environment variables

Secrets are read from environment variables, never stored in the code:

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key (required in production) |
| `DJANGO_DEBUG` | `True` or `False` (default `True` for local development) |
| `TWILIO_ACCOUNT_SID` | Your Twilio account SID |
| `TWILIO_AUTH_TOKEN` | Your Twilio auth token |
| `TWILIO_WHATSAPP_FROM` | Sender number, e.g. `whatsapp:+14155238886` (Twilio sandbox) |

## Author

**Santhosh** — [GitHub](https://github.com/Dev-Santhosh-steven)
