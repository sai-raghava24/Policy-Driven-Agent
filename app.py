import streamlit as st
import pandas as pd

from core.rule_parser import parse_policy, save_rules
from core.rule_engine import evaluate_expense



# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Policy Approval Agent",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("🤖 Policy-Driven Approval Agent")

st.markdown(
    "Convert plain-English business policies into "
    "automated expense approval decisions."
)

# --------------------------------------------------
# DEFINE POLICY
# --------------------------------------------------

# --------------------------------------------------
# DEFINE POLICY
# --------------------------------------------------

st.header("1. Define Policy")

st.write(
    "Define the approval policy using plain English. "
    "The system converts the policy into amount-based rules."
)

policy = st.text_area(
    "Policy",
    value=(
        "Approve claims if amount is above $0 and at most $3000.\n"
        "Escalate claims if amount is above $3000 and at most $5000.\n"
        "Reject claims if amount is above $5000."
    ),
    height=150
)

if st.button(
    "⚙️ Generate Rules",
    type="primary",
    use_container_width=True
):

    with st.spinner("Generating rules..."):

        try:

            # Parse policy
            new_rules = parse_policy(policy)

            # Check generated rules
            if not new_rules["rules"]:

                st.error(
                    "No rules were generated. "
                    "Please check the policy format."
                )

            else:

                # Save rules
                save_rules(new_rules)

                # Store NEW rules in session state
                st.session_state["rules"] = new_rules

                # Remove old results
                st.session_state.pop(
                    "results",
                    None
                )

                st.success(
                    f"{len(new_rules['rules'])} rules generated successfully!"
                )

        except Exception as e:

            st.error(
                f"Error generating rules: {e}"
            )
# --------------------------------------------------
# RULE MANAGEMENT
# --------------------------------------------------


# --------------------------------------------------
# GENERATED RULES
# --------------------------------------------------

if "rules" in st.session_state:

    st.header("2. Generated Rules")

    rules = st.session_state["rules"]["rules"]

    if not rules:

        st.info("No rules have been generated yet.")

    else:

        for index, rule in enumerate(rules):

            with st.container(border=True):

                st.subheader(
                    f"{index + 1}. {rule['name']}"
                )

                st.write(
                    f"**Decision:** {rule['decision']}"
                )

                st.write("**Conditions:**")

                for condition in rule["conditions"]:

                    operator_text = {
                        ">": "above",
                        "<": "below",
                        ">=": "at least",
                        "<=": "at most",
                        "==": "equal to"
                    }.get(
                        condition["operator"],
                        condition["operator"]
                    )

                    st.write(
                        f"- Amount {operator_text} "
                        f"${condition['value']:,.2f}"
                    )

                st.write(
                    f"**Reason:** {rule['reason']}"
                )

                # --------------------------------------------------
# MANAGE RULES
# --------------------------------------------------

if "rules" in st.session_state:

    st.header("3. Manage Rules")

    rules = st.session_state["rules"]["rules"]

    if not rules:

        st.info("No rules available.")

    else:

        updated_rules = []

        for index, rule in enumerate(rules):

            with st.expander(
                f"{index + 1}. {rule['name']}"
            ):

                # --------------------------------------
                # DECISION
                # --------------------------------------

                # decision_options = [
                #     "APPROVE",
                #     "ESCALATE",
                #     "REJECT"
                # ]

                # decision = st.selectbox(
                #     "Decision",
                #     decision_options,
                #     index=decision_options.index(
                #         rule["decision"]
                #     ),
                #     key=f"decision_{index}"
                # )

                # --------------------------------------
                # DECISION
                # --------------------------------------

                standard_decisions = [
                    "APPROVE",
                    "ESCALATE",
                    "REJECT"
                ]

                current_decision = rule["decision"]

                # If the saved decision is custom,
                # add it to the dropdown automatically.
                if current_decision not in standard_decisions:
                    decision_options = standard_decisions + [current_decision]
                else:
                    decision_options = standard_decisions

                decision = st.selectbox(
                    "Decision",
                    decision_options,
                    index=decision_options.index(
                        current_decision
                    ),
                    key=f"decision_{index}"
                )

                # --------------------------------------
                # CONDITIONS
                # --------------------------------------

                st.write("Amount Conditions")

                updated_conditions = []

                for condition_index, condition in enumerate(
                    rule["conditions"]
                ):

                    col1, col2 = st.columns(2)

                    with col1:

                        operator_options = [
                            ">",
                            "<",
                            ">=",
                            "<=",
                            "=="
                        ]

                        operator = st.selectbox(
                            "Operator",
                            operator_options,
                            index=operator_options.index(
                                condition["operator"]
                            ),
                            key=(
                                f"operator_"
                                f"{index}_"
                                f"{condition_index}"
                            )
                        )

                    with col2:

                        value = st.number_input(
                            "Amount",
                            min_value=0.0,
                            value=float(
                                condition["value"]
                            ),
                            key=(
                                f"value_"
                                f"{index}_"
                                f"{condition_index}"
                            )
                        )

                    updated_conditions.append(
                        {
                            "field": "amount",
                            "operator": operator,
                            "value": value
                        }
                    )

                # --------------------------------------
                # REASON
                # --------------------------------------

                reason = st.text_area(
                    "Reason",
                    value=rule["reason"],
                    key=f"reason_{index}"
                )

                # --------------------------------------
                # DELETE RULE
                # --------------------------------------

                if st.button(
                    "🗑️ Delete Rule",
                    key=f"delete_rule_{index}",
                    use_container_width=True
                ):

                    # Remove this rule
                    current_rules = st.session_state["rules"]["rules"]

                    current_rules.pop(index)

                    updated_rule_data = {
                        "rules": current_rules
                    }

                    # Save updated rules
                    save_rules(
                        updated_rule_data
                    )

                    # Update session state
                    st.session_state["rules"] = (
                        updated_rule_data
                    )

                    st.success(
                        "Rule deleted successfully!"
                    )

                    st.rerun()
                    
                updated_rules.append(
                    {
                        "name": rule["name"],
                        "conditions": updated_conditions,
                        "decision": decision,
                        "reason": reason
                    }
                )

        # ------------------------------------------
        # SAVE
        # ------------------------------------------

        if st.button(
            "💾 Save Rule Changes",
            use_container_width=True
        ):

            updated_rule_data = {
                "rules": updated_rules
            }

            save_rules(
                updated_rule_data
            )

            st.session_state["rules"] = (
                updated_rule_data
            )

            st.success(
                "Rules updated successfully!"
            )

            st.rerun()

            # --------------------------------------------------
