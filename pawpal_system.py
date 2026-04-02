"""
PawPal+ Smart Pet Care Management System
Core logic layer containing Owner, Pet, Task, and Scheduler classes.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum


class Frequency(Enum):
    """Supported recurrence frequencies for tasks."""
    ONCE = "once"
    DAILY = "daily"
    WEEKLY = "weekly"


@dataclass
class Task:
    """Represents a single pet care activity."""
    description: str
    time: str  # "HH:MM" format
    pet_name: str
    frequency: Frequency = Frequency.ONCE
    completed: bool = False
    date: Optional[str] = None  # "YYYY-MM-DD" format

    def __post_init__(self):
        """Set default date to today if not provided."""
        if self.date is None:
            self.date = datetime.now().strftime("%Y-%m-%d")

    def mark_complete(self) -> Optional["Task"]:
        """Mark this task as complete. Returns a new Task if recurring."""
        self.completed = True
        if self.frequency == Frequency.DAILY:
            return self._create_next_occurrence(days=1)
        elif self.frequency == Frequency.WEEKLY:
            return self._create_next_occurrence(days=7)
        return None

    def _create_next_occurrence(self, days: int) -> "Task":
        """Generate the next occurrence of a recurring task."""
        current_date = datetime.strptime(self.date, "%Y-%m-%d")
        next_date = current_date + timedelta(days=days)
        return Task(
            description=self.description,
            time=self.time,
            pet_name=self.pet_name,
            frequency=self.frequency,
            completed=False,
            date=next_date.strftime("%Y-%m-%d")
        )

    def __repr__(self) -> str:
        status = "Done" if self.completed else "Pending"
        return f"[{status}] {self.time} - {self.description} ({self.pet_name})"


@dataclass
class Pet:
    """Stores pet details and manages its task list."""
    name: str
    species: str
    breed: str = ""
    age: int = 0
    tasks: list[Task] = field(default_factory=list)

    def add_task(self, task: Task):
        """Add a care task for this pet."""
        self.tasks.append(task)

    def remove_task(self, description: str) -> bool:
        """Remove a task by description. Returns True if found and removed."""
        for i, task in enumerate(self.tasks):
            if task.description == description:
                self.tasks.pop(i)
                return True
        return False

    def get_pending_tasks(self) -> list[Task]:
        """Retrieve all incomplete tasks for this pet."""
        return [t for t in self.tasks if not t.completed]

    def get_completed_tasks(self) -> list[Task]:
        """Retrieve all completed tasks for this pet."""
        return [t for t in self.tasks if t.completed]

    def __repr__(self) -> str:
        return f"{self.name} ({self.species}, {self.breed}, age {self.age})"


@dataclass
class Owner:
    """Manages multiple pets and provides access to all their data."""
    name: str
    pets: list[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet):
        """Register a new pet under this owner."""
        self.pets.append(pet)

    def remove_pet(self, pet_name: str) -> bool:
        """Remove a pet by name. Returns True if found and removed."""
        for i, pet in enumerate(self.pets):
            if pet.name == pet_name:
                self.pets.pop(i)
                return True
        return False

    def get_pet(self, pet_name: str) -> Optional[Pet]:
        """Look up a pet by name."""
        for pet in self.pets:
            if pet.name == pet_name:
                return pet
        return None

    def get_all_tasks(self) -> list[Task]:
        """Collect every task across all pets."""
        all_tasks = []
        for pet in self.pets:
            all_tasks.extend(pet.tasks)
        return all_tasks

    def __repr__(self) -> str:
        pet_names = ", ".join(p.name for p in self.pets)
        return f"Owner: {self.name} | Pets: [{pet_names}]"


class Scheduler:
    """The scheduling brain that organizes, sorts, filters, and detects conflicts."""

    def __init__(self, owner: Owner):
        """Initialize the scheduler with a reference to the owner."""
        self.owner = owner

    def get_todays_schedule(self, date: Optional[str] = None) -> list[Task]:
        """Retrieve all tasks for a given date, sorted by time."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        tasks = [t for t in self.owner.get_all_tasks() if t.date == date]
        return self.sort_by_time(tasks)

    def sort_by_time(self, tasks: Optional[list[Task]] = None) -> list[Task]:
        """Sort tasks chronologically by their HH:MM time string."""
        if tasks is None:
            tasks = self.owner.get_all_tasks()
        return sorted(tasks, key=lambda t: t.time)

    def filter_by_pet(self, pet_name: str) -> list[Task]:
        """Return all tasks belonging to a specific pet."""
        return [t for t in self.owner.get_all_tasks() if t.pet_name == pet_name]

    def filter_by_status(self, completed: bool = False) -> list[Task]:
        """Return tasks filtered by completion status."""
        return [t for t in self.owner.get_all_tasks() if t.completed == completed]

    def filter_by_pet_and_status(self, pet_name: str, completed: bool = False) -> list[Task]:
        """Return tasks for a specific pet filtered by completion status."""
        return [
            t for t in self.owner.get_all_tasks()
            if t.pet_name == pet_name and t.completed == completed
        ]

    def detect_conflicts(self, date: Optional[str] = None) -> list[str]:
        """Find tasks scheduled at the same time on a given date."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        day_tasks = [t for t in self.owner.get_all_tasks() if t.date == date and not t.completed]
        time_map: dict[str, list[Task]] = {}

        for task in day_tasks:
            if task.time not in time_map:
                time_map[task.time] = []
            time_map[task.time].append(task)

        warnings = []
        for time_slot, tasks in time_map.items():
            if len(tasks) > 1:
                descriptions = ", ".join(f"'{t.description}' ({t.pet_name})" for t in tasks)
                warnings.append(
                    f"Conflict at {time_slot}: {descriptions}"
                )
        return warnings

    def mark_task_complete(self, pet_name: str, description: str) -> Optional[Task]:
        """Mark a task as complete and handle recurrence if applicable."""
        pet = self.owner.get_pet(pet_name)
        if pet is None:
            return None
        for task in pet.tasks:
            if task.description == description and not task.completed:
                new_task = task.mark_complete()
                if new_task:
                    pet.add_task(new_task)
                return new_task
        return None

    def get_summary(self, date: Optional[str] = None) -> dict:
        """Generate a quick summary of the day's schedule."""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        day_tasks = [t for t in self.owner.get_all_tasks() if t.date == date]
        return {
            "date": date,
            "total": len(day_tasks),
            "pending": len([t for t in day_tasks if not t.completed]),
            "completed": len([t for t in day_tasks if t.completed]),
            "conflicts": len(self.detect_conflicts(date))
        }
