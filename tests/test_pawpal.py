"""
PawPal+ Automated Test Suite
Verifies core functionality: task management, sorting, recurrence, and conflict detection.
"""

import pytest
from datetime import datetime, timedelta
from pawpal_system import Owner, Pet, Task, Scheduler, Frequency

TODAY = datetime.now().strftime("%Y-%m-%d")


# --- Fixtures ---

@pytest.fixture
def sample_owner():
    """Create a fully populated owner for testing."""
    owner = Owner(name="TestOwner")
    dog = Pet(name="Rex", species="Dog", breed="Lab", age=2)
    cat = Pet(name="Mimi", species="Cat", breed="Persian", age=4)
    owner.add_pet(dog)
    owner.add_pet(cat)
    return owner


@pytest.fixture
def scheduler(sample_owner):
    """Create a scheduler linked to the sample owner."""
    return Scheduler(sample_owner)


# --- Task Completion ---

def test_mark_complete_changes_status():
    task = Task(description="Feed", time="08:00", pet_name="Rex")
    assert task.completed is False
    task.mark_complete()
    assert task.completed is True


def test_mark_complete_one_time_returns_none():
    task = Task(description="Vet Visit", time="10:00", pet_name="Rex", frequency=Frequency.ONCE)
    result = task.mark_complete()
    assert result is None


# --- Task Addition ---

def test_add_task_increases_count():
    pet = Pet(name="Rex", species="Dog")
    assert len(pet.tasks) == 0
    pet.add_task(Task(description="Walk", time="07:00", pet_name="Rex"))
    assert len(pet.tasks) == 1
    pet.add_task(Task(description="Feed", time="08:00", pet_name="Rex"))
    assert len(pet.tasks) == 2


def test_remove_task_by_description():
    pet = Pet(name="Rex", species="Dog")
    pet.add_task(Task(description="Walk", time="07:00", pet_name="Rex"))
    assert pet.remove_task("Walk") is True
    assert len(pet.tasks) == 0


def test_remove_nonexistent_task_returns_false():
    pet = Pet(name="Rex", species="Dog")
    assert pet.remove_task("Nonexistent") is False


# --- Sorting ---

def test_sort_by_time_returns_chronological(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    rex.add_task(Task(description="Evening Walk", time="18:00", pet_name="Rex", date=TODAY))
    rex.add_task(Task(description="Morning Walk", time="07:00", pet_name="Rex", date=TODAY))
    rex.add_task(Task(description="Lunch Feed", time="12:00", pet_name="Rex", date=TODAY))

    sorted_tasks = scheduler.sort_by_time(rex.tasks)
    times = [t.time for t in sorted_tasks]
    assert times == ["07:00", "12:00", "18:00"]


# --- Recurrence ---

def test_daily_recurrence_creates_next_day():
    task = Task(
        description="Morning Walk",
        time="07:30",
        pet_name="Rex",
        frequency=Frequency.DAILY,
        date=TODAY
    )
    new_task = task.mark_complete()
    assert new_task is not None
    expected_date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    assert new_task.date == expected_date
    assert new_task.completed is False
    assert new_task.description == "Morning Walk"


def test_weekly_recurrence_creates_next_week():
    task = Task(
        description="Grooming",
        time="14:00",
        pet_name="Mimi",
        frequency=Frequency.WEEKLY,
        date=TODAY
    )
    new_task = task.mark_complete()
    assert new_task is not None
    expected_date = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
    assert new_task.date == expected_date


def test_scheduler_mark_complete_adds_recurring(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    rex.add_task(Task(
        description="Walk",
        time="07:00",
        pet_name="Rex",
        frequency=Frequency.DAILY,
        date=TODAY
    ))
    initial_count = len(rex.tasks)
    scheduler.mark_task_complete("Rex", "Walk")
    assert len(rex.tasks) == initial_count + 1


# --- Conflict Detection ---

def test_detect_conflicts_flags_same_time(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    mimi = sample_owner.get_pet("Mimi")
    rex.add_task(Task(description="Vet Visit", time="10:00", pet_name="Rex", date=TODAY))
    mimi.add_task(Task(description="Medication", time="10:00", pet_name="Mimi", date=TODAY))

    conflicts = scheduler.detect_conflicts(TODAY)
    assert len(conflicts) == 1
    assert "10:00" in conflicts[0]


def test_no_conflicts_when_different_times(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    rex.add_task(Task(description="Walk", time="07:00", pet_name="Rex", date=TODAY))
    rex.add_task(Task(description="Feed", time="08:00", pet_name="Rex", date=TODAY))

    conflicts = scheduler.detect_conflicts(TODAY)
    assert len(conflicts) == 0


# --- Filtering ---

def test_filter_by_pet(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    mimi = sample_owner.get_pet("Mimi")
    rex.add_task(Task(description="Walk", time="07:00", pet_name="Rex"))
    mimi.add_task(Task(description="Feed", time="08:00", pet_name="Mimi"))

    rex_tasks = scheduler.filter_by_pet("Rex")
    assert all(t.pet_name == "Rex" for t in rex_tasks)
    assert len(rex_tasks) == 1


def test_filter_by_status(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    t1 = Task(description="Walk", time="07:00", pet_name="Rex")
    t2 = Task(description="Feed", time="08:00", pet_name="Rex")
    t1.mark_complete()
    rex.add_task(t1)
    rex.add_task(t2)

    pending = scheduler.filter_by_status(completed=False)
    completed = scheduler.filter_by_status(completed=True)
    assert len(pending) == 1
    assert len(completed) == 1


# --- Edge Cases ---

def test_empty_pet_has_no_tasks():
    pet = Pet(name="Ghost", species="Hamster")
    assert len(pet.tasks) == 0
    assert pet.get_pending_tasks() == []
    assert pet.get_completed_tasks() == []


def test_owner_with_no_pets():
    owner = Owner(name="Empty")
    scheduler = Scheduler(owner)
    assert scheduler.get_todays_schedule() == []
    assert scheduler.detect_conflicts() == []


def test_get_pet_returns_none_for_unknown(sample_owner):
    assert sample_owner.get_pet("Unknown") is None


def test_summary_counts(sample_owner, scheduler):
    rex = sample_owner.get_pet("Rex")
    rex.add_task(Task(description="Walk", time="07:00", pet_name="Rex", date=TODAY))
    rex.add_task(Task(description="Feed", time="08:00", pet_name="Rex", date=TODAY))
    scheduler.mark_task_complete("Rex", "Walk")

    summary = scheduler.get_summary(TODAY)
    assert summary["total"] == 2
    assert summary["pending"] == 1
    assert summary["completed"] == 1
