# Medicine-tracker
A lightweight Python prototype for tracking chronic disease medication adherence in small clinics. Simulates time to trigger reminders, flags missed doses, and generates follow-up reports. Designed with HIPAA-aware principles (anonymized patient IDs, minimal data).

# Chronic Disease Medication Tracker

A lightweight Python prototype for small clinics managing **diabetes** and
**hypertension** patients. Simulates medication schedules, fires reminders as
time advances, logs missed doses, and produces adherence reports for clinical
follow-up.

Built to demonstrate healthcare workflow understanding and **HIPAA-aware
design** — only anonymized patient IDs are stored, no names or PII.

---

## Why This Exists

Medication non-adherence is one of the biggest avoidable costs in chronic
disease care. A patient who misses two Metformin doses a week looks fine on
paper but trends toward worse outcomes over months. Small clinics rarely have
software to catch this early.

This project is a **minimal, dependency-free prototype** of what such a system
needs to do at its core:

1. Store a roster of patients and their medication schedules
2. Advance a clock and decide, at each moment, whether a dose is due,
   still within its grace window, or missed
3. Log every decision so clinicians can review adherence later
4. Report missed doses for follow-up calls

It is intentionally *not* a full EHR. It is a clean, readable reference for the
scheduling + adherence logic, written so it can be extended into a real tool.

---

## Features

- **Anonymized patient roster** — internal IDs (`PT-1001`) only, no PII
- **Multi-medication, multi-dose scheduling** — a patient can have several
  meds, each with several daily times
- **Simulated clock** — fast-forward an hour in one keystroke; the engine
  processes every scheduled dose in that window
- **30-minute grace window** — doses are only flagged missed after the
  scheduled time plus a buffer (patients run late; the system should not
  punish that)
- **Automatic missed-dose detection** — idempotent, so a dose is never
  double-logged
- **Manual dose confirmation** — record that a dose *was* taken before the
  deadline
- **Adherence summary** — per-patient percentage for quick triage
- **JSON persistence** — state survives across runs, with graceful fallback if
  the file is missing or corrupted
- **Zero dependencies** — pure Python standard library, runs anywhere

---

## Quick Start

### Requirements

- Python 3.9 or later
- No packages to install

### Run

You'll see a menu:

===== Chronic Med Tracker =====
1. List patients
2. Run reminder check (simulate next hour)
3. Mark a dose as taken
4. Missed dose report
5. Adherence summary
6. Save and exit

Suggested Demo Flow
Pick 1 to see the seeded patients and their schedules

Pick 2 to simulate the next hour — reminders and misses fire here

Pick 3 to confirm a dose as taken

Pick 4 to see the missed-dose report a nurse would act on

Pick 5 for adherence percentages

Pick 6 to persist and exit

Sample Output
Simulating an hour (Option 2):

Simulating time from 2025-01-15 07:00:00 to 2025-01-15 08:00:00 ...
  [REMINDER] PT-1001 -> Metformin 500 mg due at 2025-01-15 08:00
  [REMINDER] PT-1003 -> Metformin 850 mg due at 2025-01-15 08:00
Missed-dose report (Option 4):

==============================================================
 MISSED DOSE REPORT FOR CLINICAL FOLLOW-UP
==============================================================

Patient PT-1004  [hypertension]
   - Amlodipine: 2 missed dose(s)
   - Hydrochlorothiazide: 2 missed dose(s)

Patient PT-1001  [diabetes]
   - Metformin: 1 missed dose(s)

--------------------------------------------------------------
Note: only internal patient IDs are shown to minimize PHI.
==============================================================
Adherence summary (Option 5):

Adherence summary
----------------------------------------
PT-1001: 10 taken / 13 due (77% adherence)
PT-1002: 7 taken / 7 due (100% adherence)
PT-1003: 12 taken / 14 due (86% adherence)
PT-1004: 8 taken / 12 due (67% adherence)
How It Works
The system has four stages:


