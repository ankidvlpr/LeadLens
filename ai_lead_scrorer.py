import csv
import requests
import re

INPUT_FILE   = "leads.csv"
OUTPUT_FILE  = "scored_leads.csv"
RESULT_FILE  = "lead_results.txt"
OLLAMA_URL   = "http://localhost:11434/api/generate"
MODEL_NAME   = "llama3.1:8b"


def build_prompt(name, country_code, about, specialties):
    prompt = (
        f"You are a lead scorer for an AI automation freelancer.\n"
        f"Score this company as a potential client from 1-10.\n"
        f"Name: {name}, Country: {country_code}\n"
        f"About: {about}\n"
        f"Specialties: {specialties}\n"
        f"Reply in EXACTLY this format only:\n"
        f"score=X, reason=one short sentence"
    )
    return prompt


def ask_ollama(prompt):
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "")
    except requests.exceptions.ConnectionError:
        print("  ⚠  Could not connect to Ollama. Is it running? (ollama serve)")
        return ""
    except requests.exceptions.Timeout:
        print("  ⚠  Ollama took too long to respond. Skipping this lead.")
        return ""
    except Exception as e:
        print(f"  ⚠  Unexpected error: {e}")
        return ""


def parse_score_and_reason(reply_text):
    pattern = r"score\s*=\s*(\d+).*?reason\s*=\s*(.+)"
    match = re.search(pattern, reply_text, re.IGNORECASE | re.DOTALL)

    if match:
        score  = int(match.group(1))
        reason = match.group(2).strip()
        return score, reason
    else:
        return 0, "Could not parse response"


def main():
    leads = []

    with open(INPUT_FILE, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            leads.append(row)

    total = len(leads)
    print(f"Found {total} leads in '{INPUT_FILE}'. Starting scoring...\n")

    results = []

    for index, lead in enumerate(leads, start=1):
        name         = lead.get("name", "")
        country_code = lead.get("country_code", "")
        about        = lead.get("about", "")
        specialties  = lead.get("specialties", "")

        print(f"Scoring lead {index}/{total} — {name}")

        prompt = build_prompt(name, country_code, about, specialties)
        reply  = ask_ollama(prompt)

        score, reason = parse_score_and_reason(reply)

        print(f"  → Score: {score}, Reason: {reason}\n")

        lead["Score"]  = score
        lead["Reason"] = reason
        results.append(lead)

    fieldnames = ["name", "country_code", "about", "specialties", "Score", "Reason"]

    with open(OUTPUT_FILE, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    max_name    = max(len(r.get("name", ""))         for r in results)
    max_country = max(len(r.get("country_code", "")) for r in results)
    max_score   = max(len(str(r.get("Score", "")))    for r in results)
    max_reason  = max(len(r.get("Reason", ""))        for r in results)

    max_name    = max(max_name,    len("Company Name"))
    max_country = max(max_country, len("Country"))
    max_score   = max(max_score,   len("Score"))
    max_reason  = max(max_reason,  len("Reason"))

    row_fmt = f"| {{:<{max_name}}} | {{:<{max_country}}} | {{:>{max_score}}} | {{:<{max_reason}}} |"
    separator = f"+-{'-' * max_name}-+-{'-' * max_country}-+-{'-' * max_score}-+-{'-' * max_reason}-+"

    with open(RESULT_FILE, mode="w", encoding="utf-8") as f:
        f.write("AI LEAD SCORING RESULTS\n")
        f.write(f"Scored {total} leads using {MODEL_NAME}\n")
        f.write("\n")

        f.write(separator + "\n")
        f.write(row_fmt.format("Company Name", "Country", "Score", "Reason") + "\n")
        f.write(separator + "\n")

        sorted_results = sorted(results, key=lambda r: r.get("Score", 0), reverse=True)

        for row in sorted_results:
            f.write(row_fmt.format(
                row.get("name", ""),
                row.get("country_code", ""),
                str(row.get("Score", "")),
                row.get("Reason", "")
            ) + "\n")

        f.write(separator + "\n")

    print("=" * 50)
    print(f"✅  Done! {total} leads scored.")
    print(f"📄  Full data  → '{OUTPUT_FILE}'")
    print(f"📋  Clean view → '{RESULT_FILE}'  (sorted by score, highest first)")
    print("=" * 50)


if __name__ == "__main__":
    main()
