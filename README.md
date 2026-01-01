# AssetTrackr

AssetTrackr is a command-line IT asset management system designed to track
hardware assets, assignments, status lifecycles, and repair history.

It simulates real-world internal IT tooling used by operations and support teams.

---

## Features

- Add and manage IT assets
- Assign assets to employees and locations
- Track asset lifecycle status
- Log repair history with cost and cause categorization
- Generate detailed asset reports
- Notification prompts for asset readiness

---

## Example Use Cases

- Identify high-cost assets due to repeated repairs
- Track employee-caused damage to company equipment
- Support IT audits and lifecycle planning
- Prepare reports for management review

---

## Tech Stack

- Python 3
- SQLite
- CLI-based interface
- Modular service design

---

## Sample Report Output

=== Asset Report ===
Asset Tag: LT-1001
Name: Dell Latitude 5420
Category: Laptop
Status: Ready For Pickup
Assigned To: Vicky Christina
Location: IT Service Desk

---Repair History ---
- [2026-01-01 18:24:29] HARDWARE | accidental_damage | Replaced failed NVMe SSD after liquid exposure | Cost: $129.99

Total Repair Cost: $129.99

---

## Future Enhancements

- Employee database integration
- Automated alerts for terminated employees with assigned assets
- Repair frequency and cost thresholds
- Web-based UI for desktop and mobile
- Role-based access control

---

## Why This Project

AssetTrackr was built to demonstrate practical systems thinking in IT
operations, including asset lifecycle management, accountability, and
cross-department integration.