# --------------------------------------------------
# ADD NEW RULE
# --------------------------------------------------

if "rules" in st.session_state:

    with st.expander("Add Rule", expanded=False):

        st.write(
            "Create a new amount-based approval rule manually."
        )

        col1, col2 = st.columns(2)

        # ------------------------------------------
        # DECISION
        # ------------------------------------------

        with col1:

            new_decision_type = st.selectbox(
                "Decision",
                [
                    "APPROVE",
                    "ESCALATE",
                    "REJECT",
                    "CUSTOM"
                ],
                key="new_rule_decision_type"
            )

            if new_decision_type == "CUSTOM":

                custom_decision = st.text_input(
                    "Enter Custom Decision",
                    placeholder="Example: MANAGER REVIEW",
                    key="custom_decision"
                )

                new_decision = (
                    custom_decision.strip().upper()
                )

            else:

                new_decision = new_decision_type

        # ------------------------------------------
        # OPERATOR
        # ------------------------------------------

        with col2:

            new_operator = st.selectbox(
                "Operator",
                [
                    ">",
                    "<",
                    ">=",
                    "<="
                ],
                key="new_rule_operator"
            )

        # ------------------------------------------
        # AMOUNT
        # ------------------------------------------

        new_amount = st.number_input(
            "Amount",
            min_value=0.0,
            value=1000.0,
            step=100.0,
            key="new_rule_amount"
        )

        # ------------------------------------------
        # REASON
        # ------------------------------------------

        new_reason = st.text_area(
            "Reason",
            placeholder=(
                "Example: Escalate claims above $3000."
            ),
            key="new_rule_reason"
        )

        # ------------------------------------------
        # ADD RULE
        # ------------------------------------------

        if st.button(
            "➕ Add Rule",
            use_container_width=True
        ):

            if not new_decision:

                st.warning(
                    "Please enter a decision."
                )

            elif not new_reason.strip():

                st.warning(
                    "Please provide a reason for the rule."
                )

            else:

                new_rule = {
                    "name": f"{new_decision.title()} Rule",

                    "conditions": [
                        {
                            "field": "amount",
                            "operator": new_operator,
                            "value": new_amount
                        }
                    ],

                    "decision": new_decision,

                    "reason": new_reason.strip()
                }

                current_rules = (
                    st.session_state["rules"]["rules"]
                )

                current_rules.append(new_rule)

                updated_rules = {
                    "rules": current_rules
                }

                save_rules(
                    updated_rules
                )

                st.session_state["rules"] = (
                    updated_rules
                )

                # Tell Streamlit to close the expander
                st.session_state["add_rule_success"] = True

                st.rerun()
# --------------------------------------------------
# CSV UPLOAD
# --------------------------------------------------

st.header("4. Upload Expense Claims")

uploaded_file = st.file_uploader(
    "Upload an expense CSV file",
    type=["csv"]
)


