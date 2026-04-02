# PawPal+ Reflection

## System Design

### Core Actions
The three core actions a user should be able to perform in PawPal+:

1. **Add and manage pets** — Register pets with their details (name, species, breed, age) and remove them when needed.
2. **Schedule care tasks** — Create feeding, walking, medication, and appointment tasks with specific times, dates, and recurrence patterns.
3. **View and organize the daily schedule** — See all tasks for the day sorted chronologically, with conflict warnings and filtering options.

### 1a. Initial Design

I chose four core classes based on the real-world relationships in pet care:

- **Task** — Represents a single activity (description, time, date, frequency, completion status). Implemented as a dataclass to keep it clean and data-focused. Handles its own completion logic and knows how to generate recurring instances.
- **Pet** — Holds pet details and owns a list of Tasks. Responsible for adding/removing its own tasks and filtering by status.
- **Owner** — Manages multiple Pets and acts as the entry point for collecting all tasks across the household.
- **Scheduler** — The "brain" that operates on the Owner's data. Handles sorting, filtering, conflict detection, and task completion with recurrence. Keeps algorithmic logic separate from data storage.

The key design decision was making the Scheduler reference the Owner rather than storing tasks independently. This means there's a single source of truth for all pet and task data, and the Scheduler only reads and operates on it.

### 1b. Design Changes

After reviewing the initial skeleton, I made the following adjustments:

- **Added a `Frequency` enum** instead of using raw strings. This prevents typos and makes the recurrence logic more reliable. The suggestion came from Copilot pointing out that string comparisons for frequency could be error-prone.
- **Added a `date` field to Task** — The initial design only had `time`, which made it impossible to distinguish between today's tasks and future ones. This was caught when building the `get_todays_schedule()` method.
- **Moved recurrence logic into `Task.mark_complete()`** — Originally the Scheduler was responsible for creating the next occurrence, but it made more sense for the Task to own its own recurrence behavior. The Scheduler just calls it and adds the result.
- **Added `get_summary()` to Scheduler** — Wasn't in the original UML but turned out to be essential for the dashboard metrics in the Streamlit UI.

---

## Algorithmic Layer

### 2a. Algorithms Implemented

**Sorting by Time** — Used Python's `sorted()` with a lambda key on the `time` string attribute. Since times are stored in "HH:MM" format, lexicographic sorting produces correct chronological order without needing to parse into datetime objects.

**Filtering** — Implemented three filter methods: by pet name, by completion status, and a combined filter. Each uses list comprehensions over the owner's aggregated task list.

**Recurring Task Automation** — When a daily or weekly task is marked complete, `Task.mark_complete()` uses `timedelta` to calculate the next date and returns a fresh Task instance. The Scheduler catches this return value and adds it to the pet's task list.

**Conflict Detection** — Groups all pending tasks for a given date by time slot using a dictionary. Any time slot with more than one task generates a warning string. This catches both same-pet and cross-pet conflicts.

### 2b. Tradeoffs

The conflict detection only checks for **exact time matches** — two tasks at "10:00" will be flagged, but "10:00" and "10:15" won't, even though they might overlap in practice. A more sophisticated approach would track task durations and check for overlapping intervals, but that adds complexity that isn't needed for a basic scheduling app. The current approach keeps the logic simple and readable, and covers the most common conflict scenario (accidentally double-booking a time slot).

Another tradeoff: sorting relies on string comparison of "HH:MM" format. This works because the format is zero-padded and consistent, but it would break if someone entered "9:00" instead of "09:00". The `time_input` widget in Streamlit prevents this in the UI, but the backend doesn't enforce it independently. A production system would validate or normalize time formats on input.

---

## Copilot Strategy

### Which features were most effective?
Inline Chat was the most useful for implementing individual methods. I could highlight a method stub and ask for the implementation with full context of the surrounding class. Agent Mode was great for scaffolding the test suite since it could see the whole codebase and generate tests that matched the actual method signatures.

### One suggestion I rejected
Copilot suggested using a priority queue (heapq) for the Scheduler's sorting logic. While technically efficient for incremental insertions, it was overkill for this use case. The schedule is rebuilt on each page load with at most a few dozen tasks, so `sorted()` is more readable and fast enough. I kept the simple approach.

### Separate chat sessions
Using separate chat sessions for design vs. implementation vs. testing helped keep Copilot's context focused. When I mixed design questions with debugging in the same session, the suggestions became less relevant because the context window was cluttered. Starting fresh for testing meant Copilot could focus entirely on pytest patterns.

### Lead architect takeaway
The biggest lesson was that Copilot works best when I know exactly what I want and use it to write it faster, not when I'm unsure and hoping it'll figure things out. When I gave vague prompts, I got generic code. When I described a specific data flow or algorithm, the output was immediately usable. The human's job is the architecture and judgment calls. The tool handles the boilerplate.
