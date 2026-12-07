"""Browser demo for the existing grounded answer checker."""

from dataclasses import asdict

import streamlit as st

from grounded import check


st.set_page_config(page_title="Grounded or not")
st.title("Grounded or not")

reference = st.text_area(
    "Reference policy",
    value=(
        "Customers can cancel an order within 30 minutes of placing it. "
        "Approved refunds are credited within 5 business days."
    ),
    height=120,
)
answer = st.text_area(
    "AI answer",
    value=(
        "Approved refunds are credited within 5 business days. "
        "Customers can cancel an order within 60 minutes of placing it."
    ),
    height=120,
)

if st.button("Check claims", type="primary"):
    if not reference.strip() or not answer.strip():
        st.warning("Enter both a reference policy and an AI answer.")
    else:
        verdicts = check(reference, answer)
        if verdicts:
            st.table([asdict(verdict) for verdict in verdicts])
        else:
            st.info("No claims found in the answer.")
