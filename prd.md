# /tasks/prd-accountability-pet.md

## Introduction/Overview
The "Accountability Pet" is a rigorously structured, Mac-based desktop application designed for daily personal discipline. It combines daily scheduling, AI-driven reflection, and a virtual creature whose health is directly tied to the user's task completion. Rather than relying on system-level website blockers, the app leverages psychological accountability: failing tasks causes the creature to slowly die, and overriding this failure requires a tedious, intentional manual action.

## Goals
* Enforce a strict daily schedule and keep the user accountable to their personal goals.
* Provide dynamic, AI-generated daily reflections based on the previous day's performance.
* Visualize the consequences of procrastination or failure through the health of a digital creature.
* Track and present long-term (weekly/monthly) execution rates.

## User Stories
* As a user, I want the app to launch every morning and ask me two dynamic questions about my goals so I can set my intentions for the day.
* As a user, I want the app to remind me of my tasks every 2 hours via desktop notifications so I don't lose focus.
* As a user, I want to see my virtual creature lose health if I miss a task, so I feel a tangible consequence for failing.
* As a user, I want to be forced to type a random 50-character string to acknowledge my failure and reset my state, so the "punishment" is tedious and intentional.
* As a user, I want to view a weekly and monthly breakdown of my completed vs. failed tasks to track my long-term discipline.

## Functional Requirements
1. **Local Data Storage:** The app must store all tasks, historical data, and creature health states in a local `.json` or `.sqlite` file. This file MUST be added to `.gitignore` to ensure total privacy.
2. **Morning Interrogation:** On first launch each day, the app must use the OpenAI API to generate two dynamic questions based on the user's task completion data from the previous day.
3. **Daily Timetable:** The app must allow the user to input and track a daily schedule of tasks.
4. **Bi-Hourly Notifications:** The app must trigger native Mac desktop notifications every 2 hours summarizing current task status.
5. **Creature Health System:** The app must render a visual representation of a creature. Failing to complete scheduled tasks must programmatically deplete the creature's health score.
6. **Punishment Override:** If health depletes due to a failed task, the app must display a warning (e.g., "You have lost X health and must avoid dopamine sites for 1 hour"). To clear this warning/penalty state, the app must generate a random 50-character string that the user must type perfectly.
7. **Performance Reviews:** The app must compile a weekly and monthly summary view showing task completion percentages and the creature's average health.

## Non-Goals (Out of Scope)
* System-level application or network blocking (e.g., modifying `/etc/hosts` to block Instagram/TikTok). The app relies on the user's personal integrity to honor the 1-hour ban.
* Cloud synchronization or web-based dashboards. Data remains strictly local.
* Mobile app companion.

## Design Considerations
* **UI/UX:** A minimalist Mac desktop window. The most prominent visual element should be the creature and its current health bar.
* **Vibe:** The interface should feel strict, utilitarian, and slightly unforgiving. 

## Technical Considerations
* **Platform:** Mac OS native (can be built using Python/PyQt, Electron, Tauri, or Swift).
* **AI Integration:** Requires an input field for the user to securely store their OpenAI API key locally.
* **Privacy:** Ensure no personal schedule data is ever sent to OpenAI; only send metadata (e.g., "The user completed 4/5 tasks yesterday") to generate the daily questions.

## Success Metrics
* Task execution rate stabilizes above 85% week-over-week.
* User successfully maintains the creature's health above critical levels for 30 consecutive days.

## Open Questions
* What specific visual assets or emojis will be used to represent the creature and its varying health states?
* Should the schedule be strictly time-blocked (e.g., 09:00-10:00) or a flexible checklist to be completed by end-of-day?

# /tasks/prd-nlp-tasks.md

## Overview
Introduce a "Natural Language Task Input" feature. Instead of manually filling out individual task and time fields, the user can write a single paragraph describing their day. The system will use the OpenAI API to parse this text and automatically populate the local schedule table.

## Goals
* Radically reduce the friction of morning schedule creation.
* Strictly minimize OpenAI API token usage and costs.

## Functional Requirements
1. **UI Update:** Add a text area (e.g., "Describe your day...") and a "Generate Schedule" button above or alongside the current manual "Add Task" inputs. 
2. **One-Shot Parsing:** When triggered, the app must send the user's text to the OpenAI API using a single system prompt. It must NOT send any previous conversation history.
3. **Structured Output (JSON):** The API call must be configured to force a strict JSON output. The system prompt must instruct the AI to extract tasks and their start times, returning ONLY a JSON array of objects (e.g., `[{"title": "Workout", "time": "08:00"}, {"title": "Deep Work", "time": "09:30"}]`).
4. **Data Hydration:** Upon receiving the JSON response, the app must parse it and automatically populate the local `.json`/`.sqlite` database and update the UI table.
5. **Fallback:** Keep the manual "Add Task" inputs available as a fallback in case the API fails or the user wants to make a quick manual edit.

## Technical Considerations
* **Model Selection:** Use a fast, cheap model like `gpt-4o-mini` (or whichever is the current fastest/cheapest text model) rather than a heavy reasoning model, as this is a simple extraction task.
* **System Prompt:** The prompt must explicitly forbid the AI from returning conversational text (e.g., "Here is your schedule:").