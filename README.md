# Accountability Pet

A privacy-first macOS desktop app that gamifies daily task discipline through a virtual creature whose health is directly tied to your task completion. Miss a task and your creature suffers. Complete one and it recovers. Built with Python and customtkinter.

## How It Works

1. **Morning Interrogation** - Each day begins with two AI-generated reflection questions based on your previous performance. You must answer before accessing your schedule.
2. **Schedule Your Day** - Add tasks manually or describe your day in plain English and let GPT-4o-mini parse it into a structured timetable.
3. **Execute** - Complete tasks to restore your creature's HP (+5 per task). Fail or miss them and HP is deducted (-10 per miss).
4. **Penalty System** - When a task fails, a non-dismissible overlay forces you through a mandatory breathing pause followed by typing a random 50-character string to acknowledge the failure.
5. **Track Progress** - Weekly and monthly performance stats show your completion rates and creature health trends.

## Features

| Feature | Description |
|---|---|
| Morning Interrogation | Two AI-generated daily reflection questions gate the day |
| NLP Schedule Input | Describe your day in natural language, AI parses it into tasks |
| Creature Health System | Visual pet with HP bar that responds to task completion/failure |
| Penalty Override | Mandatory breathing pause + 50-char typing challenge on failure |
| Bi-hourly Notifications | Native macOS desktop reminders every 2 hours |
| Performance Dashboard | Weekly bar charts and 30-day aggregated stats |
| Missed Task Detection | Background polling every 30s auto-fails overdue tasks |
| Transition Countdown | Configurable countdown between tasks to maintain momentum |
| Secure Key Storage | API key stored in macOS Keychain (falls back to local config) |
| Task Management | Add, complete, fail, and delete tasks from the timeline |

## Screenshots

The UI uses a "Void Terminal" brutalist design — dark backgrounds, amber accents, Courier/Menlo typography, and zero border radius.

## Requirements

- **Python 3.11+**
- **macOS** (required for native notifications and Keychain integration)

## Installation & Run

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/baccountable.git
cd baccountable

# Create a virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python3 main.py

# Run tests
python3 -m pytest tests/ -v
```

## First Launch

On first launch you'll be guided through onboarding:

1. Enter your **OpenAI API key** (or skip to use built-in fallback questions)
2. Answer your first morning interrogation
3. Start adding tasks to your schedule

The API key is stored in your **macOS Keychain** when available. If Keychain is unavailable, it falls back to a local `config.json` file which is git-ignored.

## Privacy & Security

- All personal data (`user_data.json`, `config.json`) is **local-only and git-ignored**
- Only anonymised metadata is sent to OpenAI (e.g. "User completed 4/5 tasks") — no task titles, schedule details, or personal information
- API key stored in macOS Keychain (encrypted at rest)
- No cloud sync, no telemetry, no tracking
- AppleScript notification inputs are sanitized against injection

## Project Structure

```
baccountable/
├── main.py                    # Entry point & launch sequence
├── requirements.txt
├── src/
│   ├── config.py              # Debug flag
│   ├── data_manager.py        # Local JSON persistence layer
│   ├── openai_service.py      # Morning question generation (GPT-4o-mini)
│   ├── nlp_service.py         # Natural language schedule parser
│   ├── morning_task_service.py # Task extraction from morning answers
│   ├── penalty_service.py     # Penalty string generation & missed task detection
│   ├── notification_service.py # macOS native bi-hourly notifications
│   ├── keychain_service.py    # macOS Keychain API key storage
│   ├── deep_work_shield.py    # Distraction monitor (not yet integrated)
│   └── ui/
│       ├── main_screen.py     # Root shell: sidebar + tabbed workspace
│       ├── creature_widget.py # Pet status card + task lists sidebar
│       ├── timetable_widget.py# Schedule timeline + input composer
│       ├── stats_widget.py    # Weekly/monthly performance tab
│       ├── morning_screen.py  # Daily interrogation gate
│       ├── penalty_screen.py  # Breach overlay: breathing + typing challenge
│       ├── settings_screen.py # Configuration modal
│       ├── onboarding_screen.py # First-launch API key setup
│       └── transition_screen.py # Task complete momentum countdown
└── tests/
    ├── test_data_manager.py
    ├── test_openai_service.py
    └── test_penalty_service.py
```

## Configuration

All settings are configurable via the **CONFIG** button in the workspace header:

| Setting | Default | Description |
|---|---|---|
| OpenAI API Key | — | Required for AI features; fallback questions used without it |
| Impulse Interception | 15s | Mandatory breathing pause duration on penalty screen |
| Routine Flow | 60s | Transition countdown between completed tasks |
| Distraction Keywords | youtube, reddit, etc. | Keywords for the deep work shield (not yet active) |
| Distraction HP Deduction | 5 | HP lost per distraction interval (not yet active) |

## Known Issues & Planned Work

- **Deep Work Shield** (`deep_work_shield.py`) — Distraction detection/monitoring module exists but is **not yet integrated** into the main app loop. The settings UI exposes its configuration, but the feature is inactive. This is planned for a future release.
- **Creature visuals** — Currently uses emoji (bee/skull) for the pet. Richer visual assets are a future goal.

## Tech Stack

- **UI Framework**: [customtkinter](https://github.com/TomSchimansky/CustomTkinter)
- **AI**: OpenAI GPT-4o-mini (morning questions, NLP schedule parsing, task extraction)
- **Storage**: Local JSON files
- **Notifications**: macOS native via osascript
- **Key Storage**: macOS Keychain via `security` CLI

## License

This project is for personal use and educational purposes.
