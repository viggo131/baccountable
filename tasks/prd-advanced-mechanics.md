# /tasks/prd-advanced-mechanics.md

## Overview
Elevate the "Accountability Pet" from a basic checklist to an active, psychological focus enforcement tool. We are integrating the most effective mechanics from industry-leading habit and anti-doomscrolling apps (like Forest, Opal, and Finch) to create a high-friction environment against distraction and a high-emotional connection to the Creature.

## Core Mechanics Additions

### 1. Active "Deep Work" Shield (Inspired by Forest & Opal)
* **The Mechanic:** When a scheduled task begins, the app enters an active "Focus State."
* **Implementation:** The app monitors the currently active macOS window. If the user switches focus from their primary work applications to known distraction sites (e.g., browsers on Reddit, Twitter, YouTube) for more than 15 seconds, the Creature begins to rapidly hemorrhage health points.
* **Visual Feedback:** The app window flashes red, and the UI displays a real-time counter of how many times the user absentmindedly attempted to switch contexts during the session.

### 2. Emotional State Engine (Inspired by Finch & Kin)
* **The Mechanic:** Transition the Creature from a static health bar to dynamic emotional states to leverage emotional accountability.
* **Implementation:** The UI must visually reflect the user's streak and current health. 
    * *Thriving (100 HP, 3+ day streak):* Creature has a glowing aura or active, happy animation.
    * *Slipping (50-99 HP):* Creature looks tired or bored.
    * *Failing (<50 HP):* Creature looks visibly sick, sad, or distressed.
* **Goal:** Replace numerical punishment with psychological consequence.

### 3. The "Impulse Interception" Override (Inspired by One Sec)
* **The Mechanic:** Introduce severe psychological friction to bypassing the system or ignoring a task.
* **Implementation:** We are upgrading the 50-character override. Before the text input box even appears to type the 50 characters, the user must sit through a mandatory, unskippable 15-second breathing animation. 
* **Goal:** This breaks the impulsive dopamine loop of quickly dismissing a notification to get back to doomscrolling.

### 4. Continuous Routine Flow (Inspired by Routinery)
* **The Mechanic:** Prevent the user from losing momentum between tasks.
* **Implementation:** Once a task is completed, automatically start a 60-second transition timer to the next scheduled block. Display a bold, visual countdown to push the user directly into the next task without opening a window for distraction.

## Execution Directives for AI Agent
1.  Implement the Emotional State Engine first, updating the UI to change the Creature's visual asset based on the existing HP logic.
2.  Build the 15-second unskippable delay into the existing 50-character penalty screen.
3.  Draft a script for the Deep Work Shield to monitor active macOS windows safely and securely, and request user review before integrating it.