from .db import init_db
from .assets import (
                     add_asset, 
                     list_assets, 
                     assign_asset, 
                     update_status, 
                     get_asset,
                     )

def pretty_status(status: str) -> str:
    return status.replace("_", " ").title()

def status_notification_line(status: str) -> str:
    if status == "ready_for_pickup":
        return "Your device is ready for pickup."
    elif status == "in_stock":
        return "Your device has been returned to inventory."
    else:
        return f"Your device status is now '{pretty_status(status)}'."

def handle_add_asset():
    asset_tag = input("What is the model of the asset?").strip().upper()
    name = input("What is the make of the asset?").strip()
    category = input("what is the asset?").strip()
    add_asset(asset_tag, name, category)
    print("Asset added successfully")

def handle_list_assets():
    rows = list_assets()

    if not rows:
        print("No assets found")
        return

    print("ASSET_TAG | NAME | CATEGORY | STATUS | ASSIGNED_TO | LOCATION | CREATED_AT")

    for asset_tag, name, category, status, assigned_to, location, created_at in rows:
        assigned_to = assigned_to or "(unassigned)"
        location = location or "(none)"

        print(
            f"{asset_tag} | {name} | {category} | {status} | "
            f"{assigned_to} | {location} | {created_at}"
        )

def handle_assign_asset():
    asset_tag = input("Enter asset tag: ").strip().upper()
    assigned_to = input("Who is this asset assigned to? ").strip()
    location = input("Where is this asset located? ").strip()

    updated_rows = assign_asset(asset_tag, assigned_to, location)
    if updated_rows == 0:
        print(f"Asset {asset_tag} not found.")
        return
    print(f"Asset '{asset_tag}' successfully assigned to {assigned_to}.")

def handle_update_status():
    asset_tag = input("Enter asset tag: ").strip().upper()

    print("Choose new status: ")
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
        "5": "ready_for_pickup"
    }

    status = STATUS_MAP.get(choice)
    if not status:
        print("Invalid status choice.")
        return

    row = get_asset(asset_tag)
    if row is None:
        print("Asset tag not found")
        return

    asset_tag, name, category, current_status, assigned_to, location = row

    if current_status == status:
        print(f"{asset_tag} is already marked as {pretty_status(status)}.")
        return

    updated_rows = update_status(asset_tag, status)

    if updated_rows == 0:
        print("Asset tag not found")
        return

    print(f"Status for {asset_tag} updated to {pretty_status(status)}.")

    if assigned_to and status in ("ready_for_pickup", "in_stock"):
        choice = input(
            f"Would you like to notify {assigned_to} that the asset status changed? (y/n): "
        ).strip().lower()

        if choice == "y":
            print(
                f"Hi {assigned_to},\n\n"
                f"{status_notification_line(status)}\n"
                f"Device: {asset_tag} - {name}\n"
                f"Location: {location or 'IT Department'}.\n\n"
                f"- IT Support\n"
            )
            
def handle_generate_report():
    print("TODO: generate report")
def print_menu():
    print("=== AssetTrackr ===")
    print("1) Add Asset")
    print("2) List Assets")
    print("3) Assign Assets")
    print("4) Update Status")
    print("5) Generate Report")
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
