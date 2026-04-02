# 🐾 PawPal+

A smart pet care management system that helps owners keep their pets happy and healthy. Track feedings, walks, medications, and appointments with intelligent scheduling, conflict detection, and recurring task automation.

## Features

- **Multi-Pet Management** — Register and manage multiple pets with species, breed, and age details
- **Task Scheduling** — Create care tasks with specific times, dates, and descriptions
- **Sorting by Time** — All schedules are displayed in chronological order using efficient time-based sorting
- **Conflict Warnings** — Automatic detection when two or more tasks are scheduled at the same time
- **Daily Recurrence** — Daily and weekly tasks automatically generate their next occurrence when completed
- **Filtering** — View tasks by specific pet, by completion status, or both
- **Dashboard Summary** — At-a-glance metrics showing total, pending, completed tasks, and active conflicts

## Architecture

The system follows a clean separation between data and logic:

| Class | Responsibility |
|-------|---------------|
| `Task` | Single care activity with time, date, frequency, and completion state |
| `Pet` | Pet details and its associated task list |
| `Owner` | Manages multiple pets; single source of truth for all data |
| `Scheduler` | Sorting, filtering, conflict detection, and recurrence handling |

## Smarter Scheduling

PawPal+ goes beyond a basic to-do list with four algorithmic features:

1. **Chronological Sorting** — Tasks are sorted by "HH:MM" time strings using `sorted()` with a lambda key. Zero-padded format ensures correct lexicographic ordering.
2. **Conflict Detection** — Groups pending tasks by time slot per date. Any slot with 2+ tasks generates a user-facing warning.
3. **Recurring Tasks** — `Task.mark_complete()` uses `timedelta` to compute the next date for daily (+1 day) or weekly (+7 days) tasks and returns a new instance.
4. **Multi-Axis Filtering** — Filter by pet name, completion status, or both. Composable with sorting for flexible schedule views.

## Setup

```bash
# Clone the repo
git clone https://github.com/himavanthkar/PawPal.git
cd PawPal

# Install dependencies
pip install streamlit pytest

# Run the CLI demo
python main.py

# Run the Streamlit app
streamlit run app.py
```

## Testing PawPal+

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The test suite covers 17 tests across these areas:

- Task completion and status changes
- Task addition and removal
- Chronological sorting correctness
- Daily and weekly recurrence logic
- Conflict detection (same time, different times)
- Filtering by pet and status
- Edge cases (empty pets, no pets, unknown pet lookup)
- Summary count accuracy

**Confidence Level: ⭐⭐⭐⭐⭐** — All 17 tests pass consistently. Core logic, edge cases, and algorithmic features are all covered.

## 📸 Demo

![PawPal App UML](uml_final.png)

## Project Structure

```
pawpal-plus/
├── pawpal_system.py    # Core logic layer (Owner, Pet, Task, Scheduler)
├── app.py              # Streamlit UI
├── main.py             # CLI demo script
├── reflection.md       # Design and process reflection
├── README.md           # This file
├── uml_final.png       # Final UML class diagram
├── uml_final.mmd       # Mermaid source for UML diagram
└── tests/
    └── test_pawpal.py  # Automated test suite (17 tests)
```

## UML Diagram

```mermaid
classDiagram
    class Task {
        +str description
        +str time
        +str pet_name
        +Frequency frequency
        +bool completed
        +str date
        +mark_complete() Task
        -_create_next_occurrence(days) Task
    }

    class Pet {
        +str name
        +str species
        +str breed
        +int age
        +list~Task~ tasks
        +add_task(task)
        +remove_task(description) bool
        +get_pending_tasks() list~Task~
        +get_completed_tasks() list~Task~
    }

    class Owner {
        +str name
        +list~Pet~ pets
        +add_pet(pet)
        +remove_pet(pet_name) bool
        +get_pet(pet_name) Pet
        +get_all_tasks() list~Task~
    }

    class Scheduler {
        +Owner owner
        +get_todays_schedule(date) list~Task~
        +sort_by_time(tasks) list~Task~
        +filter_by_pet(pet_name) list~Task~
        +filter_by_status(completed) list~Task~
        +detect_conflicts(date) list~str~
        +mark_task_complete(pet_name, desc) Task
        +get_summary(date) dict
    }

    class Frequency {
        <<enumeration>>
        ONCE
        DAILY
        WEEKLY
    }

    Owner "1" --> "*" Pet : has
    Pet "1" --> "*" Task : has
    Task --> Frequency : uses
    Scheduler --> Owner : references
```
