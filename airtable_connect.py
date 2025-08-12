from pyairtable import Api
import os

# Airtable credentials
AIRTABLE_API_KEY = os.getenv("AIRTABLE_TOKEN")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")

if not AIRTABLE_API_KEY or not BASE_ID:
    raise ValueError("Please set AIRTABLE_API_KEY and AIRTABLE_BASE_ID in your environment variables.")

# List of table names (must exactly match Airtable)
TABLES = [
    "Applicants",
    "Personal Details",
    "Work Experience",
    "Salary Preferences",
    "Shortlisted Leads"
]

def fetch_table(api, table_name):
    print(f"\n=== {table_name} ===")
    table = api.table(BASE_ID, table_name)
    records = table.all()
    for record in records:
        fields = record.get("fields", {})
        print(f"ID: {record['id']}")
        for key, value in fields.items():
            print(f"  {key}: {value}")
        print("-" * 30)

if __name__ == "__main__":
    api = Api(AIRTABLE_API_KEY)
    for t in TABLES:
        fetch_table(api, t)
