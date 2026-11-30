# Project Statement

## Chronic Disease Medication Tracking and Reminder System

---

## Purpose

This project is a lightweight, dependency-free prototype of a medication
adherence tracking system for small clinics managing chronic disease patients
(diabetes and hypertension).

Medication non-adherence is one of the most significant yet under-addressed
problems in chronic disease care. A patient who misses two doses of Metformin
per week may appear stable during a short visit but trends toward worse
outcomes over months — often without anyone noticing until complications
arise. Small clinics rarely have software to catch non-adherence early, and
commercial EHR modules are frequently too expensive or too heavy for their
needs.

This project exists to demonstrate what such a system needs to do at its core:
track schedules, simulate time, flag missed doses, and surface that
information for clinical follow-up — all in a single readable Python file.

---

## What This Project Is

- A **working prototype** of the scheduling and adherence logic that a real
  clinic-facing system would need
- A **reference implementation** written to be read top-to-bottom in one
  sitting, so the logic is fully transparent
- A **demonstration of HIPAA-aware design thinking** applied from the first
  line of code, not bolted on afterward
- A **portfolio piece** for health-informatics work, meant to show that the
  author understands both the clinical workflow and the privacy constraints
  that surround it

## What This Project Is Not

- **Not a certified or production medical device.** It does not diagnose,
  treat, or make clinical decisions.
- **Not a real EHR.** It does not handle billing, encounters, labs, imaging,
  or full patient records.
- **Not a substitute for professional clinical judgment.** Any output it
  produces is a signal for a clinician to review, not a decision.
- **Not handling real PHI.** All patients in the seeded dataset are
  synthetic. Only internal IDs are used. No names, dates of birth, addresses,
  or insurance data are stored anywhere in the code or the JSON file it
  writes.

---

## Design Principles

The project is intentionally built around four principles:

### 1. Minimum necessary data (HIPAA-aligned)

Only the data required to schedule a dose and detect a gap is retained. No
identifiers beyond an internal patient ID. This follows the HIPAA
minimum-necessary standard, which is one of the most commonly misunderstood —
and most commonly violated — parts of healthcare software design.

### 2. Append-only audit trail

Every taken or missed dose is logged with a timestamp and never overwritten.
If a clinician reviews adherence later, they can see exactly what the system
decided and when. This models a core compliance principle: records of
clinical relevance should be auditable, not mutable.

### 3. A grace window, because patients are human

A dose scheduled for 8:00 AM is not "missed" at 8:01 AM. The system waits 30
minutes past the scheduled time before committing to a miss. This is a
deliberate clinical design choice — not a technical shortcut — and it reflects
what adherence actually looks like in practice.

### 4. Separation of concerns

Data storage, scheduling logic, reminder delivery, and reporting are separate
functions. This means each piece can be extended independently. Swapping the
`print()` reminder for an SMS call, or the JSON store for an encrypted
database, does not require rewriting the scheduling engine.

---

## Scope and Limitations

This is explicitly a prototype. Its boundaries are clear:

- **Storage:** plain JSON on the local filesystem. Fine for demonstration,
  not acceptable for real patient data.
- **Authentication:** none. Single-user terminal application.
- **Time:** single clinic, single timezone, single clock.
- **Reminders:** printed to the terminal, not delivered over any channel.
- **Adherence calculation:** naive percentage of taken / (taken + missed).
  Does not account for doses clinically skipped by a provider.

Each of these is a known and deliberate scope decision, documented in the
README, and each maps to a clear path forward for a production-shaped
version.

---

## What a Production Version Would Need

To evolve this prototype into something deployable in a real clinic, the
following would be required:

- **Encryption at rest and in transit** for any stored data
- **Access logging** — every read of a patient record recorded with user,
  timestamp, and purpose
- **Role-based access control** — a nurse sees adherence, not full history;
  a billing clerk sees neither
- **FHIR / EHR integration** for real scheduling and medication reconciliation
- **SMS or email delivery** with a Business Associate Agreement for the
  messaging vendor
- **Multi-user authentication** and audit trails
- **Clinician override** capability for doses appropriately skipped by
  clinical decision
- **Data retention policy** enforcement (how long adherence records are kept,
  when they are purged)

Naming these requirements is part of the project's point. Knowing where a
prototype stops is as important as knowing what it does.

---

## Intended Audience

This project is written for:

- **Reviewers and interviewers** in health informatics, clinical software, or
  digital health roles who want to see applied understanding of HIPAA, chronic
  disease workflows, and clinical software design
- **Students** learning how healthcare scheduling and adherence logic works
  in practice
- **Developers** who want a readable, self-contained reference for the core
  scheduling engine before building their own version

---

## Author's Intent

The intent is not to ship a medical product. The intent is to demonstrate,
in code that anyone can read in fifteen minutes, that the author understands:

1. The clinical problem of medication non-adherence
2. The technical shape of a scheduling and reminder system
3. The privacy and compliance constraints that surround healthcare data
4. The difference between a prototype and a production system — and what
   bridges the two

Every design decision in this repository should be traceable to one of those
four goals.

---

## License

MIT — see [LICENSE](LICENSE) for details.

This prototype is provided as-is, with no warranty, and is not intended for
clinical use.