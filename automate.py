# shortlist.py
import os
from datetime import datetime
from pyairtable import Api

AIRTABLE_API_KEY = os.getenv("AIRTABLE_TOKEN")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")

tables = {
    "Applicants": os.getenv("AIRTABLE_TABLE_APPLICANTS"),
    "Personal Details": os.getenv("AIRTABLE_TABLE_PERSONAL_DETAILS"),
    "Work Experience": os.getenv("AIRTABLE_TABLE_WORK_EXPERIENCE"),
    "Salary Preferences": os.getenv("AIRTABLE_TABLE_SALARY_PREFERENCES"),
    "Shortlisted Leads": os.getenv("AIRTABLE_TABLE_SHORTLISTED_LEADS"),
}


TIER1_COMPANIES = {"Google", "Meta", "OpenAI", "Microsoft", "Amazon", "Apple"}
ALLOWED_LOCATIONS = {"US", "United States", "Canada", "UK", "United Kingdom", "Germany", "India"}

# Airtable Table objects
api = Api(AIRTABLE_API_KEY)
t_applicants = api.table(BASE_ID, tables["Applicants"])
t_personal = api.table(BASE_ID, tables["Personal Details"])
t_work = api.table(BASE_ID, tables["Work Experience"])
t_salary = api.table(BASE_ID, tables["Salary Preferences"])
t_shortlist = api.table(BASE_ID, tables["Shortlisted Leads"])

def get_total_experience(work_records):
    total_months = 0
    for rec in work_records:
        start = rec["fields"].get("Start")
        end = rec["fields"].get("End")
        if start:
            from datetime import date
            from dateutil import parser
            start_dt = parser.parse(start).date()
            end_dt = parser.parse(end).date() if end else date.today()
            months = (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month)
            total_months += max(months, 0)
    return total_months / 12  # convert to years

def already_shortlisted(applicant_id):
    leads = t_shortlist.all()
    for lead in leads:
        linked = lead["fields"].get("Applicant", [])
        if applicant_id in linked:
            return True
    return False

def main():
    applicants = t_applicants.all()

    for app in applicants:
        app_id = app["id"]
        fields = app["fields"]
        applicant_id = fields.get("Applicant ID")

        if not applicant_id or already_shortlisted(app_id):
            continue

        # Linked records
        work_links = fields.get("Work Experience", [])
        salary_links = fields.get("Salary Preferences", [])
        personal_links = fields.get("Personal Details", [])

        work_records = [t_work.get(link_id) for link_id in work_links]
        salary_records = [t_salary.get(link_id) for link_id in salary_links]
        personal_records = [t_personal.get(link_id) for link_id in personal_links]

        # RULE 1: Experience
        total_years = get_total_experience(work_records)
        tier1 = any(
            rec["fields"].get("Company") in TIER1_COMPANIES
            for rec in work_records
        )
        exp_ok = total_years >= 4 or tier1

        # RULE 2: Compensation
        if salary_records:
            salary = salary_records[0]["fields"]
            comp_ok = (
                salary.get("Preferred Rate", 9999) <= 100 and
                salary.get("Availability", 0) >= 20 and
                salary.get("Currency", "").upper() == "USD"
            )
        else:
            comp_ok = False

        # RULE 3: Location
        if personal_records:
            loc = personal_records[0]["fields"].get("Location", "").strip()
            loc_ok = loc in ALLOWED_LOCATIONS
        else:
            loc_ok = False

        if exp_ok and comp_ok and loc_ok:
            reason = []
            reason.append(f"Experience: {total_years:.1f} years" if total_years >= 1 else "Tier-1 company experience")
            reason.append(f"Rate: {salary.get('Preferred Rate')}, Availability: {salary.get('Availability')} hrs/week")
            reason.append(f"Location: {loc}")

            t_shortlist.create({
                "Applicant": [app_id],
                "Compressed JSON": fields.get("Compressed JSON"),
                "Score Reason": "; ".join(reason)
                # "Created At": datetime.utcnow().isoformat()
            })
            print(f"✅ Shortlisted: {applicant_id}")
        else:
            print(f"❌ Not shortlisted: {applicant_id}")

if __name__ == "__main__":
    main()
