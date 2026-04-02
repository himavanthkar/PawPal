"""
PawPal+ Streamlit Application
Interactive UI for managing pet care schedules.
"""

import streamlit as st
from datetime import datetime
from pawpal_system import Owner, Pet, Task, Scheduler, Frequency

# --- Session State Initialization ---
if "owner" not in st.session_state:
    st.session_state.owner = Owner(name="My Household")

if "scheduler" not in st.session_state:
    st.session_state.scheduler = Scheduler(st.session_state.owner)

owner = st.session_state.owner
scheduler = st.session_state.scheduler

TODAY = datetime.now().strftime("%Y-%m-%d")

# --- Page Config ---
st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="wide")
st.title("🐾 PawPal+")
st.caption("Smart Pet Care Management System")

# --- Sidebar: Add Pet ---
with st.sidebar:
    st.header("Manage Pets")

    with st.expander("➕ Add a New Pet", expanded=len(owner.pets) == 0):
        pet_name = st.text_input("Pet Name")
        pet_species = st.selectbox("Species", ["Dog", "Cat", "Bird", "Fish", "Rabbit", "Other"])
        pet_breed = st.text_input("Breed (optional)")
        pet_age = st.number_input("Age", min_value=0, max_value=30, value=1)

        if st.button("Add Pet"):
            if pet_name.strip():
                if owner.get_pet(pet_name.strip()) is None:
                    new_pet = Pet(
                        name=pet_name.strip(),
                        species=pet_species,
                        breed=pet_breed.strip(),
                        age=pet_age
                    )
                    owner.add_pet(new_pet)
                    st.success(f"Added {pet_name}!")
                    st.rerun()
                else:
                    st.error(f"A pet named '{pet_name}' already exists.")
            else:
                st.warning("Please enter a pet name.")

    if owner.pets:
        st.divider()
        st.subheader("Your Pets")
        for pet in owner.pets:
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"**{pet.name}** — {pet.species}, age {pet.age}")
            with col2:
                if st.button("🗑️", key=f"remove_{pet.name}"):
                    owner.remove_pet(pet.name)
                    st.rerun()

# --- Main Content ---
if not owner.pets:
    st.info("Add your first pet using the sidebar to get started!")
else:
    # --- Add Task ---
    st.subheader("📋 Schedule a Task")

    col1, col2, col3 = st.columns(3)
    with col1:
        task_pet = st.selectbox("Pet", [p.name for p in owner.pets])
    with col2:
        task_desc = st.text_input("Task Description", placeholder="e.g., Morning Walk")
    with col3:
        task_time = st.time_input("Time")

    col4, col5 = st.columns(2)
    with col4:
        task_freq = st.selectbox("Frequency", ["Once", "Daily", "Weekly"])
    with col5:
        task_date = st.date_input("Date", value=datetime.now())

    if st.button("Add Task", type="primary"):
        if task_desc.strip():
            freq_map = {"Once": Frequency.ONCE, "Daily": Frequency.DAILY, "Weekly": Frequency.WEEKLY}
            new_task = Task(
                description=task_desc.strip(),
                time=task_time.strftime("%H:%M"),
                pet_name=task_pet,
                frequency=freq_map[task_freq],
                date=task_date.strftime("%Y-%m-%d")
            )
            pet = owner.get_pet(task_pet)
            pet.add_task(new_task)
            st.success(f"Scheduled '{task_desc}' for {task_pet} at {task_time.strftime('%H:%M')}!")
            st.rerun()
        else:
            st.warning("Please enter a task description.")

    st.divider()

    # --- Conflict Warnings ---
    conflicts = scheduler.detect_conflicts(TODAY)
    if conflicts:
        for warning in conflicts:
            st.warning(f"⚠️ {warning}")

    # --- Today's Schedule ---
    st.subheader(f"📅 Today's Schedule — {TODAY}")

    schedule = scheduler.get_todays_schedule(TODAY)

    if schedule:
        for task in schedule:
            col1, col2, col3, col4 = st.columns([1, 3, 2, 1])
            with col1:
                st.write(f"**{task.time}**")
            with col2:
                if task.completed:
                    st.write(f"~~{task.description}~~")
                else:
                    st.write(task.description)
            with col3:
                st.write(f"🐾 {task.pet_name}")
            with col4:
                if not task.completed:
                    if st.button("✅", key=f"done_{task.pet_name}_{task.description}_{task.time}"):
                        new_task = scheduler.mark_task_complete(task.pet_name, task.description)
                        if new_task:
                            st.toast(f"Recurring task created for {new_task.date}")
                        st.rerun()
                else:
                    st.write("Done")
    else:
        st.info("No tasks scheduled for today. Add one above!")

    # --- Summary ---
    st.divider()
    summary = scheduler.get_summary(TODAY)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Tasks", summary["total"])
    col2.metric("Pending", summary["pending"])
    col3.metric("Completed", summary["completed"])
    col4.metric("Conflicts", summary["conflicts"])

    # --- Filter View ---
    st.divider()
    st.subheader("🔍 Filter Tasks")

    filter_col1, filter_col2 = st.columns(2)
    with filter_col1:
        filter_pet = st.selectbox("Filter by Pet", ["All"] + [p.name for p in owner.pets], key="filter_pet")
    with filter_col2:
        filter_status = st.selectbox("Filter by Status", ["All", "Pending", "Completed"], key="filter_status")

    if filter_pet == "All":
        filtered = scheduler.sort_by_time()
    else:
        filtered = scheduler.sort_by_time(scheduler.filter_by_pet(filter_pet))

    if filter_status == "Pending":
        filtered = [t for t in filtered if not t.completed]
    elif filter_status == "Completed":
        filtered = [t for t in filtered if t.completed]

    if filtered:
        table_data = []
        for t in filtered:
            table_data.append({
                "Time": t.time,
                "Task": t.description,
                "Pet": t.pet_name,
                "Frequency": t.frequency.value.capitalize(),
                "Date": t.date,
                "Status": "Done" if t.completed else "Pending"
            })
        st.table(table_data)
    else:
        st.info("No tasks match your filters.")
