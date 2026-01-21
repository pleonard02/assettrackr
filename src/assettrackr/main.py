from __future__ import annotations

from .db import init_db
from .assets import add_asset, list_assets, assign_asset, update_status, get_asset, get_assets_assigned_to_employee
from .employees import add_employee, get_employee, set_employment_status, list_employees
from .repairs import list_repairs_with_cost, add_repair
from .tickets import create_ticket, list_tickets, assign_ticket, update_ticket_status, get_ticket, has_open_offboarding_ticket
from .technicians import add_technician, list_technicians, get_technician
from .audit import log_security_event, has_security_event, list_security_events, verify_security_event_chain
from .notifier import send_email_safe, send_sms_stub, get_manager_sms_target, build_ticket_assigned_email, build_asset_status_email, build_offboarding_sms
from assettrackr.seed import seed_demo_users

def pretty_status(status: str) -> str:
    return status.replace("_", " ").title()

def compute_offboarding_severity(assets) -> str:
    return "critical" if assets else "high"

def status_notification_line(status: str) -> str:
    if status == "ready_for_pickup":
        return "Your device is ready for pickup."
    if status == "in_stock":
        return "Your device has been returned to inventory."
    return f"Your device status is now '{pretty_status(status)}'."

def handle_add_asset():
    asset_tag = input("Asset tag (e.g., LT-1001): ").strip().upper()
    name = input("Device name/model (e.g., Dell Latitude 5420): ").strip()
    category = input("Category (optional, e.g., Laptop): ").strip() or None

    serial_raw = input("Serial number (optional): ").strip()
    serial_number = serial_raw.upper() if serial_raw else None

    print("Choose status (default: In Stock):")
    print("1) In Stock (ready/available)")
    print("2) Needs Setup / Imaging")
    print("3) In Repair")
    print("4) Retired")
    choice = input("Select status (press Enter for default): ").strip()

    STATUS_MAP = {
        "1": "in_stock",
        "2": "needs_setup",
        "3": "repair",
        "4": "retired",
        "": None,  # let DB default apply via COALESCE in assets.py
    }

    status = STATUS_MAP.get(choice)
    if choice and status is None:
        print("Invalid status choice.")
        return

    location = input("Location (optional, e.g., IT Closet Shelf A): ").strip() or None

    while True:
        try:
            new_id = add_asset(asset_tag, serial_number, name, category, status, location)
            if new_id:
                print(f"✅ Asset added: {asset_tag} ({name})")
            else:
                print(f"⚠️ Asset {asset_tag} already exists (ignored).")
            return
        except ValueError as e:
            print(f"❌ {e}")
            serial_raw = input("Please enter the serial number: ").strip()
            serial_number = serial_raw.upper() if serial_raw else None

def handle_list_assets():
    rows = list_assets()
    if not rows:
        print("No assets found.")
        return

    print("ASSET_TAG | SERIAL | NAME | CATEGORY | STATUS | ASSIGNED_TO | EMPLOYEE_ID | LOCATION | CREATED_AT")
    for r in rows:
        print(
            f"{r['asset_tag']} | {r['serial_number'] or '(none)'} | {r['name']} | {r['category'] or '(none)'} | {r['status']} | "
            f"{r['assigned_to'] or '(unassigned)'} | {r['assigned_employee_id'] or '(none)'} | "
            f"{r['location'] or '(none)'} | {r['created_at']}"
        )

def handle_assign_asset():
    asset_tag = input("Enter asset tag: ").strip().upper()
    employee_id = input("Employee ID (e.g., E-012345): ").strip().upper()

    emp = get_employee(employee_id)
    if emp is None:
        print(f"Employee {employee_id} not found.")
        return

    if emp["employment_status"] != "active":
        print(
            f"Cannot assign asset. {emp['name']} is not active "
            f"(status: {emp['employment_status']})."
        )
        return

    asset = get_asset(asset_tag)
    if asset is None: 
        print(f"Asset {asset_tag} not found.")
        return

    if asset["status"] != "in_stock":
        print(
            f"Cannot assign {asset_tag}. Current status is {pretty_status(asset['status'])}. "
            "Set status to In Stock before assigning."
        )
        return

    location_input = input("Where is this asset located? (press Enter to keep current): ").strip()
    current_location = asset["location"]
    location = location_input if location_input else current_location

    updated_rows = assign_asset(asset_tag, emp["employee_id"], emp["name"], location)
    if updated_rows == 0:
        print(f"Asset {asset_tag} not found.")
        return

    print(f"Asset '{asset_tag}' successfully assigned to {emp['name']} ({emp['employee_id']}).")


