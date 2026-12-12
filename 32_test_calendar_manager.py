
import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODULE_FILE = BASE_DIR / "14_calendar_manager.py"

spec = importlib.util.spec_from_file_location(
    "calendar_manager",
    MODULE_FILE
)

manager = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manager)

print("CALENDAR MANAGER IMPORT SUCCESSFUL")

drafts = manager.get_available_content_drafts()

print("\nAVAILABLE GENERATED CONTENTS:", len(drafts))

if drafts:
    print("\nFIRST AVAILABLE DRAFT:")
    print("ID:", drafts[0]["id"])
    print("Campaign:", drafts[0]["campaign_name"])
    print("Channel:", drafts[0]["channel"])
    print("Format:", drafts[0]["content_format"])
else:
    print("\nNo generated drafts found. Generate content first.")

items = manager.get_calendar_items()

print("\nEXISTING CALENDAR ENTRIES:", len(items))

print("\nCALENDAR MANAGER TEST COMPLETED")
