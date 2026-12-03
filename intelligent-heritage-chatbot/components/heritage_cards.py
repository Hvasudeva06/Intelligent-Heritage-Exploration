"""Compact heritage site & node context panel using real backend data."""

from html import escape
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

import requests
import streamlit as st


@st.cache_data(ttl=600, show_spinner=False)
def _is_image_reachable(url: str) -> bool:
    """Verify that an image URL is valid and responds with an image/2xx status."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    headers = {"User-Agent": "SHREE-Heritage-Explorer/1.0"}
    try:
        resp = requests.head(url, timeout=4.0, allow_redirects=True, headers=headers)
        if resp.status_code == 405:
            resp = requests.get(url, timeout=5.0, stream=True, headers=headers)
        if not resp.ok:
            return False
        ctype = resp.headers.get("Content-Type", "").lower()
        return (not ctype) or ("image/" in ctype) or ("octet-stream" in ctype)
    except requests.RequestException:
        return False


def _collect_site_image_urls(site: Dict[str, Any]) -> List[str]:
    urls: List[str] = []
    for img in site.get("images") or []:
        if isinstance(img, dict) and img.get("image_url"):
            urls.append(str(img["image_url"]).strip())
    if site.get("image"):
        urls.append(str(site["image"]).strip())
    return urls


def _extract_node_image_urls(node: Dict[str, Any]) -> List[str]:
    urls: List[str] = []
    for img in node.get("images") or []:
        if isinstance(img, dict) and img.get("image_url"):
            urls.append(str(img["image_url"]).strip())
    if node.get("image_url"):
        urls.append(str(node["image_url"]).strip())
    return urls


def resolve_node_and_site_image(
    site: Dict[str, Any], node: Dict[str, Any]
) -> Tuple[Optional[str], Optional[str]]:
    """
    Resolve (node_specific_image_url, site_overview_image_url).

    If a node's image URL is identical to the site's general image or is reused
    across multiple nodes of the same site (e.g., Qutub Minar's site photo
    attached to every node), treat it strictly as a site-level overview image
    rather than misrepresenting it as a photo of the individual node.
    """
    site_urls = _collect_site_image_urls(site)
    site_url_set = set(site_urls)

    # Count how many nodes in this site share each image URL
    url_node_counts: Dict[str, int] = {}
    for n in site.get("nodes") or []:
        for u in set(_extract_node_image_urls(n)):
            url_node_counts[u] = url_node_counts.get(u, 0) + 1

    node_urls = _extract_node_image_urls(node)
    unique_node_url: Optional[str] = None
    for candidate in node_urls:
        is_site_duplicate = candidate in site_url_set
        is_shared_across_nodes = url_node_counts.get(candidate, 0) > 1
        if not is_site_duplicate and not is_shared_across_nodes:
            if _is_image_reachable(candidate):
                unique_node_url = candidate
                break

    site_overview_url: Optional[str] = None
    for candidate in site_urls:
        if _is_image_reachable(candidate):
            site_overview_url = candidate
            break
    if not site_overview_url:
        # Check if all nodes shared a site-level photo
        for candidate in node_urls:
            if _is_image_reachable(candidate):
                site_overview_url = candidate
                break

    return unique_node_url, site_overview_url


def render_compact_node_panel(site: Dict[str, Any], node: Dict[str, Any]) -> None:
    """
    Render a compact, high-contrast summary of the active site and node so the
    chatbot remains prominently visible without excessive scrolling.
    """
    site_name = escape(str(site.get("name", "Heritage Site")))
    location = escape(str(site.get("location") or ""))
    breadcrumb = f"{site_name} · {location}" if location else site_name

    node_name = escape(str(node.get("name", "Heritage Node")))
    seq = node.get("sequence_order", 0)
    is_king = bool(node.get("is_king"))
    raw_desc = str(
        node.get("description")
        or "Select a topic below or ask SHREE a question to explore this heritage spot."
    )
    description = escape(raw_desc)

    king_pill = '<span class="node-pill">Main Entrance</span>' if is_king else ""
    stop_pill = f'<span class="node-pill">Stop #{seq}</span>'

    node_image_url, site_overview_url = resolve_node_and_site_image(site, node)

    col_info, col_media = st.columns([3.4, 1.3], gap="medium")
    with col_info:
        st.markdown(
            f"""
            <div class="node-header-box">
                <div class="node-breadcrumb">{breadcrumb}</div>
                <div class="node-title">{node_name} {stop_pill}{king_pill}</div>
                <p class="node-desc">{description}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_media:
        if node_image_url:
            safe_url = escape(node_image_url, quote=True)
            st.markdown(
                f"""
                <div class="node-image-frame">
                    <img src="{safe_url}" alt="{node_name}" loading="lazy" />
                    <div class="node-image-caption">{node_name}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            sub_text = (
                f"Site overview in Details below"
                if site_overview_url
                else "No node photo available"
            )
            st.markdown(
                f"""
                <div class="node-image-placeholder">
                    <div class="node-image-placeholder-icon">🏛️</div>
                    <div class="node-image-placeholder-title">{node_name}</div>
                    <div class="node-image-placeholder-sub">{escape(sub_text)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    has_details = any(site.get(k) for k in ("summary", "history", "fun_facts")) or bool(
        site_overview_url and not node_image_url
    )
    if has_details:
        with st.expander(f"Site & Historical Details · {site.get('name', 'Heritage Site')}", expanded=False):
            if site_overview_url and not node_image_url:
                st.caption(f"Site overview image: {site.get('name', 'Heritage Site')} (general site view, not specific to {node.get('name', 'this node')})")
                st.image(site_overview_url, width=320)
            if site.get("summary"):
                st.markdown("**Overview**")
                st.write(site["summary"])
            if site.get("history"):
                st.markdown("**History & Cultural Details**")
                st.write(site["history"])
            if site.get("fun_facts"):
                st.markdown("**Interesting Facts & Significance**")
                st.write(site["fun_facts"])
