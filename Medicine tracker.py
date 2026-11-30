
import json
import os
from datetime import datetime, timedelta


DATA_FILE = "clinic_data.json"


# ----------------------------------------------------------------------
# Patient / medication setup
# ----------------------------------------------------------------------

def seed_patients():
    """Create a small starter set of anonymized patients."""
    return [
        {
            "patient_id": "PT-1001",
            "condition": "diabetes",
            "medications": [
                {
                    "name": "Metformin",
                    "dosage": "500 mg",
                    "frequency_per_day": 2,
                    "times": ["08:00", "20:00"],
                }
            ],
            "dose_log": [],
        },
        {
            "patient_id": "PT-1002",
            "condition": "hypertension",
            "medications": [
                {
                    "name": "Lisinopril",
                    "dosage": "10 mg",
                    "frequency_per_day": 1,
                    "times": ["09:00"],
                }
            ],
            "dose_log": [],
        },
        {
            "patient_id": "PT-1003",
            "condition": "diabetes",
            "medications": [
                {
                    "name": "Insulin glargine",
                    "dosage": "20 units",
                    "frequency_per_day": 1,
                    "times": ["22:00"],
                },
                {
                    "name": "Metformin",
                    "dosage": "850 mg",
                    "frequency_per_day": 2,
                    "times": ["08:00", "20:00"],
                },
            ],
            "dose_log": [],
        },
        {
            "patient_id": "PT-1004",
            "condition": "hypertension",
            "medications": [
                {
                    "name": "Amlodipine",
                    "dosage": "5 mg",
                    "frequency_per_day": 1,
                    "times": ["07:30"],
                },
                {
                    "name": "Hydrochlorothiazide",
                    "dosage": "25 mg",
                    "frequency_per_day": 1,
                    "times": ["07:30"],
                },
            ],
            "dose_log": [],
        },
    ]


# ----------------------------------------------------------------------
# Persistence (optional, keeps state between runs)
# ----------------------------------------------------------------------

def load_data():
    if not os.path.exists(DATA_FILE):
        return None
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print("Warning: could not read saved data, starting fresh.")
        return None


def save_data(state):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


# ----------------------------------------------------------------------
# Scheduling helpers
# ----------------------------------------------------------------------

def parse_hhmm(text):
    hour, minute = text.split(":")
    return int(hour), int(minute)


def build_schedule_for_day(patients, day):
    """
    Returns a flat list of scheduled doses for one calendar day.
    Each entry: (datetime, patient_id, med_name, dosage, status_key)
    status_key is a unique string we can later mark taken/missed.
    """
    schedule = []
    for patient in patients:
        for med in patient["medications"]:
            for t in med["times"]:
                hour, minute = parse_hhmm(t)
                when = day.replace(hour=hour, minute=minute, second=0, microsecond=0)
                key = f"{patient['patient_id']}|{med['name']}|{when.isoformat()}"
                schedule.append(
                    {
                        "when": when,
                        "patient_id": patient["patient_id"],
                        "medication": med["name"],
                        "dosage": med["dosage"],
                        "key": key,
                    }
                )
    schedule.sort(key=lambda d: d["when"])
    return schedule


def already_logged(patient, key):
    return any(entry["key"] == key for entry in patient["dose_log"])


# ----------------------------------------------------------------------
# Reminder engine (simulated clock)
# ----------------------------------------------------------------------

def process_day(patients, current_time, grace_minutes=30):
    """
    Walk through every scheduled dose for today. If the dose time has
    passed by more than `grace_minutes` and there is no log entry,
    either mark it as missed or remind the user to confirm it.
    Returns a list of reminders/missed events for display.
    """
    events = []
    today = current_time.replace(hour=0, minute=0, second=0, microsecond=0)
    schedule = build_schedule_for_day(patients, today)

    for dose in schedule:
        patient = next(p for p in patients if p["patient_id"] == dose["patient_id"])
        if already_logged(patient, dose["key"]):
            continue

        due = dose["when"]
        deadline = due + timedelta(minutes=grace_minutes)

        if current_time >= deadline:
            # Too late: flag as missed
            event = {
                "type": "MISSED",
                "patient_id": dose["patient_id"],
                "medication": dose["medication"],
                "dosage": dose["dosage"],
                "scheduled": due.strftime("%Y-%m-%d %H:%M"),
            }
            patient["dose_log"].append(
                {"key": dose["key"], "status": "missed",
                 "logged_at": current_time.isoformat()}
            )
            events.append(event)
        elif current_time >= due:
            # Currently in the reminder window
            event = {
                "type": "REMINDER",
                "patient_id": dose["patient_id"],
                "medication": dose["medication"],
                "dosage": dose["dosage"],
                "scheduled": due.strftime("%Y-%m-%d %H:%M"),
            }
            events.append(event)

    return events