def handle_update_status():
    asset_tag = input("Enter asset tag: ").strip().upper()

    print("Choose new status:")
    print("1) In Stock")
    print("2) Assigned")
    print("3) Repair")
    print("4) Retired")
    print("5) Ready for Pickup")

    choice = input("Select status: ").strip()

    STATUS_MAP = {
        "1": "in_stock",
        "2": "assigned",
        "3": "repair",
        "4": "retired",
        "5": "ready_for_pickup",
    }

    new_status = STATUS_MAP.get(choice)
    if not new_status:
        print("Invalid status choice.")
        return

    asset = get_asset(asset_tag)
    if asset is None:
        print("Asset tag not found.")
        return

    current_status = asset["status"]
    assigned_to = asset["assigned_to"]
    location = asset["location"]
    name = asset["name"]

    if current_status == new_status:
        print(f"{asset_tag} is already marked as {pretty_status(new_status)}.")
        return

    updated_rows = update_status(asset_tag, new_status)
    if updated_rows == 0:
        print("Asset tag not found.")
        return

    print(f"Status for {asset_tag} updated to {pretty_status(new_status)}.")

    # Only notify if this asset is assigned and moved to a notify-worthy status
    if assigned_to and new_status in ("ready_for_pickup", "in_stock"):
        notify = input(
            f"Would you like to notify {assigned_to} that the asset status changed? (y/n): "
        ).strip().lower()

        if notify != "y":
            return

        # Find employee email from assigned_employee_id
        employee_email = None
        employee_id = asset["assigned_employee_id"]

        if employee_id:
            emp = get_employee(employee_id)
            if emp:
                # sqlite Row: safe lookup
                employee_email = emp["email"] if "email" in emp.keys() else None

        subject, body = build_asset_status_email(
            assigned_to=assigned_to,
            asset_tag=asset_tag,
            asset_name=name,
            location=location,
            status_line=status_notification_line(new_status),
        )

        send_email_safe(subject=subject, body=body, to_email=employee_email)


def handle_log_repair():
    asset_tag = input("Enter asset tag: ").strip().upper()

    asset = get_asset(asset_tag)
    if asset is None:
        print(f"Asset {asset_tag} not found.")
        return

    name = asset["name"]
    print(f"Logging repair for {asset_tag} - {name}")

    print("Repair type:")
    print("1) Hardware")
    print("2) Software")
    print("3) Damage")
    print("4) Maintenance")
    rtype_choice = input("Select type: ").strip()

    REPAIR_TYPE_MAP = {
        "1": "hardware",
        "2": "software",
        "3": "damage",
        "4": "maintenance",
    }

    repair_type = REPAIR_TYPE_MAP.get(rtype_choice)
    if not repair_type:
        print("Invalid repair type.")
        return

    summary = input("Summary (required): ").strip()
    if not summary:
        print("Summary is required.")
        return

    print("Category cause (optional):")
    print("1) Normal wear")
    print("2) Accidental damage")
    print("3) Policy violation")
    print("4) Unknown")
    cause_choice = input("Select cause (or press Enter to skip): ").strip()

    CAUSE_MAP = {
        "1": "normal_wear",
        "2": "accidental_damage",
        "3": "policy_violation",
        "4": "unknown",
    }

    cause_category = CAUSE_MAP.get(cause_choice) if cause_choice else None

    parts_replaced = input("Parts replaced (optional): ").strip() or None
    part_condition = input("Part condition (optional): ").strip() or None
    vendor = input("Vendor (optional): ").strip() or None
    ticket_id = input("Ticket ID (optional): ").strip() or None
    performed_by = input("Performed by (optional): ").strip() or None

    cost_raw = input("Cost (optional): ").strip()
    cost = None
    if cost_raw:
        try:
            cost = float(cost_raw)
        except ValueError:
            print("Cost must be a number (example: 129.99).")
            return

    notes = input("Notes (optional): ").strip() or None

    repair_id = add_repair(
        asset_tag=asset_tag,
        repair_type=repair_type,
        summary=summary,
        cause_category=cause_category,
        parts_replaced=parts_replaced,
        part_condition=part_condition,
        vendor=vendor,
        ticket_id=ticket_id,
        performed_by=performed_by,
        cost=cost,
        notes=notes,
    )

    print(f"Repair logged (ID: {repair_id}) for {asset_tag}.")

