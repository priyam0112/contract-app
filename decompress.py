import os
import json
from pyairtable import Api

AIRTABLE_API_KEY = os.getenv("AIRTABLE_TOKEN")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")

tables = {
    "Applicants": os.getenv("AIRTABLE_TABLE_APPLICANTS"),
    "Personal Details": os.getenv("AIRTABLE_TABLE_PERSONAL_DETAILS"),
    "Work Experience": os.getenv("AIRTABLE_TABLE_WORK_EXPERIENCE"),
    "Salary Preferences": os.getenv("AIRTABLE_TABLE_SALARY_PREFERENCES"),
}

# Initialize tables
api = Api(AIRTABLE_API_KEY)
t_applicants = api.table(BASE_ID, tables["Applicants"])
t_personal = api.table(BASE_ID, tables["Personal Details"])
t_work = api.table(BASE_ID, tables["Work Experience"])
t_salary = api.table(BASE_ID, tables["Salary Preferences"])

def upsert_child(table_obj, data, link_field, applicant_id):
    """
    Deletes old linked records for this applicant, creates new ones, 
    and returns new record IDs for linking.
    """
    # Delete old records
    existing = table_obj.all()
    for rec in existing:
        if rec["fields"].get(link_field) == [applicant_id]:
            table_obj.delete(rec["id"])

    # Create new records
    new_ids = []
    if isinstance(data, dict):
        rec = table_obj.create({**data, link_field: [applicant_id]})
        new_ids.append(rec["id"])
    elif isinstance(data, list):
        for entry in data:
            rec = table_obj.create({**entry, link_field: [applicant_id]})
            new_ids.append(rec["id"])
    return new_ids

def main():
    applicants = t_applicants.all()

    for app in applicants:
        app_id = app["id"]
        fields = app.get("fields", {})
        compressed_json = fields.get("Compressed JSON")

        if not compressed_json:
            continue

        try:
            profile = json.loads(compressed_json)
        except json.JSONDecodeError:
            print(f"⚠️ Invalid JSON for applicant {fields.get('Applicant ID')}")
            continue

        # Upsert personal details
        personal_ids = upsert_child(
            t_personal, profile.get("personal", {}), "Applicant Link", app_id
        )

        # Upsert salary preferences
        salary_ids = upsert_child(
            t_salary, profile.get("salary", {}), "Applicant Link", app_id
        )

        # Upsert work experience
        work_ids = upsert_child(
            t_work, profile.get("experience", []), "Applicant Link", app_id
        )

        # Update parent links
        t_applicants.update(app_id, {
            "Personal Details": personal_ids,
            "Salary Preferences": salary_ids,
            "Work Experience": work_ids
        })

        print(f"✅ Decompressed and synced: {fields.get('Applicant ID')}")

if __name__ == "__main__":
    main()
