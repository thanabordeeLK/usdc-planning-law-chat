from __future__ import annotations
import streamlit as st
from config.app_config import auth_mode, member_code, admin_code

ROLE_PUBLIC = "ผู้ใช้ทั่วไป"
ROLE_MEMBER = "สมาชิก / Legal Assistant"
ROLE_ADMIN = "ผู้ดูแลระบบ"

def _query_role() -> str:
    try: raw = str(dict(st.query_params).get("role", "public")).lower()
    except Exception: raw = "public"
    if raw in {"member", "analyst", "research", "legal_member"}: return ROLE_MEMBER
    if raw in {"admin", "backoffice"}: return ROLE_ADMIN
    return ROLE_PUBLIC

def get_current_role() -> str:
    role = st.session_state.get("law_chat_role")
    return role if role in {ROLE_PUBLIC, ROLE_MEMBER, ROLE_ADMIN} else ROLE_PUBLIC

def is_member(role: str | None = None) -> bool:
    return (role or get_current_role()) in {ROLE_MEMBER, ROLE_ADMIN}

def is_admin(role: str | None = None) -> bool:
    return (role or get_current_role()) == ROLE_ADMIN

def render_access_panel() -> str:
    st.markdown("### 👤 กลุ่มผู้ใช้")
    roles = [ROLE_PUBLIC, ROLE_MEMBER, ROLE_ADMIN]
    selected = st.selectbox("User role", roles, index=roles.index(_query_role()), key="law_chat_role_selector")
    mode, m_code, a_code = auth_mode(), member_code(), admin_code()
    if mode == "open":
        st.session_state["law_chat_role"] = selected; st.caption("Access mode: open / development"); return selected
    if selected == ROLE_PUBLIC:
        st.session_state["law_chat_role"] = ROLE_PUBLIC; st.caption("Public legal chat"); return ROLE_PUBLIC
    code = st.text_input("Access code", type="password", key="law_chat_access_code", placeholder="ใส่รหัสสมาชิกหรือผู้ดูแลระบบ")
    if selected == ROLE_MEMBER:
        if m_code and code == m_code:
            st.session_state["law_chat_role"] = ROLE_MEMBER; st.success("เข้าสู่โหมดสมาชิก"); return ROLE_MEMBER
        if a_code and code == a_code:
            st.session_state["law_chat_role"] = ROLE_ADMIN; st.success("เข้าสู่โหมดผู้ดูแลระบบ"); return ROLE_ADMIN
        st.session_state["law_chat_role"] = ROLE_PUBLIC; st.warning("ต้องใส่รหัสสมาชิกก่อนใช้ Legal Assistant แบบเต็ม"); return ROLE_PUBLIC
    if selected == ROLE_ADMIN and a_code and code == a_code:
        st.session_state["law_chat_role"] = ROLE_ADMIN; st.success("เข้าสู่โหมดผู้ดูแลระบบ"); return ROLE_ADMIN
    st.session_state["law_chat_role"] = ROLE_PUBLIC; st.warning("รหัสไม่ถูกต้อง"); return ROLE_PUBLIC
