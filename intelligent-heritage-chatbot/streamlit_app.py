"""
Intelligent Heritage Exploration Using Agentic AI — Streamlit Application

Node-grounded heritage exploration interface connected to the existing
Dharohar Setu / Humsafar FastAPI backend (SHREE AI Guide).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import streamlit as st

from components.heritage_cards import render_compact_node_panel
from components.theme import inject_heritage_theme
from services.backend_client import (
    BackendAPIError,
    BackendUnavailableError,
    HeritageBackendClient,
    get_configured_backend_url,
)

st.set_page_config(
    page_title="SHREE · Intelligent Heritage Exploration",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    defaults: Dict[str, Any] = {
        "backend_health": None,
        "backend_error": None,
        "sites_cache": None,
        "sites_error": None,
        "site_details_cache": {},
        "selected_site_id": None,
        "selected_node_id": None,
        "chat_histories": {},
        "pending_query": None,
        "new_chat_notice": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _get_client() -> HeritageBackendClient:
    return HeritageBackendClient(base_url=get_configured_backend_url())


def _check_backend(client: HeritageBackendClient) -> None:
    try:
        st.session_state.backend_health = client.check_health()
        st.session_state.backend_error = None
    except (BackendUnavailableError, BackendAPIError) as exc:
        st.session_state.backend_health = None
        st.session_state.backend_error = str(exc)


def _load_sites(client: HeritageBackendClient) -> List[Dict[str, Any]]:
    if st.session_state.sites_cache is None:
        try:
            st.session_state.sites_cache = client.get_sites(all_sites=True)
            st.session_state.sites_error = None
        except (BackendUnavailableError, BackendAPIError) as exc:
            st.session_state.sites_error = str(exc)
            return []
    return st.session_state.sites_cache or []


def _load_site_detail(client: HeritageBackendClient, site_id: int) -> Optional[Dict[str, Any]]:
    cache: Dict[int, Dict[str, Any]] = st.session_state.site_details_cache
    if site_id not in cache:
        try:
            cache[site_id] = client.get_site_detail(site_id)
        except (BackendUnavailableError, BackendAPIError) as exc:
            st.error(f"Could not load heritage nodes for site #{site_id}: {exc}")
            return None
    return cache[site_id]


def _build_topic_suggestions(site_name: str, node_name: str) -> List[Tuple[str, str]]:
    """Return node-appropriate (chip_label, question) pairs using the actual node name."""
    lower = node_name.lower()

    if "pillar" in lower or "iron" in lower:
        return [
            ("History", f"Tell me the history of the {node_name}."),
            ("Architecture", f"Describe the architecture and craftsmanship of the {node_name}."),
            ("Cultural Significance", f"What is the cultural significance of the {node_name}?"),
            ("Inscriptions", f"What do the inscriptions on the {node_name} tell us?"),
            ("Why is it famous?", f"Why is the {node_name} so famous?"),
            ("Interesting Facts", f"Share some interesting facts about the {node_name}."),
        ]

    monument_terms = (
        "mosque", "masjid", "darwaza", "gate", "minar", "tomb",
        "fort", "palace", "temple", "shrine", "stupa", "pillar", "mahal",
    )
    if any(term in lower for term in monument_terms) and "student" not in lower:
        return [
            ("History", f"Tell me the history of {node_name} at {site_name}."),
            ("Architecture", f"What architectural features should I notice at {node_name}?"),
            ("Cultural Significance", f"What is the cultural importance of {node_name}?"),
            ("Construction & Materials", f"How and with what materials was {node_name} built?"),
            ("Legends & Stories", f"What stories or legends are associated with {node_name}?"),
        ]

    return [
        ("Overview", f"Tell me about {node_name} at {site_name}."),
        ("Significance", f"What is the significance of {node_name} at {site_name}?"),
        ("What to Notice", f"What should visitors notice at {node_name}?"),
        ("Interesting Facts", f"Share interesting facts about {node_name} at {site_name}."),
        ("Visitor Information", f"What should a visitor know about {node_name}?"),
    ]


def _render_topic_chips(
    suggestions: List[Tuple[str, str]],
    conv_key: str,
    prefix: str,
) -> None:
    """Render compact clickable topic buttons in rows of up to 3."""
    cols_per_row = 3
    for start in range(0, len(suggestions), cols_per_row):
        row_items = suggestions[start : start + cols_per_row]
        cols = st.columns(len(row_items), gap="small")
        for idx, (label, question) in enumerate(row_items):
            if cols[idx].button(
                label,
                key=f"{prefix}_{conv_key}_{start + idx}",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state.pending_query = question
                st.rerun()


def _reset_conversation(conv_key: str, node_name: str) -> None:
    st.session_state.chat_histories[conv_key] = []
    st.session_state.pending_query = None
    st.session_state.new_chat_notice = node_name


def _send_and_display_turn(
    *,
    client: HeritageBackendClient,
    site_id: int,
    node_id: int,
    selected_node: Dict[str, Any],
    current_history: List[Dict[str, str]],
    query: str,
    assistant_name: str,
) -> None:
    """Display the user turn, call the FastAPI backend, and render SHREE's reply."""
    with st.chat_message("user", avatar="🧑"):
        st.markdown(query)

    with st.chat_message("assistant", avatar="🏛️"):
        with st.spinner(f"{assistant_name} is consulting the heritage archives..."):
            try:
                reply = client.send_chat_message(
                    site_id=site_id,
                    node_id=node_id,
                    qr_value=selected_node.get("qr_code_value"),
                    message=query,
                    history=current_history,
                )
            except (BackendUnavailableError, BackendAPIError) as exc:
                st.error(
                    f"Unable to reach {assistant_name}: {exc}. "
                    "Your previous conversation history has been preserved."
                )
                return

        current_history.append({"role": "user", "content": query})
        current_history.append({"role": "assistant", "content": reply})
        st.markdown(reply)


