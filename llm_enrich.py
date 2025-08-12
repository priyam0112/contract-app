import os
import time
import json
import google.generativeai as genai
from pyairtable import Api

# ==== CONFIG ====
AIRTABLE_API_KEY = os.getenv("AIRTABLE_TOKEN")
BASE_ID = os.getenv("AIRTABLE_BASE_ID")
APPLICANTS_TABLE = os.getenv("AIRTABLE_TABLE_APPLICANTS")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not all([AIRTABLE_API_KEY, BASE_ID, GEMINI_API_KEY]):
    raise ValueError("Missing one or more environment variables.")

# Airtable init
api = Api(AIRTABLE_API_KEY)
t_applicants = api.table(BASE_ID, APPLICANTS_TABLE)

# Gemini init
genai.configure(api_key=GEMINI_API_KEY)

# ==== FUNCTIONS ====
def evaluate_applicant(applicant_json):
    """Call Gemini to evaluate applicant profile and return parsed result."""
    prompt = f"""
You are a recruiting analyst. Given this JSON applicant profile, do four things:
1. Provide a concise 75-word summary.
2. Rate overall candidate quality from 1-10 (higher is better).
3. List any data gaps or inconsistencies you notice.
4. Suggest up to three follow-up questions to clarify gaps.

Return exactly:
Summary: <text>
Score: <integer>
Follow-Ups: <bullet list, each starting with '• '>

JSON:
{json.dumps(applicant_json, indent=2)}
    """

    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt)
        text = response.text.strip()

        # Parse response
        summary = None
        score = None
        follow_ups = None

        for line in text.splitlines():
            if line.startswith("Summary:"):
                summary = line.replace("Summary:", "").strip()
            elif line.startswith("Score:"):
                score = int(line.replace("Score:", "").strip())
            elif line.startswith("•"):
                follow_ups = (follow_ups or "") + line.strip() + "\n"

        return summary, score, follow_ups.strip() if follow_ups else None

    except Exception as e:
        print(f" Gemini API error: {e}")
        return None, None, None, None

# ==== MAIN ====
def main():
    applicants = t_applicants.all()
    for record in applicants:
        compressed_json_str = record["fields"].get("Compressed JSON")
        if not compressed_json_str:
            continue

        applicant_json = json.loads(compressed_json_str)
        applicant_id = record["fields"].get("Applicant ID", "Unknown")

        print(f"Evaluating {applicant_id}...")
        summary, score, follow_ups = evaluate_applicant(applicant_json)

        if summary and score is not None:
            t_applicants.update(record["id"], {
                "LLM Summary": summary,
                "LLM Score": score,
                "LLM Follow-Ups": follow_ups
            })
            print(f"Updated LLM fields for {applicant_id}")
        else:
            print(f"Skipped update for {applicant_id}")

if __name__ == "__main__":
    main()