def handle_generate_report():
    asset_tag = input("Enter asset tag: ").strip().upper()

    asset = get_asset(asset_tag)
    if asset is None:
        print(f"Asset {asset_tag} not found.")
        return

    print("\n=== Asset Report ===")
    print(f"Asset Tag: {asset['asset_tag']}")
    print(f"Name: {asset['name']}")
    print(f"Category: {asset['category'] or 'N/A'}")
    print(f"Status: {pretty_status(asset['status'])}")
    print(f"Assigned To: {asset['assigned_to'] or 'Unassigned'}")
    print(f"Assigned Employee ID: {asset['assigned_employee_id'] or 'N/A'}")
    print(f"Location: {asset['location'] or 'N/A'}")
    print(f"Created At: {asset['created_at']}")

    # Repair history (optional)
    try:
        repairs = list_repairs_with_cost(asset_tag)
    except Exception:
        repairs = None

    if not repairs:
        print("\n--- Repair History ---")
        print("No repair history found.")
        return

    print("\n--- Repair History ---")
    total_cost = 0.0

    for r in repairs:
        # Supports either tuple rows or sqlite3.Row dict-like rows
        if isinstance(r, dict) or hasattr(r, "keys"):
            rtype = r["repair_type"]
            cause = r["cause_category"]
            summary = r["summary"]
            cost = r["cost"]
            performed_at = r["performed_at"]
        else:
            rtype, cause, summary, cost, performed_at = r

        cost_value = float(cost) if cost is not None else 0.0
        total_cost += cost_value

        print(
            f"- [{performed_at}] {rtype.upper()} | "
            f"{cause or 'unspecified'} | {summary} | "
            f"Cost: ${cost_value:.2f}"
        )

    print(f"\nTotal Repair Cost: ${total_cost:.2f}")

def handle_employees_menu():
    while True: 
        print("\n=== Employee Menu ===")
        print("1) Add employee")
        print("2) List employees")
        print("3) Change status")
        print("0) Back")

        echoice = input("Choose an option: ").strip()

        if echoice == "1":
            employee_id = input("Employee ID (e.g., E-012345): ").strip().upper()
            name = input("Name: ").strip()
            department = input("Department (optional): ").strip() or None
            email = input("Email (optional): ").strip() or None

            new_id = add_employee(employee_id, name, department, email)
            if new_id == 0:
                print(f"Employee {employee_id} already exists (ignored).")
            else:
                print(f"Employee added: {employee_id} ({name})")
        elif echoice == "2":
            rows = list_employees()
            if not rows: 
                print("No employees found.")
                continue
            
            print("EMPLOYEE_ID | NAME | EMAIL | DEPT | STATUS | CREATED_AT")

            for r in rows:
                email_val = r["email"] if "email" in r.keys() else None
                print(
                    f"{r['employee_id']} | {r['name']} | {email_val or '(none)'} | "
                    f"{r['department'] or '(none)'} | {r['employment_status']} | {r['created_at']}"
                )

        elif echoice == "3":
            employee_id = input("Employee ID: ").strip().upper()
            emp = get_employee(employee_id)

            if emp is None:
                print(f"Employee {employee_id} not found.")
                continue

            print(f"Current status: {emp['employment_status']}")
            print("New status options: active, terminated, leave")
            new_status = input("Enter new status: ").strip().lower()

            allowed = {"active", "terminated", "leave"}
            if new_status not in allowed:
                print("Invalid status. Use: active, terminated, leave.")
                continue

            updated = set_employment_status(employee_id, new_status)
            if updated == 0:
                print("No changes made.")
                continue

            print(f"Status updated for {employee_id} -> {new_status}.")

            # ===============================
            # OFFBOARDING WORKFLOW
            # ===============================
            if new_status == "terminated":
                EVENT_TYPE = "employee_terminated_asset_recovery_required"

                # Idempotency checks
                if has_open_offboarding_ticket(employee_id) or has_security_event(employee_id, EVENT_TYPE):
                    print("⚠️ Offboarding already processed (ticket/log exists).")
                    continue

                assets = get_assets_assigned_to_employee(employee_id)

                print("\n🚨 IT OFFBOARDING ALERT 🚨")
                print(f"Employee: {emp['name']} ({employee_id})")

                if not assets:
                    asset_lines = "No assets assigned."
                    print(asset_lines)
                else:
                    print("Assets requiring retrieval:")
                    lines = []
                    for a in assets:
                        serial = a["serial_number"] if "serial_number" in a.keys() else "N/A"
                        line = (
                            f"- {a['asset_tag']} | {a['name']} | "
                            f"Serial: {serial} | "
                            f"Status: {pretty_status(a['status'])} | "
                            f"Location: {a['location'] or 'Unknown'}"
                        )
                        print(line)
                        lines.append(line)
                    asset_lines = "\n".join(lines)

                print("\nAction required: recover all listed assets.\n")

                # --- Ticket priority depends on assets ---
                priority = "critical" if assets else "high"

                ticket_title = f"Recover assets for terminated employee {emp['name']} ({employee_id})"
                ticket_desc = "Auto-generated offboarding recovery task.\n\n" + asset_lines

                ticket_id = create_ticket(
                    ticket_title,
                    ticket_desc,
                    priority,
                    None,
                    "system"
                )

                print(f"✅ Auto-created ticket (ID: {ticket_id}) for asset recovery.")

                severity = compute_offboarding_severity(assets)

                if severity == "critical":
                    sms_message = build_offboarding_sms(
                        employee_name=emp["name"],
                        employee_id=employee_id,
                        ticket_id=ticket_id,
                        asset_lines=asset_lines,
                    )
                    send_sms_stub(
                        to_phone=get_manager_sms_target(),
                        message=sms_message,
                    )

                log_security_event(
                    event_type=EVENT_TYPE,
                    actor="system",
                    employee_id=employee_id,
                    severity=severity,
                    ticket_id=ticket_id,
                    details=f"{ticket_title}\nTicket ID: {ticket_id}\n{asset_lines}",
                )
        elif echoice == "0":
            return
        
        else: 
            print("Invalid choice.")

