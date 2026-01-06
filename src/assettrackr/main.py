from .db import init_db
from .assets import add_asset, list_assets, assign_asset, update_status, get_asset
from .employees import add_employee, get_employee, set_employment_status, list_employees
from .repairs import list_repairs_with_cost, add_repair


def pretty_status(status: str) -> str:
    return status.replace("_", " ").title()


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

    new_id = add_asset(asset_tag, name, category)
    if new_id == 0:
        print(f"Asset {asset_tag} already exists (ignored).")
    else:
        print(f"Asset added: {asset_tag} ({name})")


def handle_list_assets():
    rows = list_assets()
    if not rows:
        print("No assets found.")
        return

    print("ASSET_TAG | NAME | CATEGORY | STATUS | ASSIGNED_TO | EMPLOYEE_ID | LOCATION | CREATED_AT")
    for r in rows:
        print(
            f"{r['asset_tag']} | {r['name']} | {r['category'] or '(none)'} | {r['status']} | "
            f"{r['assigned_to'] or '(unassigned)'} | {r['assigned_employee_id'] or '(none)'} | "
            f"{r['location'] or '(none)'} | {r['created_at']}"
        )


def handle_assign_asset():
    asset_tag = input("Enter asset tag: ").strip().upper()
    employee_id = input("Employee ID (e.g., E-012345): ").strip().upper()
    location = input("Where is this asset located? ").strip()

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

    if assigned_to and new_status in ("ready_for_pickup", "in_stock"):
        notify = input(
            f"Would you like to notify {assigned_to} that the asset status changed? (y/n): "
        ).strip().lower()

        if notify == "y":
            print(
                f"Hi {assigned_to},\n\n"
                f"{status_notification_line(new_status)}\n"
                f"Device: {asset_tag} - {name}\n"
                f"Location: {location or 'IT Department'}.\n\n"
                f"- IT Support\n"
            )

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

            new_id = add_employee(employee_id, name, department)
            if new_id == 0:
                print(f"Employee {employee_id} already exists (ignored).")
            else:
                print(f"Employee added: {employee_id} ({name})")

        elif echoice == "2":
            rows = list_employees()
            if not rows:
                print("No employees found.")
                continue

            print("EMPLOYEE_ID | NAME | DEPT | STATUS | CREATED_AT")
            for r in rows:
                print(
                    f"{r['employee_id']} | {r['name']} | {r['department'] or '(none)'} | "
                    f"{r['employment_status']} | {r['created_at']}"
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
            else:
                print(f"Status updated for {employee_id} -> {new_status}.")

        elif echoice == "0":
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