[1] Store patients & meds   (seed_patients, JSON load/save)
            ↓
[2] Build today's schedule  (build_schedule_for_day)
            ↓
[3] Advance clock → decide  (process_day, tick_clock)
            ↓
[4] Report for follow-up    (missed_dose_report, adherence_summary)
Data Model
Each patient is a plain Python dictionary — no database, no ORM:

python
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
}
dose_log is the append-only audit trail. Every taken or missed event is
recorded with a timestamp and never overwritten.

The Scheduling Engine
process_day() walks every scheduled dose for today and applies a simple
three-way decision:


if already logged          → skip (idempotent)
elif now ≥ due + grace     → mark MISSED, log it
elif now ≥ due             → fire REMINDER
else                       → do nothing (not due yet)
The 30-minute grace window is the key design choice: at 8:01 AM an 8:00 AM
dose is still a reminder, not a miss. Only at 8:30 does the system commit to
calling it missed.

07:59  →  nothing
08:00  →  REMINDER
08:29  →  REMINDER (still in grace)
08:30  →  MISSED (logged)
Because every dose has a unique composite key
(patient_id|med_name|ISO_timestamp), a dose can never be logged twice — even
if the clock passes it multiple times.

Simulated Clock
tick_clock() does not sleep. It does this:

python
future = datetime.now() + timedelta(hours=1)
process_day(patients, future)
So a whole day's reminders can be demoed in a few seconds. In production, the
same process_day() would be called every minute by a scheduler.

HIPAA-Aware Design
This is a prototype, not a certified system, but the design deliberately
follows several HIPAA minimum-necessary principles so the code models the
right shape:

Principle	How it's applied here
Minimum necessary data	Only an internal patient ID is stored — no names, DOB, address, phone, SSN, or insurance data.
Purpose limitation	The data is used only for scheduling and adherence — not for billing, analytics, or anything else.
Audit trail	dose_log is append-only; events are timestamped and never overwritten.
Local-only storage	Data lives in a local JSON file, not synced to any third party.
No real PHI	All patients in seed_patients() are synthetic.

What a production version would need
Encryption at rest and in transit

Access logging (who read which record, when)

Role-based access control (nurse sees adherence, not full history)

FHIR / EHR integration for real scheduling

SMS or email reminders instead of print()

A Business Associate Agreement with any messaging vendor

This section exists because knowing where the prototype stops is as
important as knowing what it does.

Project Structure

med_tracker/
├── med_tracker.py     # the entire application
├── README.md          # this file

The program is a single file on purpose — it is meant to be read top to bottom
in one sitting.

Function Reference
Function	Purpose
seed_patients()	Creates the anonymized starter dataset
load_data() / save_data()	JSON persistence with graceful fallback
parse_hhmm()	Converts "08:00" → (8, 0)
build_schedule_for_day()	Flattens nested patient data into a sorted dose list
already_logged()	Prevents duplicate logging for one dose
process_day()	Core engine — decides reminder / miss / skip
mark_taken()	Manual confirmation by patient or staff
missed_dose_report()	Clinician-facing follow-up list
adherence_summary()	Per-patient adherence percentage
tick_clock()	Fast-forwards simulated time and runs the engine
Extending It
Because data storage, scheduling logic, and reporting are separate functions,
each of these additions touches exactly one place:

Add a patient → append a dict to patients

Add a medication → append to that patient's medications

Change grace window → pass grace_minutes to process_day

Real reminders → replace the print in process_day with SMS/email

Real scheduling → swap tick_clock for APScheduler running
process_day(datetime.now()) every minute

Real reporting → export missed_dose_report to CSV or a clinician
dashboard

Limitations
Data persists as plain JSON on disk — fine for a demo, not for real PHI

No authentication or multi-user support

One clinic, one timezone, one clock

Adherence percentage is naïve (missed + taken only; doesn't account for
doses skipped by clinical decision)

These are intentional scope choices for a prototype, and each is noted above as
a clear path to a more production-shaped version.