def main() -> None:
    _init_session_state()
    inject_heritage_theme()
    client = _get_client()

    if st.session_state.backend_health is None and st.session_state.backend_error is None:
        with st.spinner("Connecting to SHREE heritage guide..."):
            _check_backend(client)

    health = st.session_state.backend_health
    assistant_name = health.get("assistant", "SHREE") if health else "SHREE"

    # ── A. LEFT SIDEBAR: HERITAGE EXPLORATION ────────────────────────────────
    with st.sidebar:
        st.markdown(
            """
            <div class="sidebar-brand">
                <div class="sidebar-brand-kicker">HERITAGE EXPLORATION</div>
                <div class="sidebar-brand-title">🏛️ SHREE Heritage Guide</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if health:
            st.markdown(
                '<div class="conn-indicator"><span class="conn-dot-ok"></span> Connected</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="conn-indicator"><span class="conn-dot-err"></span> Disconnected</div>',
                unsafe_allow_html=True,
            )
            if st.session_state.backend_error:
                st.error(st.session_state.backend_error)

        sites = _load_sites(client)
        if st.session_state.sites_error:
            st.error(f"Failed to load heritage sites: {st.session_state.sites_error}")
            if st.button("Retry Connection", use_container_width=True):
                st.session_state.sites_cache = None
                _check_backend(client)
                st.rerun()
            st.stop()

        if not sites:
            st.warning("No heritage sites returned by the backend.")
            st.stop()

        site_ids = [s["id"] for s in sites]
        site_labels = {
            s["id"]: f"{s['name']} ({s['location']})" if s.get("location") else s["name"]
            for s in sites
        }

        if st.session_state.selected_site_id not in site_ids:
            st.session_state.selected_site_id = site_ids[0]
            st.session_state.selected_node_id = None

        chosen_site_id = st.selectbox(
            "Heritage Site",
            options=site_ids,
            index=site_ids.index(st.session_state.selected_site_id),
            format_func=lambda sid: site_labels[sid],
        )

        if chosen_site_id != st.session_state.selected_site_id:
            st.session_state.selected_site_id = chosen_site_id
            st.session_state.selected_node_id = None
            st.session_state.pending_query = None
            st.rerun()

        site_detail = _load_site_detail(client, st.session_state.selected_site_id)
        if not site_detail:
            st.stop()

        raw_nodes = site_detail.get("nodes") or []
        nodes = sorted(raw_nodes, key=lambda n: (n.get("sequence_order", 0), n.get("id", 0)))

        if not nodes:
            st.warning(f"No nodes found for {site_detail.get('name', 'this site')}.")
            st.stop()

        node_ids = [n["id"] for n in nodes]
        if st.session_state.selected_node_id not in node_ids:
            king_node = next((n for n in nodes if n.get("is_king")), nodes[0])
            st.session_state.selected_node_id = king_node["id"]

        st.markdown(f"#### Heritage Nodes ({len(nodes)})")
        st.caption(f"{site_detail['name']}")
        for node in nodes:
            nid = node["id"]
            seq = node.get("sequence_order", 0)
            is_active = nid == st.session_state.selected_node_id
            label = f"Stop {seq}: {node['name']}"
            if st.button(
                label,
                key=f"nav_node_{st.session_state.selected_site_id}_{nid}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                if not is_active:
                    st.session_state.selected_node_id = nid
                    st.session_state.pending_query = None
                    st.rerun()

        selected_node = next(n for n in nodes if n["id"] == st.session_state.selected_node_id)
        conv_key = f"{st.session_state.selected_site_id}:{st.session_state.selected_node_id}"
        if conv_key not in st.session_state.chat_histories:
            st.session_state.chat_histories[conv_key] = []

        st.divider()
        if st.button("🔄 New Conversation", key="sidebar_new_chat", type="secondary", use_container_width=True):
            _reset_conversation(conv_key, selected_node["name"])
            st.rerun()

        with st.expander("System Status", expanded=False):
            if health:
                st.caption(f"Service: {health.get('service', 'Backend')}")
                st.caption(f"Version: {health.get('version', 'unknown')}")
            st.caption(f"Endpoint: {client.base_url}")
            st.caption("Memory: Stateless per-node history sent with each request.")
            if st.button("Reconnect", key="sys_reconnect", type="secondary", use_container_width=True):
                st.session_state.sites_cache = None
                st.session_state.site_details_cache = {}
                _check_backend(client)
                st.rerun()

    # ── B. MAIN CONTENT: NODE CONTEXT PANEL ──────────────────────────────────
    if st.session_state.new_chat_notice:
        noticed_node = st.session_state.pop("new_chat_notice")
        st.toast(f"Started a fresh conversation for {noticed_node}.", icon="🔄")

    render_compact_node_panel(site_detail, selected_node)

    # ── C. SHREE CHAT INTERFACE ──────────────────────────────────────────────
    current_history: List[Dict[str, str]] = st.session_state.chat_histories[conv_key]

    header_col, action_col = st.columns([4.0, 1.4], vertical_alignment="center")
    with header_col:
        st.markdown(f"### 💬 Chat with {assistant_name} · {selected_node['name']}")
    with action_col:
        if st.button("🔄 New Conversation", key="main_new_chat", type="secondary", use_container_width=True):
            _reset_conversation(conv_key, selected_node["name"])
            st.rerun()

    # Welcome message always introduces SHREE and the active node
    welcome = (
        f"Namaste! I'm **{assistant_name}**, your intelligent heritage guide for "
        f"**{selected_node['name']}** at {site_detail['name']}. "
        "I can help you discover the history, architecture, cultural significance, "
        "and fascinating stories behind this place. What would you like to explore?"
    )
    with st.chat_message("assistant", avatar="🏛️"):
        st.markdown(welcome)

    # Render full conversation history without clipping
    for turn in current_history:
        avatar = "🧑" if turn["role"] == "user" else "🏛️"
        with st.chat_message(turn["role"], avatar=avatar):
            st.markdown(turn["content"])

    # Handle topic suggestion click or chat input submission
    pending_query: Optional[str] = st.session_state.pop("pending_query", None)
    typed_query = st.chat_input(f"Ask {assistant_name} about {selected_node['name']}...")
    active_query = pending_query or (typed_query.strip() if typed_query and typed_query.strip() else None)

    if active_query:
        _send_and_display_turn(
            client=client,
            site_id=st.session_state.selected_site_id,
            node_id=st.session_state.selected_node_id,
            selected_node=selected_node,
            current_history=current_history,
            query=active_query,
            assistant_name=assistant_name,
        )

    # Suggested topic buttons: prominent on fresh chat, compact expander once chatting
    suggestions = _build_topic_suggestions(site_detail["name"], selected_node["name"])
    if not current_history:
        st.caption(f"Suggested topics for {selected_node['name']}:")
        _render_topic_chips(suggestions, conv_key, prefix="suggest_open")
    else:
        with st.expander("Explore More Topics", expanded=False):
            _render_topic_chips(suggestions, conv_key, prefix="suggest_more")


if __name__ == "__main__":
    main()
