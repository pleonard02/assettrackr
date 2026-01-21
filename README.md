# AssetTrackr

AssetTrackr is a **command-line IT asset management, ticketing, and security audit system**
that models real-world internal tooling used by IT Operations, Support, and Security teams.

It manages **hardware assets, employees, technicians, tickets, repairs, and security events**
with automated workflows that mirror enterprise IT + HR processes — including **offboarding
risk detection and escalation**.

---

## Why AssetTrackr Exists

In real organizations, asset loss and security incidents don’t happen because people are careless —
they happen because **processes break down**.

AssetTrackr enforces controls around:

- Employee termination and asset recovery
- High-risk asset tracking
- Auditability of security-relevant actions
- Cost accountability for repairs and damage
- Idempotent workflows that prevent duplicate incidents

This project prioritizes **operational realism over CRUD simplicity**.

---

## Core Capabilities

### Asset Management
- Register and manage hardware assets (laptops, phones, tablets, etc.)
- Track asset lifecycle states:
  - `in_stock`, `assigned`, `needs_setup`, `repair`, `ready_for_pickup`, `retired`
- Enforce valid state transitions
- Assign assets to employees and physical locations
- Prevent invalid assignments based on employee or asset status

---

### Employee & Offboarding Automation
- Maintain employee records with employment status:
  - `active`, `leave`, `terminated`
- Automated offboarding workflow on termination:
  - Detects all assigned assets
  - Creates a recovery ticket with automatic priority escalation
  - Logs a linked security audit event
  - Prevents duplicate offboarding actions (idempotent design)

---

### Ticketing System
- Create and manage IT support tickets
- Assign tickets to **active technicians only**
- Track ticket lifecycle:
  - `open`, `assigned`, `in_progress`, `resolved`, `closed`
- Priority levels:
  - `low`, `medium`, `high`, `critical`
- Tickets can link to assets, employees, and security events

---

### Technician Management
- Manage IT technicians with active/inactive status
- Enforce assignment rules
- Automated technician alerts on ticket assignment (email)

---

### Repairs & Cost Tracking
- Log repairs with structured metadata:
  - Repair type and cause
  - Parts replaced and vendor
  - Cost tracking
- Generate per-asset repair history
- Automatic total repair cost calculation

---

### Security & Audit Logging
- Centralized security event audit log
- Each event records:
  - Event type
  - Severity (`info` → `critical`)
  - Actor (system or user)
  - Employee ID
  - Linked ticket ID
- Designed for compliance reviews, investigations, and incident response
- Supports audit log integrity verification

---

## Notifications & Escalation

- **Email notifications** for:
  - Ticket assignment
  - Asset status changes (e.g. ready for pickup)
- **SMS escalation stub** for critical offboarding events
  - Simulates pager/on-call escalation
  - Designed to be replaced with Twilio, PagerDuty, or similar providers

---

## Example Output

### Offboarding Alert (Employee Termination)

🚨 IT OFFBOARDING ALERT 🚨
Employee: Jane Doe (E-000001)

Assets requiring retrieval:
LT-1002 | Lenovo ThinkPad T14 Gen 2 | Serial: PF3X9K3M | Status: Assigned | Location: HQ - Marketing

Action required: recover all listed assets.


### Security Audit Log

critical | employee_terminated_asset_recovery_required | system | E-000001 | Ticket ID: 2 | 2026-01-21 01:05:24
↳ Recover assets for terminated employee Jane Doe (E-000001)



---

## Tech Stack

- Python 3
- SQLite (foreign keys enforced)
- Command-line interface (CLI)
- Modular, service-oriented design
- Defensive programming and data integrity checks

---

## Why This Project

AssetTrackr was built to demonstrate **practical systems thinking** relevant to:

- IT Operations
- Help Desk / Desktop Support
- Security Operations
- GRC and internal audit workflows

It emphasizes:
- Process automation
- Risk reduction
- Data integrity
- Auditability
- Realistic failure modes

This is intentionally **not** a simple web CRUD demo.

---

## Future Enhancements

- Slack / SIEM notification integration  
  *(email and SMS escalation already implemented)*
- Expanded role-based access control (HR vs IT vs Security)
- Web-based UI (desktop, tablet, mobile)
- Asset depreciation and lifecycle cost modeling
- Exportable audit and compliance reports

---

Built as a portfolio project to demonstrate readiness for **IT operations, security operations,
and internal tooling roles**.