if uploaded_file is not None:

    try:

        df = pd.read_csv(uploaded_file)

        required_columns = [
            "claim_id",
            "employee",
            "department",
            "expense_type",
            "amount"
        ]

        missing_columns = [
            column
            for column in required_columns
            if column not in df.columns
        ]

        if missing_columns:

            st.error(
                "The uploaded CSV is missing these columns: "
                + ", ".join(missing_columns)
            )

            st.stop()

        # Make sure amount is numeric
        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        if df["amount"].isna().any():

            st.error(
                "Some expense amounts are not valid numbers."
            )

            st.stop()

        st.success(
            f"Successfully loaded {len(df)} expense claims."
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.session_state["expense_data"] = df

    except Exception as e:

        st.error(
            f"Could not read the CSV file: {e}"
        )


# --------------------------------------------------
# EVALUATION
# --------------------------------------------------

if "expense_data" in st.session_state:

    st.header("5. Evaluate Claims")

    if st.button(
        "Evaluate All Claims",
        type="primary"
    ):

        if "rules" not in st.session_state:

            st.warning(
                "Please generate policy rules first."
            )

        else:

            results = []

            df = st.session_state["expense_data"]

            for _, expense in df.iterrows():

                result = evaluate_expense(expense)

                results.append({
                    "Claim ID": expense["claim_id"],
                    "Employee": expense["employee"],
                    "Department": expense["department"],
                    "Amount": expense["amount"],
                    "Decision": result["decision"],
                    "Rule": result["rule"],
                    "Reason": result["reason"]
                })

            results_df = pd.DataFrame(results)

            st.session_state["results"] = results_df

# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------

if "results" in st.session_state:

    results_df = st.session_state["results"]

    st.header("6. Decision Dashboard")

    # --------------------------------------------------
    # METRICS
    # --------------------------------------------------

    total_claims = len(results_df)

    approved = (
        results_df["Decision"] == "APPROVE"
    ).sum()

    rejected = (
        results_df["Decision"] == "REJECT"
    ).sum()

    escalated = (
        results_df["Decision"] == "ESCALATE"
    ).sum()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Claims",
            total_claims
        )

    with col2:
        st.metric(
            "Approved",
            approved
        )

    with col3:
        st.metric(
            "Escalated",
            escalated
        )

    with col4:
        st.metric(
            "Rejected",
            rejected
        )

    st.divider()

    # --------------------------------------------------
    # DECISION DISTRIBUTION
    # --------------------------------------------------

    st.subheader("Decision Distribution")

    decision_counts = (
        results_df["Decision"]
        .value_counts()
        .rename_axis("Decision")
        .reset_index(name="Count")
    )

    st.bar_chart(
        decision_counts.set_index("Decision")
    )

    st.divider()

    # --------------------------------------------------
    # FILTER RESULTS
    # --------------------------------------------------

    st.subheader("Claim Results")

    filter_option = st.selectbox(
        "Filter by decision",
        [
            "ALL",
            "APPROVE",
            "ESCALATE",
            "REJECT"
        ]
    )

    if filter_option == "ALL":

        filtered_results = results_df

    else:

        filtered_results = results_df[
            results_df["Decision"] == filter_option
        ]

    st.dataframe(
        filtered_results,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # CLAIM DETAILS
    # --------------------------------------------------

    st.subheader("Claim Details")

    selected_claim = st.selectbox(
        "Select a claim",
        results_df["Claim ID"].tolist()
    )

    selected_row = results_df[
        results_df["Claim ID"] == selected_claim
    ].iloc[0]

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            f"**Claim ID:** {selected_row['Claim ID']}"
        )

        st.write(
            f"**Employee:** {selected_row['Employee']}"
        )

        st.write(
            f"**Department:** {selected_row['Department']}"
        )

        st.write(
            f"**Amount:** ${selected_row['Amount']}"
        )

    with col2:

        st.write(
            f"**Decision:** {selected_row['Decision']}"
        )

        st.write(
            f"**Rule Applied:** {selected_row['Rule']}"
        )

        st.write(
            f"**Reason:** {selected_row['Reason']}"
        )

    # --------------------------------------------------
    # AUDIT TRAIL
    # --------------------------------------------------

    st.divider()

    st.subheader("Decision Audit Trail")

    for _, row in results_df.iterrows():

        with st.expander(
            f"{row['Claim ID']} — {row['Decision']}"
        ):

            st.write(
                f"**Employee:** {row['Employee']}"
            )

            st.write(
                f"**Department:** {row['Department']}"
            )

            st.write(
                f"**Amount:** ${row['Amount']}"
            )

            st.write(
                f"**Rule Applied:** {row['Rule']}"
            )

            st.write(
                f"**Reason:** {row['Reason']}"
            )