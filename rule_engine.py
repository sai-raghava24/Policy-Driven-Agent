import json


# --------------------------------------------------
# LOAD RULES
# --------------------------------------------------

def load_rules():
    """Load configured rules from rules.json."""

    with open(
        "core/rules.json",
        "r"
    ) as file:

        data = json.load(file)

    return data["rules"]


# --------------------------------------------------
# CHECK CONDITION
# --------------------------------------------------

def check_condition(amount, condition):
    """Evaluate one amount condition."""

    operator = condition["operator"]
    expected_value = float(condition["value"])

    if operator == ">":
        return amount > expected_value

    elif operator == "<":
        return amount < expected_value

    elif operator == ">=":
        return amount >= expected_value

    elif operator == "<=":
        return amount <= expected_value

    elif operator == "==":
        return amount == expected_value

    return False


# --------------------------------------------------
# CHECK RULE
# --------------------------------------------------

def check_rule(amount, rule):
    """
    Check whether all conditions inside a rule
    are satisfied.

    Multiple conditions use AND logic.
    """

    for condition in rule["conditions"]:

        if not check_condition(
            amount,
            condition
        ):
            return False

    return True


# --------------------------------------------------
# EVALUATE EXPENSE
# --------------------------------------------------

def evaluate_expense(expense):
    """
    Evaluate an expense using amount-based rules only.
    """

    # --------------------------------------------------
    # INPUT VALIDATION
    # --------------------------------------------------

    try:

        amount = float(
            expense["amount"]
        )

    except (
        ValueError,
        TypeError,
        KeyError
    ):

        return {
            "decision": "INVALID",
            "reason": (
                "Expense amount is not a valid number."
            ),
            "rule": "Input Validation"
        }

    # Negative or zero amounts are invalid
    if amount <= 0:

        return {
            "decision": "INVALID",
            "reason": (
                "Expense amount must be greater than zero."
            ),
            "rule": "Input Validation"
        }

    # --------------------------------------------------
    # LOAD RULES
    # --------------------------------------------------

    rules = load_rules()

    # --------------------------------------------------
    # FIND MATCHING RULES
    # --------------------------------------------------

    matching_rules = []

    for rule in rules:

        if check_rule(
            amount,
            rule
        ):

            matching_rules.append(rule)

    # --------------------------------------------------
    # NO MATCH
    # --------------------------------------------------

    if len(matching_rules) == 0:

        return {
            "decision": "ESCALATE",
            "reason": (
                "No configured rule applies to this "
                "expense amount."
            ),
            "rule": "Default Escalation"
        }

    # --------------------------------------------------
    # MULTIPLE MATCHES
    # --------------------------------------------------

    if len(matching_rules) > 1:

        decisions = set(
            rule["decision"]
            for rule in matching_rules
        )

        if len(decisions) > 1:

            return {
                "decision": "ESCALATE",
                "reason": (
                    "Multiple configured rules match "
                    "this expense with conflicting decisions."
                ),
                "rule": "Rule Conflict"
            }

    # --------------------------------------------------
    # SINGLE MATCH
    # --------------------------------------------------

    rule = matching_rules[0]

    return {
        "decision": rule["decision"],
        "reason": rule["reason"],
        "rule": rule["name"]
    }