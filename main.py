"""
PawPal+ Demo Script
Demonstrates core functionality through the terminal.
"""

from pawpal_system import Owner, Pet, Task, Scheduler, Frequency
from datetime import datetime

TODAY = datetime.now().strftime("%Y-%m-%d")


def main():
    # --- Setup ---
    owner = Owner(name="Alex")

    buddy = Pet(name="Buddy", species="Dog", breed="Golden Retriever", age=3)
    whiskers = Pet(name="Whiskers", species="Cat", breed="Siamese", age=5)

    owner.add_pet(buddy)
    owner.add_pet(whiskers)

    # --- Add tasks (intentionally out of order to test sorting) ---
    buddy.add_task(Task(
        description="Morning Walk",
        time="07:30",
        pet_name="Buddy",
        frequency=Frequency.DAILY,
        date=TODAY
    ))
    buddy.add_task(Task(
        description="Evening Walk",
        time="18:00",
        pet_name="Buddy",
        frequency=Frequency.DAILY,
        date=TODAY
    ))
    buddy.add_task(Task(
        description="Vet Appointment",
        time="10:00",
        pet_name="Buddy",
        frequency=Frequency.ONCE,
        date=TODAY
    ))

    whiskers.add_task(Task(
        description="Breakfast Feeding",
        time="08:00",
        pet_name="Whiskers",
        frequency=Frequency.DAILY,
        date=TODAY
    ))
    whiskers.add_task(Task(
        description="Medication",
        time="10:00",
        pet_name="Whiskers",
        frequency=Frequency.DAILY,
        date=TODAY
    ))
    whiskers.add_task(Task(
        description="Grooming Session",
        time="14:00",
        pet_name="Whiskers",
        frequency=Frequency.WEEKLY,
        date=TODAY
    ))

    scheduler = Scheduler(owner)

    # --- Today's Schedule (sorted) ---
    print("=" * 55)
    print(f"  PawPal+ Schedule for {TODAY}")
    print("=" * 55)

    schedule = scheduler.get_todays_schedule()
    for task in schedule:
        print(f"  {task}")

    # --- Conflict Detection ---
    print("\n" + "-" * 55)
    print("  Conflict Warnings")
    print("-" * 55)

    conflicts = scheduler.detect_conflicts()
    if conflicts:
        for warning in conflicts:
            print(f"  ⚠  {warning}")
    else:
        print("  No conflicts detected.")

    # --- Filter by Pet ---
    print("\n" + "-" * 55)
    print("  Buddy's Tasks")
    print("-" * 55)
    for task in scheduler.sort_by_time(scheduler.filter_by_pet("Buddy")):
        print(f"  {task}")

    # --- Mark a task complete and show recurrence ---
    print("\n" + "-" * 55)
    print("  Completing 'Morning Walk' for Buddy...")
    print("-" * 55)

    new_task = scheduler.mark_task_complete("Buddy", "Morning Walk")
    if new_task:
        print(f"  Recurring task created: {new_task}")
    else:
        print("  No recurrence (one-time task).")

    # --- Summary ---
    print("\n" + "-" * 55)
    print("  Daily Summary")
    print("-" * 55)
    summary = scheduler.get_summary()
    print(f"  Date:      {summary['date']}")
    print(f"  Total:     {summary['total']}")
    print(f"  Pending:   {summary['pending']}")
    print(f"  Completed: {summary['completed']}")
    print(f"  Conflicts: {summary['conflicts']}")
    print("=" * 55)


if __name__ == "__main__":
    main()
