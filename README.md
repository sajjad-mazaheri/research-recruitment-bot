# 🧪 Research Recruitment Bot

A multilingual Telegram bot for managing research study participant recruitment, screening, and compensation. Built with **Aiogram v3** and **FastAPI**.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Aiogram](https://img.shields.io/badge/Aiogram-3.10-green.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-teal.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- 🤖 **Telegram Bot** - Participant interaction via conversational flow
- 🌐 **Multilingual** - Built-in i18n support (English & Persian included, easily extendable)
- 📋 **Screening Flow** - Configurable age and criteria screening
- � **Unique Code Generation** - Automatic 4-digit unique code assignment for each participant (0000-9999)
- 🔗 **Study Link Distribution** - Personalized study links with participant tracking
- 📤 **File Submission** - Participants can upload completion proofs (TXT, screenshots)
- 💳 **Payment Tracking** - Support for PayPal, Revolut, Wise
- 🖥️ **Admin Panel** - Web-based dashboard for managing participants
- ✏️ **Status Management** - Change participant status directly from admin panel
- 📊 **CSV Export** - Export participant data for analysis
- 🐳 **Docker Ready** - Easy deployment with Docker Compose

## 🏗️ Architecture

```
┌─────────────────┐     ┌─────────────────┐
│  Telegram Bot   │────▶│   SQLite/PG     │
│  (Aiogram v3)   │     │   Database      │
└─────────────────┘     └─────────────────┘
                               ▲
┌─────────────────┐            │
│  Admin Panel    │────────────┘
│  (FastAPI)      │
└─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- A Telegram Bot Token 

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/sajjad-mazaheri/research-recruitment-bot
cd research-recruitment-bot

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Start services
docker compose up -d
```

### Option 2: Local Development

```bash
# Clone and setup
git clone https://github.com/sajjad-mazaheri/research-recruitment-bot
cd research-recruitment-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run the bot
python -m app.bot.bot

# Run the admin panel (separate terminal)
uvicorn app.api.main:app --reload
```

## ⚙️ Configuration

Copy `.env.example` to `.env` and configure:

| Variable | Description | Default |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram Bot API token | Required |
| `ADMIN_TELEGRAM_IDS` | Comma-separated admin Telegram IDs | Required |
| `DATABASE_URL` | Database connection string | `sqlite:///./db.sqlite3` |
| `PROJECT_LINK` | Your study/experiment URL | Required |
| `ENROLLMENT_OPEN` | Allow new participants | `true` |
| `MIN_AGE` / `MAX_AGE` | Age restrictions | `18` / `65` |
| `ADMIN_BASIC_USER` | Admin panel username | `admin@example.com` |
| `ADMIN_BASIC_PASS` | Admin panel password | Change this! |

## 📁 Project Structure

```
research-recruitment-bot/
├── app/
│   ├── api/              # FastAPI admin panel
│   │   └── main.py
│   ├── bot/              # Telegram bot
│   │   ├── bot.py        # Bot entry point
│   │   ├── handlers/     # Message handlers
│   │   ├── i18n.py       # Internationalization
│   │   ├── keyboards.py  # Telegram keyboards
│   │   └── states.py     # FSM states
│   ├── core/             # Core configuration
│   │   ├── config.py     # Settings
│   │   └── db.py         # Database setup
│   ├── i18n/             # Language files
│   │   ├── en.json
│   │   ├── fa.json
│   │   └── pages/        # Markdown content
│   ├── models/           # SQLAlchemy models
│   ├── services/         # Business logic
│   └── templates/        # Jinja2 templates
├── storage/              # File uploads
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## 🌐 Adding Languages

1. Create a new JSON file in `app/i18n/` (e.g., `de.json`)
2. Copy the structure from `en.json`
3. Translate all strings
4. Add a language folder in `app/i18n/pages/` for markdown content
5. Update the language selection keyboard in `keyboards.py`

## 📱 Bot Flow

```
/start
   │
   ▼
┌─────────────────┐
│ Language Select │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│  Main Menu      │────▶│  Requirements   │
│                 │     │  (Info Page)    │
└────────┬────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐
│ Join Study Flow │
│ - Screening Q's │
│ - Age Check     │
│ - Country       │
│ - Payment Info  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Issue Link +    │
│ Unique Code     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Upload Proof    │
│ (File/Screenshot)│
└─────────────────┘
```

## 🔧 Admin Panel

Access the admin panel at `http://localhost:8000/admin`

**Default Credentials:**
- Username: `admin@example.com`
- Password: `change_this_password` (⚠️ Change this in `.env` file!)

### Features:
- 📊 **Dashboard** - Overview of participant statistics (total, completed, paid)
- 👥 **Participant Management** - View all participants with detailed information
- ✏️ **Status Control** - Change participant status directly from dropdown menu
- ⚙️ **Study Settings** - Configure project link, enrollment status, age restrictions
- 📥 **CSV Export** - Download participant data with file links
- 🔒 **Basic Authentication** - Simple login system for admin access

### Screenshots

<div align="center">
<table>
<tr>
<td width="50%">

#### Dashboard
![Dashboard](screenshots/dashboard.png)
*Overview of key metrics and statistics*

</td>
<td width="50%">

#### Participant List
![Participants](screenshots/participants.png)
*Manage and track all participants*

</td>
</tr>
<tr>
<td width="50%">

#### Settings
![Settings](screenshots/settings.png)
*Configure study parameters*

</td>
<td width="50%">

#### Status Management
![Status Change](screenshots/status-change.png)
*Update participant status on-the-fly*

</td>
</tr>
</table>
</div>

## 🔑 Unique Code System

The bot automatically generates **unique 4-digit codes** (0000-9999) for participant identification and tracking:

- ✅ **Pre-generated Pool**: 10,000 codes ready on startup
- 🎲 **Random Assignment**: Codes assigned randomly to prevent sequential tracking
- 🔒 **One-time Use**: Each code can only be assigned once
- 📝 **Embedded in Links**: Codes automatically added to study URLs
- 🎯 **Easy Identification**: Participants can reference their unique code for support
- 📊 **Export Friendly**: Codes included in CSV exports for data matching

**Example Flow:**
1. Participant completes screening → Assigned code `4582`
2. Study link generated: `https://your-study.com?tg_id=123456&pid=42&k=4582`
3. Participant enters code at study start for verification
4. Admin can track submissions by code in the panel

## 🗄️ Database

### SQLite (Default)
No additional setup needed. Database file is created automatically.

### PostgreSQL
```bash
# Update .env
DATABASE_URL=postgresql://user:password@localhost:5432/research_study

# If using Docker, add a postgres service to docker-compose.yml
```

## 🧪 Development

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn app.api.main:app --reload

# Run bot in separate terminal
python -m app.bot.bot
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

- Create an [Issue](https://github.com/sajjad-mazaheri/research-recruitment-bot/issues) for bug reports
- Start a [Discussion](https://github.com/sajjad-mazaheri/research-recruitment-bot/discussions) for questions

---

Made with ❤️ for researchers worldwide
