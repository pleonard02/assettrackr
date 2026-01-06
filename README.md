# AssetTrackr

AssetTrackr is a command-line IT asset management system designed to track
hardware assets, assignments, lifecycle status, and repair history.

It simulates real-world internal IT tooling used by operations and support teams
to manage equipment, accountability, and maintenance costs.

---

## Features

- Add and manage IT assets
- Assign assets to employees and physical locations
- Track asset lifecycle status (in stock, assigned, repair, retired, ready for pickup)
- Log repair history with cost and cause categorization
- Generate detailed asset reports
- Notification prompts when assets become available

---

## Example Use Cases

- Identify high-cost assets due to repeated repairs
- Track employee-caused damage to company equipment
- Support internal IT audits and compliance reviews
- Prepare lifecycle and cost reports for management

---

## Tech Stack

- Python 3
- SQLite
- Command-line interface (CLI)
- Modular, service-oriented design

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
- Repair frequency and cost threshold warnings
- Web-based UI for desktop, tablet, and mobile
- Role-based access control

---

## Why This Project

AssetTrackr was built to demonstrate practical systems thinking in IT operations,
including asset lifecycle management, cost accountability, and cross-department
integration between IT and HR functions.