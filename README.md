# 🎯 AI Lead Scorer

Score potential clients automatically using a local LLM (Ollama). Feed it a list of companies and get back a 1–10 score with a reason — no API keys, no cloud, everything runs on your machine.

---

## How It Works

1. Reads company data from `leads.csv`
2. Sends each company's info to **Ollama (llama3.1:8b)** with a scoring prompt
3. Parses the AI's response to extract a **score (1–10)** and a **reason**
4. Saves two output files:
   - `scored_leads.csv` — full data with scores (for further processing)
   - `lead_results.txt` — clean summary sorted by score (for quick reading)

---

## Prerequisites

- **Python 3.8+**
- **Ollama** installed and running — [Download Ollama](https://ollama.com)

---

## Setup

**1. Pull the LLM model**

```bash
ollama pull llama3.1:8b
```

**2. Install Python dependency**

```bash
pip install requests
```

---

## Usage

Make sure Ollama is running, then:

```bash
python ai_lead_scrorer.py
```

You'll see live progress in the terminal:

```
Found 57 leads in 'leads.csv'. Starting scoring...

Scoring lead 1/57 — Acme Corp
  → Score: 7, Reason: Tech company likely needs AI automation

Scoring lead 2/57 — GlobalTech
  → Score: 9, Reason: IT consulting firm is an ideal client
...
```

---

## Input Format

`leads.csv` must have these columns:

| Column | Description |
|--------|-------------|
| `name` | Company name |
| `country_code` | 2-letter country code (US, IN, GB, etc.) |
| `about` | Company description |
| `specialties` | What the company specializes in |

---

## Output Files

### `scored_leads.csv`

All original columns + `Score` and `Reason`. Use this for data analysis or importing into other tools.

### `lead_results.txt`

A clean, readable table sorted by highest score first:

```
AI LEAD SCORING RESULTS
Scored 57 leads using llama3.1:8b

+---------------------------+---------+-------+--------------------------------------+
| Company Name              | Country | Score | Reason                               |
+---------------------------+---------+-------+--------------------------------------+
| Fincheck                  | US      |     9 | AI fintech company, perfect client   |
| Octek                     | PK      |     8 | IT consulting firm needs automation  |
| ...                       | ...     |   ... | ...                                  |
+---------------------------+---------+-------+--------------------------------------+
```

---

## Configuration

Edit these variables at the top of `ai_lead_scrorer.py`:

```python
INPUT_FILE   = "leads.csv"
OUTPUT_FILE  = "scored_leads.csv"
RESULT_FILE  = "lead_results.txt"
OLLAMA_URL   = "http://localhost:11434/api/generate"
MODEL_NAME   = "llama3.1:8b"
```

---

## Project Structure

```
ai-lead-scorer/
├── ai_lead_scrorer.py   # Main script
├── leads.csv            # Input: company data
├── scored_leads.csv     # Output: full scored data
├── lead_results.txt     # Output: clean summary table
└── README.md            # This file
```

---
