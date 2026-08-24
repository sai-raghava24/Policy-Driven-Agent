# 🤖 Policy-Driven Approval Agent

Convert plain-English business policies into automated, traceable expense approval decisions.

This project lets a non-technical user describe an approval policy in ordinary sentences — e.g. *"Auto-approve expenses under $500 for Sales, escalate above $2,000"* — and turns it into structured, machine-readable rules. Those rules are then applied to a batch of expense claims, producing an **APPROVE / REJECT / ESCALATE** decision for every claim, along with the exact rule and rationale behind it.

---

## Table of Contents

- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Running the App](#running-the-app)
- [Usage Guide](#usage-guide)
- [Rule Format](#rule-format)
- [Adding or Editing Rules (No-Code)](#adding-or-editing-rules-no-code)
- [Optional: LLM-Based Policy Parsing](#optional-llm-based-policy-parsing)
- [Edge Case Handling](#edge-case-handling)


---

## How It Works

The system is split into three layers so that the **rules are configuration, not hardcoded logic**:

1. **Rule Parser** (`core/rule_parser.py`) — Reads a plain-English policy (one rule per sentence) and converts it into structured JSON rules using pattern/keyword matching (decision keywords like *approve/reject/escalate*, and comparison phrases like *above*, *at most*, *under*, etc.).
2. **Rule Engine** (`core/rule_engine.py`) — Loads the structured rules from `core/rules.json` and evaluates each expense claim's amount against every rule's conditions, returning a decision, the matched rule name, and a rationale.
3. **App / UI** (`app.py`) — A Streamlit interface that ties everything together: define a policy, generate and manage rules, upload a CSV of claims, evaluate them in bulk, and explore the results in an interactive dashboard with a full audit trail.

```
Plain-English Policy → Rule Parser → rules.json → Rule Engine → Decision + Rationale per Claim
```

---

## Project Structure

```
policy_driven_agent/
├── core/
│   ├── rule_engine.py      # Applies rules.json to a single expense and returns a decision
│   ├── rule_parser.py      # Converts plain-English policy text into structured rules
│   └── rules.json          # Generated/stored rule configuration (the "config layer")
├── data/
│   └── expenses.csv        # Sample batch of expense claims to evaluate
├── venv/                   # Local virtual environment (not committed)
├── .env                    # Environment variables (e.g. LLM API key — currently empty)
├── .gitignore
├── app.py                  # Streamlit application entry point
├── requirements.txt        # Python dependencies
├── test_parser.py          # Quick manual test for the rule parser
└── README.md
```

---

## Installation

1. **Clone the repository** and move into the project folder:
   ```bash
   git clone <repo-url>
   cd policy_driven_agent
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional, only needed for LLM-based parsing — see below):
   ```bash
   cp .env.example .env   # or create .env manually
   ```

---

## Running the App

```bash
streamlit run app.py
or 
python -m streamlit run app.py
```

This launches the Streamlit UI in your browser, typically at `http://localhost:8501`.

---

## Usage Guide

The app walks through six steps:

1. **Define Policy** — Type or paste your policy in plain English, one rule per sentence, e.g.:
   ```
   Approve claims if amount is above $0 and at most $3000.
   Escalate claims if amount is above $3000 and at most $5000.
   Reject claims if amount is above $5000.
   ```
   Click **⚙️ Generate Rules** to parse it into structured rules.

2. **Generated Rules** — Review each rule's decision, conditions, and reason.

3. **Manage Rules** — Edit the decision, operator, amount, or reason for any rule, or delete rules you no longer need.

4. **Upload Expense Claims** — Upload a CSV with the columns: `claim_id`, `employee`, `department`, `expense_type`, `amount`.

5. **Evaluate Claims** — Click **Evaluate All Claims** to run every claim through the rule engine.

6. **Decision Dashboard** — View summary metrics (Approved / Escalated / Rejected), a decision distribution chart, a filterable results table, per-claim details, and a full **audit trail** showing the exact rule and reason applied to each claim.

---

## Rule Format

Rules are stored in `core/rules.json` in the following structure:

```json
{
  "rules": [
    {
      "name": "Approve Rule",
      "conditions": [
        { "field": "amount", "operator": ">", "value": 0 },
        { "field": "amount", "operator": "<=", "value": 3000 }
      ],
      "decision": "APPROVE",
      "reason": "Approve claims if amount is above $0 and at most $3000"
    }
  ]
}
```

- Multiple conditions within one rule are combined with **AND** logic.
- `operator` supports `>`, `<`, `>=`, `<=`, `==`.
- `decision` is typically `APPROVE`, `ESCALATE`, or `REJECT`, but custom decisions (e.g. `MANAGER REVIEW`) are also supported via the UI.

---

## Adding or Editing Rules (No-Code)

A non-technical user does **not** need to touch any code or JSON directly. Rules can be created or changed entirely from the Streamlit UI:

- **To add a rule from a sentence:** type a new sentence into the Policy box (Step 1) and click **Generate Rules** again — the entire policy is re-parsed.
- **To add a rule manually:** open the **"Add Rule"** panel (Step 3), choose a decision (Approve/Escalate/Reject/Custom), an operator, an amount, and a reason, then click **➕ Add Rule**.
- **To edit an existing rule:** expand the rule under **Manage Rules**, change its decision, operator, amount, or reason inline, and click **💾 Save Rule Changes**.
- **To remove a rule:** click **🗑️ Delete Rule** inside that rule's expander.

Every change is written straight back to `core/rules.json`, so the rule engine always evaluates the latest configuration — no code changes or redeployment required.

---

## Optional: LLM-Based Policy Parsing

The current rule parser (`core/rule_parser.py`) uses keyword and regex pattern matching, which works well for simple, amount-based sentences but can struggle with more complex or ambiguous phrasing (e.g. multi-field conditions, department-specific policies, or unusual wording).

To improve parsing accuracy, an LLM can be used instead of/alongside the regex parser to interpret the plain-English policy and output structured rule JSON directly. This is more robust because the model can generalize to phrasing the regex patterns don't cover, and can be asked to return rules in the exact schema the rule engine expects.

`.env` is currently empty. To enable LLM-based parsing:

1. Add your API key to `.env`:
   ```
   # Can use an LLM to parse the text given by the user.
   # Add the API key here and update rule_parser.py accordingly.
   GEMINI_API_KEY=your_key_here
   ```
2. Load it in `core/rule_parser.py` (e.g. with `python-dotenv`) and call the LLM to convert `policy_text` into the same `{"rules": [...]}` structure currently produced by `parse_policy()`, so the rest of the app (rule engine, UI) requires no changes.

---

## Edge Case Handling

- **Invalid/negative/zero amounts** → returns `INVALID` with a clear reason.
- **No rule matches a claim's amount** → returns `ESCALATE` under a "Default Escalation" rule, so nothing silently falls through.
- **Multiple rules match with conflicting decisions** → returns `ESCALATE` under a "Rule Conflict" rule rather than guessing.
- **Missing CSV columns or non-numeric amounts** → the app stops and shows a specific error before evaluation.

---


