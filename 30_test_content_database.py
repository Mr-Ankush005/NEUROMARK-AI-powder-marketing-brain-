
import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "19_db.py"

spec = importlib.util.spec_from_file_location(
    "database_module",
    DB_FILE
)

db = importlib.util.module_from_spec(spec)
spec.loader.exec_module(db)

db.initialize_database()
db.initialize_campaign_table()
db.initialize_content_table()

print("DATABASE INITIALIZATION SUCCESSFUL")

with db.get_connection() as conn:
    tables = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """).fetchall()

    print("\nDATABASE TABLES:")

    for table in tables:
        print("-", table["name"])

print("\nContent database test completed.")
