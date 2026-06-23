"""Phase 8: Streamlit dashboard. Four tabs, every screen traces back to source

text: Obligation Explorer, Coverage View, Gap Report, Compliance Q&A.

Run with: streamlit run src/covenant/dashboard/app.py
"""

import html

import streamlit as st

from covenant.db import Store
from covenant.ingestion import load_section

st.set_page_config(page_title="COVENANT - Regulatory Compliance Engine", layout="wide")


@st.cache_resource
def get_store() -> Store:
    return Store()


@st.cache_resource
def get_qa_retriever():
    import chromadb

    from covenant.config import CHROMA_DIR
    from covenant.qa.indexer import COLLECTION_NAME, build_regulation_index
    from covenant.qa.retriever import HybridRetriever

    build_regulation_index()
    client_db = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client_db.get_collection(COLLECTION_NAME)
    return HybridRetriever(collection)


@st.cache_resource
def get_llm_client():
    from covenant.llm import LLMClient

    return LLMClient()


def highlight_span(raw_text: str, char_start: int, char_end: int) -> str:
    before = html.escape(raw_text[:char_start])
    middle = html.escape(raw_text[char_start:char_end])
    after = html.escape(raw_text[char_end:])
    return (
        f"<div style='white-space: pre-wrap; font-family: monospace; "
        f"line-height: 1.5;'>{before}"
        f"<mark style='background-color: #ffe066;'>{middle}</mark>"
        f"{after}</div>"
    )


def obligation_explorer_tab(store: Store) -> None:
    st.header("Obligation Explorer")
    st.caption("Every obligation traces back to an exact span in the source regulation text.")

    obligations = store.list_obligations()
    search = st.text_input("Search (action, normalized statement, actor)", "")

    filtered = obligations
    if search:
        needle = search.lower()
        filtered = [
            o
            for o in obligations
            if needle in o.action.lower()
            or needle in o.normalized_statement.lower()
            or needle in o.actor.lower()
        ]

    st.write(f"{len(filtered)} of {len(obligations)} obligations")
    rows = [
        {
            "id": o.id,
            "section": o.citation.section,
            "modality": o.modality,
            "type": o.obligation_type,
            "actor": o.actor,
            "statement": o.normalized_statement,
        }
        for o in filtered
    ]
    st.dataframe(rows, use_container_width=True, height=300)

    st.subheader("Inspect an obligation")
    ids = [o.id for o in filtered]
    if not ids:
        st.info("No obligations match the search.")
        return
    selected_id = st.selectbox("Obligation ID", ids)
    obligation = store.get_obligation(selected_id)
    if obligation is None:
        return

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Actor:** {obligation.actor}")
        st.markdown(f"**Modality:** {obligation.modality}")
        st.markdown(f"**Type:** {obligation.obligation_type}")
        st.markdown(f"**Trigger:** {obligation.trigger or '—'}")
        st.markdown(f"**Deadline:** {obligation.deadline or '—'}")
    with col2:
        st.markdown(f"**Citation:** {obligation.citation.source} {obligation.citation.section}")
        st.markdown(
            f"**Char span:** {obligation.citation.char_start}-{obligation.citation.char_end}"
        )

    st.markdown("**Source text (highlighted span):**")
    section = load_section(obligation.citation.section)
    st.markdown(
        highlight_span(
            section.raw_text, obligation.citation.char_start, obligation.citation.char_end
        ),
        unsafe_allow_html=True,
    )


def coverage_view_tab(store: Store) -> None:
    st.header("Coverage View")
    st.caption(
        "Each obligation mapped against the internal policy: covered / partial / absent / contradictory."
    )

    obligations = {o.id: o for o in store.list_obligations()}
    mappings = store.list_policy_mappings()

    counts: dict[str, int] = {}
    for m in mappings:
        counts[m.coverage] = counts.get(m.coverage, 0) + 1
    st.bar_chart(counts)

    coverage_filter = st.multiselect(
        "Filter by coverage", ["covered", "partial", "absent", "contradictory"], default=[]
    )
    rows = []
    for m in mappings:
        if coverage_filter and m.coverage not in coverage_filter:
            continue
        ob = obligations.get(m.obligation_id)
        rows.append(
            {
                "obligation_id": m.obligation_id,
                "section": ob.citation.section if ob else "?",
                "coverage": m.coverage,
                "confidence": m.confidence,
                "statement": ob.normalized_statement if ob else "",
                "rationale": m.rationale,
            }
        )
    st.dataframe(rows, use_container_width=True, height=500)


def gap_report_tab(store: Store) -> None:
    st.header("Gap Report")
    st.caption("Obligations flagged absent, partial, or contradictory, with policy evidence.")

    obligations = {o.id: o for o in store.list_obligations()}
    mappings = {m.obligation_id: m for m in store.list_policy_mappings()}
    gaps = store.list_gaps()

    severity_filter = st.multiselect("Filter by severity", ["high", "medium", "low"], default=[])
    filtered_gaps = [g for g in gaps if not severity_filter or g.severity in severity_filter]
    st.write(f"{len(filtered_gaps)} of {len(gaps)} gaps")

    severity_order = {"high": 0, "medium": 1, "low": 2}
    for gap in sorted(filtered_gaps, key=lambda g: severity_order.get(g.severity, 3)):
        ob = obligations.get(gap.obligation_id)
        mapping = mappings.get(gap.obligation_id)
        title = f"[{gap.severity.upper()}] {gap.gap_type} — {gap.obligation_id}"
        with st.expander(title):
            if ob:
                st.markdown(f"**Obligation:** {ob.normalized_statement}")
                st.markdown(f"**Source:** {ob.citation.source} {ob.citation.section}")
            st.markdown(f"**Detail:** {gap.detail}")
            if mapping and mapping.policy_evidence:
                st.markdown("**Policy evidence considered:**")
                for span in mapping.policy_evidence:
                    st.markdown(f"> {span.text}")
            elif mapping:
                st.markdown("_No policy evidence found (nothing relevant retrieved)._")


def qa_tab() -> None:
    st.header("Compliance Q&A")
    st.caption(
        "Answers are grounded in the indexed regulation text and cite the exact section relied on."
    )

    question = st.text_input("Ask a question about the regulation")
    if st.button("Ask") and question:
        from covenant.qa.generator import answer_question

        retriever = get_qa_retriever()
        client = get_llm_client()
        with st.spinner("Retrieving and generating..."):
            result = answer_question(question, retriever, client)

        if result.abstained:
            st.warning(result.answer)
        else:
            st.success(result.answer)
            st.markdown("**Citations:**")
            for citation in result.citations:
                section = load_section(citation.section)
                st.markdown(f"`{citation.source} {citation.section}`")
                st.markdown(
                    highlight_span(section.raw_text, citation.char_start, citation.char_end),
                    unsafe_allow_html=True,
                )


def main() -> None:
    st.title("COVENANT — Regulatory & Compliance Intelligence Engine")
    store = get_store()

    tabs = st.tabs(["Obligation Explorer", "Coverage View", "Gap Report", "Compliance Q&A"])
    with tabs[0]:
        obligation_explorer_tab(store)
    with tabs[1]:
        coverage_view_tab(store)
    with tabs[2]:
        gap_report_tab(store)
    with tabs[3]:
        qa_tab()


if __name__ == "__main__":
    main()
