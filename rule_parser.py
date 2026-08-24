import json
import re


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def clean_amount(value):
    """Convert values like '$5,000' or '5000' into float."""
    return float(
        value.replace("$", "")
        .replace(",", "")
        .strip()
    )


def detect_decision(text):
    """Detect APPROVE, REJECT, or ESCALATE."""

    text = text.lower()

    if re.search(r"\b(approve|approved|auto[- ]?approve)\b", text):
        return "APPROVE"

    if re.search(r"\b(reject|rejected|deny|denied)\b", text):
        return "REJECT"

    if re.search(r"\b(escalate|escalated|review)\b", text):
        return "ESCALATE"

    return None


def detect_two_operators(text):
    """
    Detect multiple amount conditions.

    Example:
    above $3000 and at most $5000

    Returns:
    [('>', 3000), ('<=', 5000)]
    """

    text = text.lower()

    patterns = [
        (
            r"\b(above|over|greater than|more than)\s+\$?\s*([\d,]+(?:\.\d+)?)",
            ">"
        ),
        (
            r"\b(below|under|less than|lower than)\s+\$?\s*([\d,]+(?:\.\d+)?)",
            "<"
        ),
        (
            r"\b(at least|greater than or equal to)\s+\$?\s*([\d,]+(?:\.\d+)?)",
            ">="
        ),
        (
            r"\b(at most|less than or equal to)\s+\$?\s*([\d,]+(?:\.\d+)?)",
            "<="
        )
    ]

    conditions = []

    for pattern, operator in patterns:

        matches = re.findall(pattern, text)

        for match in matches:

            amount = clean_amount(match[1])

            condition = (operator, amount)

            if condition not in conditions:
                conditions.append(condition)

    return conditions


def detect_single_operator(text):
    """Detect a single comparison operator."""

    text = text.lower()

    if re.search(
        r"\b(above|over|greater than|more than|exceeding|exceeds)\b",
        text
    ):
        return ">"

    if re.search(
        r"\b(below|under|less than|lower than)\b",
        text
    ):
        return "<"

    if re.search(
        r"\b(at least|greater than or equal to)\b",
        text
    ):
        return ">="

    if re.search(
        r"\b(at most|less than or equal to)\b",
        text
    ):
        return "<="

    return None


def extract_amounts(text):
    """Extract numeric amounts from text."""

    matches = re.findall(
        r"\$?\s*([\d,]+(?:\.\d+)?)",
        text
    )

    return [
        clean_amount(value)
        for value in matches
    ]


# --------------------------------------------------
# PARSE ONE RULE
# --------------------------------------------------

def parse_single_rule(rule_text):
    """Convert one sentence into a structured rule."""

    decision = detect_decision(rule_text)

    if decision is None:
        return None

    # Check for multiple conditions first
    conditions = detect_two_operators(rule_text)

    if len(conditions) >= 2:

        return {
            "name": f"{decision.title()} Rule",

            "conditions": [
                {
                    "field": "amount",
                    "operator": operator,
                    "value": amount
                }

                for operator, amount in conditions
            ],

            "decision": decision,

            "reason": rule_text.strip()
        }

    # Handle single condition
    operator = detect_single_operator(rule_text)

    if operator is None:
        return None

    amounts = extract_amounts(rule_text)

    if not amounts:
        return None

    return {
        "name": f"{decision.title()} Rule",

        "conditions": [
            {
                "field": "amount",
                "operator": operator,
                "value": amounts[0]
            }
        ],

        "decision": decision,

        "reason": rule_text.strip()
    }


# --------------------------------------------------
# MAIN POLICY PARSER
# --------------------------------------------------

def parse_policy(policy_text):
    """
    Convert a plain-English policy into
    structured amount-based rules.
    """

    sentences = re.split(
        r"[.\n;]+",
        policy_text
    )

    rules = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not sentence:
            continue

        rule = parse_single_rule(sentence)

        if rule:
            rules.append(rule)

    return {
        "rules": rules
    }


# --------------------------------------------------
# SAVE RULES
# --------------------------------------------------

def save_rules(rules):
    """Save generated rules to rules.json."""

    with open(
        "core/rules.json",
        "w"
    ) as file:

        json.dump(
            rules,
            file,
            indent=4
        )

    print("Rules saved successfully.")