def handle_add_technician():
    tech_id = input("Tech ID (e.g., T-0001): ").strip().upper()
    name = input("Name: ").strip()
    email = input("Email: ").strip().lower()
    role = input("Role (default technician): ").strip().lower() or "technician"

    created = add_technician(tech_id, name, email, role)
    if created: 
        print(f"✅ Technician added: {tech_id} ({name})")
    else: 
        print(f"⚠️ Technician {tech_id} already exists (ignored).")

def handle_list_technicians():
    rows = list_technicians()

    if not rows: 
        print("No technicians found.")
        return
    print("TECH_ID | NAME | EMAIL | ROLE | ACTIVE")
    for r in rows: 
        print(f"{r['tech_id']} | {r['name']} | {r['email']} | {r['role']} | {r['active']}")

def handle_create_ticket():
    title = input("Ticket title (required): ").strip()
    if not title:
        print("Title is required.")
        return
    
    description = input("Description (optional): ").strip() or None
    priority = input("Priority (low/medium/high/critical) [default medium]: ").strip().lower() or "medium"
    asset_tag = input("Asset tag (optional, e.g., LT-1001): ").strip().upper() or None
    created_by = input("Created by (optional): ").strip() or None

    try: 
        ticket_id = create_ticket(title, description, priority, asset_tag, created_by)
        print(f"✅ Ticket created (ID: {ticket_id})")
    except ValueError as e: 
        print(f"❌ {e}")

def handle_list_tickets(): 
    rows = list_tickets()
    if not rows: 
        print("No tickets found.")
        return
    
    print("ID | PRIORITY | STATUS | ASSET_TAG | ASSIGNED_TECH | TITLE | CREATED_AT")
    for r in rows: 
        print(
            f"{r['ticket_id']} | {r['priority']} | {r['status']} | "
            f"{r['asset_tag'] or '(none)'} | {r['assigned_tech_id'] or '(unassigned)'} | "
            f"{r['title']} | {r['created_at']}"
        )
    
