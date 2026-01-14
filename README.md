# AssetTrackr

AssetTrackr is a **command-line IT asset management and ticketing system** designed to model
real-world internal tooling used by IT operations, support, and security teams.

It manages **hardware assets, employees, technicians, tickets, repairs, and security audit events**
with automated workflows that mirror enterprise IT and HR processes.

---

## Core Capabilities

### Asset Management
- Add and manage hardware assets (laptops, phones, tablets, servers, etc.)
- Enforce serial number requirements for high-value asset categories
- Track asset lifecycle status:
  - `in_stock`
  - `assigned`
  - `needs_setup`
  - `repair`
  - `ready_for_pickup`
  - `retired`
- Assign assets to employees and physical locations
- Prevent invalid assignments based on asset or employee state

---

### Employee & Offboarding Management
- Maintain an employee database with employment status:
  - `active`
  - `leave`
  - `terminated`
- **Automated offboarding workflow** when an employee is terminated:
  - Detects all assigned assets
  - Generates a high-priority recovery ticket
  - Logs a security audit event with severity classification
  - Prevents duplicate offboarding actions (idempotent design)

---

### Ticketing System
- Create and manage IT support tickets
- Assign tickets to technicians
- Track ticket status:
  - `open`
  - `assigned`
  - `in_progress`
  - `resolved`
  - `closed`
- Priority levels:
  - `low`
  - `medium`
  - `high`
  - `critical`
- Tickets can be linked to assets, employees, and audit events

---

### Technician Management
- Add and manage IT technicians
- Assign tickets only to active technicians
- Simulated technician alert output when tickets are assigned

---

### Repairs & Cost Tracking
- Log repairs with:
  - Repair type (hardware, software, damage, maintenance)
  - Cause category
  - Parts replaced
  - Vendor
  - Cost
- Generate repair history per asset
- Automatic total repair cost calculation

---

### Security & Audit Logging
- Centralized **security event audit log**
- Each event records:
  - Event type
  - Severity (`info`, `low`, `medium`, `high`, `critical`)
  - Actor (system or user)
  - Employee ID
  - Linked ticket ID
- Designed for compliance, investigations, and internal audits

---

## Example Use Cases

- Recover company assets during employee termination
- Identify high-risk or high-cost assets
- Track policy violations and accidental damage
- Support internal IT audits and compliance reviews
- Demonstrate IT/HR process integration
- Provide audit trails for security incidents

---

## Tech Stack

- **Python 3**
- **SQLite**
- Command-line interface (CLI)
- Modular, service-oriented architecture
- Enforced relational integrity (foreign keys enabled)

---

## Sample Output

### Asset Report

```text
=== Asset Report ===
Asset Tag: LT-0001
Name: Lenovo ThinkPad T14
Category: Laptop
Status: Assigned
Assigned To: Jordan Whitaker
Location: Sales Desk

--- Repair History ---

[2026-01-01 18:24:29] HARDWARE | accidental_damage | Replaced NVMe SSD | Cost: $129.99

Total Repair Cost: $129.99
```

### Offboarding Alert (Employee Termination)

```text
🚨 IT OFFBOARDING ALERT 🚨
Employee: Jordan Whitaker (E-004217)

Assets requiring retrieval:
LT-0001 | Lenovo ThinkPad T14 | Serial: PF3A9L9Q | Status: Assigned | Location: Sales Desk

Action required: recover all listed assets.

```

---

## Why This Project

AssetTrackr was built to demonstrate **practical systems thinking** in IT operations, including:

- Asset lifecycle management
- Cost accountability
- HR + IT process automation
- Security auditing and incident tracking
- Defensive programming and data integrity
- Realistic internal tooling design

This project intentionally mirrors workflows found in enterprise environments rather than
simplified CRUD demos.

---

## Future Enhancements

- Email / Slack notification integrations
- Role-based access control (RBAC)
- Web-based UI (desktop, tablet, mobile)
- Asset depreciation modeling
- Exportable audit and compliance reports