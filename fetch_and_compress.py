import os
import json
import gzip
from pyairtable import Api
from dotenv import load_dotenv

load_dotenv()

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


# --- Fetch all data ---
applicants = t_applicants.all()
personal = {r["id"]: r["fields"] for r in t_personal.all()}
work = {r["id"]: r["fields"] for r in t_work.all()}
salary = {r["id"]: r["fields"] for r in t_salary.all()}

all_data = []

for app in applicants:
    app_fields = app.get("fields", {})
    merged = {
        "Applicant": app_fields,
        "Personal Details": {},
        "Salary Preferences": {},
        "Work Experience": []
    }

    # Personal
    for pid in app_fields.get("Personal Details", []):
        if pid in personal:
            merged["Personal Details"] = personal[pid]

    # Salary
    for sid in app_fields.get("Salary Preferences", []):
        if sid in salary:
            merged["Salary Preferences"] = salary[sid]

    # Work
    for wid in app_fields.get("Work Experience", []):
        if wid in work:
            merged["Work Experience"].append(work[wid])

    # --- Write compressed JSON back to Airtable ---
    compressed_json_str = json.dumps({
        "personal": merged["Personal Details"],
        "experience": merged["Work Experience"],
        "salary": merged["Salary Preferences"]
    })

    t_applicants.update(app["id"], {"Compressed JSON": compressed_json_str})

    all_data.append(merged)

# --- Save all merged data to local file ---
with gzip.open("airtable_data.json.gz", "wt", encoding="utf-8") as f:
    json.dump(all_data, f, indent=2)

print("✅ Compressed JSON updated in Airtable and saved locally.")