Contractor Applications — Airtable + Local Automation

Deliverables
- Airtable base (read-only share link): https://airtable.com/invite/l?inviteId=invjaHZNogGGYqvsk&inviteToken=121a9d6aa7e2097c2b07a2ef2c522f9d029ca50d837ed6c0104c9358aac84ae8&utm_medium=email&utm_source=product_team&utm_content=transactional-alerts
- Local scripts: `fetch_and_compress.py`, `decompress.py`, `shortlist.py`, `llm_enrich.py`, `automate.py`
- Environment variables: see `.env.example`

Quick start
1. Create `.env` from `.env.example` and fill values.
```env
# Airtable
AIRTABLE_TOKEN=pat_XXXXXXXXXXXX
AIRTABLE_BASE_ID=appXXXXXXXXXXXX
AIRTABLE_TABLE_APPLICANTS=tblxxxx
AIRTABLE_TABLE_PERSONAL=tbxxx
AIRTABLE_TABLE_WORK=tblxxx
AIRTABLE_TABLE_SALARY=tblxxx
AIRTABLE_TABLE_SHORTLIST=tblxxx

# LLM (Gemini)
GEMINI_API_KEY=your_gemini_api_key_here

2. Create Python venv and install deps:
- python3 -m venv .venv
- source .venv/bin/activate
- pip install -r requirements.txt

3. Run pipeline 
- fetch_and_compress.py
- automate.py
- llm_enrich.py
- decompress.py


Script descriptions

- fetch_and_compress.py
Fetches Applicants and their linked Personal, Work, and Salary records. Merges into a single JSON object per applicant, compresses, and stores in Compressed JSON field and airtable_data.json.gz.

- decompress.py
Reads compressed JSON from Applicants and restores child records in Airtable.

- automate.py
Applies rules:
Experience ≥ 1 years OR Tier-1 company in work history
Preferred rate ≤ $100/hr
Availability ≥ 20 hrs/week
Location in approved list
Inserts a record in Shortlisted Leads.

- llm_enrich.py
Sends applicant’s JSON to Gemini for:
LLM Summary
LLM Score
LLM Follow-Ups
Writes results back to Applicants.


Extending shortlist rules
- Open shortlist.py.

- Modify constants:
MIN_YEARS_EXP
MAX_RATE
MIN_HOURS
TIER1_COMPANIES
ALLOWED_LOCATIONS

- Run:
python3 fetch_and_compress.py
python3 automate.py


Troubleshooting
Error	                    Cause	             Fix
401 Unauthorized	     Wrong API key	      Check .env
404 Table not found	     Wrong table ID	      Verify Airtable table IDs
LLM skipped	             JSON unchanged	      Clear LLM Last Processed JSON or change source data