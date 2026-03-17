# /tasks/ui-improvement-loop.md

## Objective
Initiate an iterative self-improvement loop to modernize the "Accountability Pet" UI/UX. The core functionality (data storage, task tracking, health logic) works. The goal now is to elevate the visual design from a basic MVP to a polished, premium macOS application experience while smoothing out user friction.

## Phase 1: Layout & Aesthetic Polish
* **Color Palette & Contrast:** The current dark mode is too uniform. Implement a refined, modern dark theme (e.g., sleek charcoal backgrounds with subtle gradients or glassmorphism effects for the panels).
* **Typography:** Upgrade the font to a clean, modern sans-serif (like Inter or Roboto). Create clear visual hierarchies (larger headers, muted secondary text).
* **Spacing & Padding:** Increase the padding inside the main panels to give the elements room to breathe. The UI currently feels slightly cramped at the edges.

## Phase 2: UX Friction Reduction
* **Smart Time Inputs:** Fix the task creation input. Instead of throwing a validation error ("Times must be in HH:MM format") when the user types "09", the input should auto-format the time as the user types, or use a native time-picker dropdown. 
* **Empty States:** The "No tasks yet" and "No history yet" states are currently plain text. Replace these with engaging, stylized empty states (e.g., a faded icon and encouraging subtext).
* **Button States:** Add clear hover, active, and disabled states to the "Add Task" button.

## Phase 3: The Creature Experience
* **Visual Upgrade:** Replace the static cat emoji with a more engaging visual. If possible, utilize CSS animations (like a subtle breathing effect for "Thriving") to make the pet feel alive.
* **Health Bar Styling:** Modernize the health bar to look like a premium gaming UI element, perhaps with a subtle glow when full and a pulsing red effect when health drops low.

## Execution Rules for AI Agent
1. **Do not break core logic:** Ensure the local JSON/SQLite storage, penalty logic, and OpenAI integrations remain perfectly intact.
2. **Iterative Commits:** Make UI changes one component at a time. Do not attempt to rewrite the entire UI layer in a single pass.
3. **Review & Iterate:** After completing a phase, render the changes and wait for user approval before moving to the next.