def mark_taken(patients, patient_id, med_name, when_str):
    """Manually confirm that a scheduled dose was taken."""
    for patient in patients:
        if patient["patient_id"] != patient_id:
            continue
        for med in patient["medications"]:
            if med["name"] != med_name:
                continue
            key = f"{patient_id}|{med_name}|{when_str}"
            if not already_logged(patient, key):
                patient["dose_log"].append(
                    {
                        "key": key,
                        "status": "taken",
                        "logged_at": datetime.now().isoformat(),
                    }
                )
                return True
    return False


# ----------------------------------------------------------------------
# Reporting
# ----------------------------------------------------------------------

def missed_dose_report(patients):
    print("\n" + "=" * 62)
    print(" MISSED DOSE REPORT FOR CLINICAL FOLLOW-UP")
    print("=" * 62)

    any_missed = False
    for patient in patients:
        missed = [e for e in patient["dose_log"] if e["status"] == "missed"]
        if not missed:
            continue
        any_missed = True
        print(f"\nPatient {patient['patient_id']}  [{patient['condition']}]")
        # Group by medication for readability
        counts = {}
        for m in missed:
            med = m["key"].split("|")[1]
            counts[med] = counts.get(med, 0) + 1
        for med, count in counts.items():
            print(f"   - {med}: {count} missed dose(s)")

    if not any_missed:
        print("\nNo missed doses on record. Great adherence!")

    print("\n" + "-" * 62)
    print("Note: only internal patient IDs are shown to minimize PHI.")
    print("=" * 62 + "\n")


def adherence_summary(patients):
    print("\nAdherence summary")
    print("-" * 40)
    for patient in patients:
        log = patient["dose_log"]
        if not log:
            print(f"{patient['patient_id']}: no doses logged yet")
            continue
        taken = sum(1 for e in log if e["status"] == "taken")
        missed = sum(1 for e in log if e["status"] == "missed")
        total = taken + missed
        pct = (taken / total * 100) if total else 0
        print(f"{patient['patient_id']}: {taken} taken / {total} due "
              f"({pct:.0f}% adherence)")


# ----------------------------------------------------------------------
# Interactive menu
# ----------------------------------------------------------------------

def show_patients(patients):
    print("\nCurrent patients (anonymized):")
    print("-" * 55)
    for p in patients:
        print(f"  {p['patient_id']}  condition={p['condition']}")
        for med in p["medications"]:
            times = ", ".join(med["times"])
            print(f"     {med['name']} {med['dosage']} "
                  f"({med['frequency_per_day']}x/day at {times})")
    print()


def manual_take_prompt(patients):
    print("\nEnter dose to confirm as taken.")
    pid = input("  Patient ID (e.g. PT-1001): ").strip()
    med = input("  Medication name: ").strip()
    when = input("  Scheduled time (YYYY-MM-DDTHH:MM:SS): ").strip()
    if mark_taken(patients, pid, med, when):
        print("  Recorded.")
    else:
        print("  Could not match that dose. Check the values.")


def tick_clock(patients, hours=1):
    """Advance the simulated clock and process reminders."""
    now = datetime.now().replace(microsecond=0)
    future = now + timedelta(hours=hours)
    print(f"\nSimulating time from {now} to {future} ...")
    events = process_day(patients, future)

    if not events:
        print("  No reminders or missed doses in this window.")
        return

    for ev in events:
        if ev["type"] == "REMINDER":
            print(f"  [REMINDER] {ev['patient_id']} -> {ev['medication']} "
                  f"{ev['dosage']} due at {ev['scheduled']}")
        else:
            print(f"  [MISSED]   {ev['patient_id']} missed {ev['medication']} "
                  f"scheduled {ev['scheduled']}")


def main():
    saved = load_data()
    if saved:
        patients = saved["patients"]
    else:
        patients = seed_patients()

    while True:
        print("\n===== Chronic Med Tracker =====")
        print("1. List patients")
        print("2. Run reminder check (simulate next hour)")
        print("3. Mark a dose as taken")
        print("4. Missed dose report")
        print("5. Adherence summary")
        print("6. Save and exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            show_patients(patients)
        elif choice == "2":
            tick_clock(patients, hours=1)
        elif choice == "3":
            manual_take_prompt(patients)
        elif choice == "4":
            missed_dose_report(patients)
        elif choice == "5":
            adherence_summary(patients)
        elif choice == "6":
            save_data({"patients": patients})
            print("Saved. Goodbye.")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()