def handle_assign_ticket():
    tid_raw = input("Ticket ID: ").strip()
    tech_id = input("Assign to Tech ID (e.g., T-0001): ").strip().upper()

    if not tid_raw.isdigit():
        print("Ticket ID must be a number.")
        return

    ticket_id = int(tid_raw)

    tech = get_technician(tech_id)
    if tech is None:
        print(f"Technician {tech_id} not found.")
        return
    if int(tech["active"]) != 1:
        print(f"Technician {tech_id} is not active.")
        return

    updated = assign_ticket(ticket_id, tech_id)
    if updated == 0:
        print("Ticket not found (or no change).")
        return

    ticket = get_ticket(ticket_id)
    title = ticket["title"] if ticket else "(unknown title)"
    priority = ticket["priority"] if ticket else "(unknown priority)"
    asset_tag = ticket["asset_tag"] if ticket else None

    print(f"✅ Ticket {ticket_id} assigned to {tech_id}.")

    notify = input(f"Send alert to {tech['name']}? (y/n): ").strip().lower()
    if notify == "y":
        subject, body = build_ticket_assigned_email(
            tech_name=tech["name"],
            ticket_id=ticket_id,
            priority=priority,
            title=title,
            asset_tag=asset_tag,
        )
        send_email_safe(subject=subject, body=body, to_email=tech["email"])

def handle_update_ticket_status(): 
    tid_raw = input("Ticket ID: ").strip()
    if not tid_raw.isdigit():
        print("Ticket ID must be a number.")
        return

    print("Choose status:")
    print("1) Open")
    print("2) Assigned")
    print("3) In Progress")
    print("4) Resolved")
    print("5) Closed")
    choice = input("Select: ").strip()

    STATUS_MAP = {
        "1": "open",
        "2": "assigned",
        "3": "in_progress",
        "4": "resolved",
        "5": "closed",
    }
    new_status = STATUS_MAP.get(choice)
    if not new_status: 
        print("Invalid choice.")
        return
    
    try: 
        updated = update_ticket_status(int(tid_raw), new_status)
        if updated == 0: 
            print("Ticket not found (or no change).")
        else: 
            print(f"✅ Ticket {tid_raw} updated to {pretty_status(new_status)}.")
    except ValueError as e:
        print(f"❌ {e}")

def handle_view_security_events():
    rows = list_security_events()

    if not rows:
        print("No security events found.")
        return

    print("\nSEVERITY | EVENT_TYPE | ACTOR | EMPLOYEE_ID | TICKET_ID | TIME")

    for r in rows:
        sev = r["severity"] if "severity" in r.keys() else "N/A"
        tid = r["ticket_id"] if "ticket_id" in r.keys() else None

        print(
            f"{sev} | "
            f"{r['event_type']} | "
            f"{r['actor'] or 'system'} | "
            f"{r['employee_id'] or 'N/A'} | "
            f"{tid or 'N/A'} | "
            f"{r['created_at']}"
        )

        if r["details"]:
            print(f"  ↳ {r['details']}")

def handle_tickets_menu():
    while True:
        print("\n=== Tickets Menu ===")
        print("1) Create ticket")
        print("2) List tickets")
        print("3) Assign ticket to technician")
        print("4) Update ticket status")
        print("5) Add technician")
        print("6) List technicians")
        print("0) Back")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            handle_create_ticket()
        elif choice == "2": 
            handle_list_tickets()
        elif choice == "3":
            handle_assign_ticket()
        elif choice == "4":
            handle_update_ticket_status()
        elif choice == "5":
            handle_add_technician()
        elif choice == "6":
            handle_list_technicians()
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


def print_menu():
    print("=== AssetTrackr ===")
    print("1) Add Asset")
    print("2) List Assets")
    print("3) Assign Assets")
    print("4) Update Status")
    print("5) Generate Report")
    print("6) Log Repair")
    print("7) Employees")
    print("8) Tickets")
    print("9) Security Events")
    print("10) Verify Audit Log Integrity")
    print("0) Exit")


def main():
    init_db()
    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            handle_add_asset()
        elif choice == "2":
            handle_list_assets()
        elif choice == "3":
            handle_assign_asset()
        elif choice == "4":
            handle_update_status()
        elif choice == "5":
            handle_generate_report()
        elif choice == "6":
            handle_log_repair()
        elif choice == "7":
            handle_employees_menu()
        elif choice == "8":
            handle_tickets_menu()
        elif choice == "9":
            handle_view_security_events()
        elif choice == "10":
            ok, msg = verify_security_event_chain()
            print("✅" if ok else "❌", msg)
        elif choice == "0":
            print("Goodbye")
            break
        else:
            print("Invalid choice")

        input("Press Enter to return to menu (Ctrl + C to exit)...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting AssetTrackr. Goodbye!")