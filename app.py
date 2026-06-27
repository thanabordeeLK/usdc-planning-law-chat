from __future__ import annotations
from datetime import datetime
import streamlit as st
from config.app_config import APP_TITLE, APP_SUBTITLE, get_external_url
from components.access_control import render_access_panel, is_member, is_admin, get_current_role
from components.disclaimer import render_disclaimer
from components.legal_chat import render_legal_chat
from components.document_upload import render_document_upload
from components.memo_generator import render_memo_generator

def configure_page():
    st.set_page_config(page_title="USDC Planning Law Chat", page_icon="⚖️", layout="wide", initial_sidebar_state="expanded")

def inject_css():
    st.markdown("""
    <style>
    .block-container { padding-top: 1.4rem; }
    .law-card { border:1px solid rgba(0,242,254,.24); background:rgba(13,27,42,.72); border-radius:14px; padding:16px 18px; margin-bottom:12px; }
    </style>
    """, unsafe_allow_html=True)

def render_header():
    st.title(APP_TITLE)
    st.markdown(f"*{APP_SUBTITLE}*")

def render_public_home():
    st.markdown("### ⚖️ Public Planning Law Chat")
    st.info("โหมดผู้ใช้ทั่วไปใช้สำหรับถามข้อมูลเบื้องต้นเกี่ยวกับกฎหมายผังเมือง ขั้นตอนตรวจสอบพื้นที่ และข้อควรระวังทั่วไป ไม่ใช่คำวินิจฉัยทางกฎหมาย")
    c1, c2, c3 = st.columns(3)
    c1.metric("ถามทั่วไป", "Public")
    c2.metric("วิเคราะห์เอกสาร", "Member only")
    c3.metric("สร้าง Legal Memo", "Member only")
    render_disclaimer(compact=True)
    render_legal_chat(member_mode=False)

def render_member_workspace():
    st.markdown("### 🧭 Member Legal / Planning Assistant")
    st.caption("ถามตอบข้อกฎหมายผังเมือง อัปโหลดเอกสาร และสร้าง Planning Legal Memo")
    tab_chat, tab_docs, tab_memo, tab_settings = st.tabs(["💬 Legal Chat", "📎 Document Upload", "📝 Planning Legal Memo", "⚙️ Settings"])
    with tab_chat:
        render_disclaimer(compact=False)
        render_legal_chat(member_mode=True)
    with tab_docs:
        render_document_upload()
    with tab_memo:
        render_memo_generator()
    with tab_settings:
        st.markdown("#### External links")
        for label, key in [("กลับ USDC Portal", "PORTAL_HOME_URL"), ("เปิด Urban OS Core", "URBAN_OS_APP_URL"), ("เปิด Land Use Checker", "LANDUSE_APP_URL")]:
            url = get_external_url(key)
            if url: st.link_button(label, url, use_container_width=True)
            else: st.info(f"ยังไม่ได้ตั้งค่า {key}")
        st.json({"role": get_current_role(), "documents": len(st.session_state.get("law_documents", [])), "chat_messages": len(st.session_state.get("law_chat_history", [])), "generated_at": datetime.now().isoformat()})
        if is_admin(): st.warning("Admin Console / Knowledge Base Manager จะพัฒนาในขั้นถัดไป")

def main():
    configure_page(); inject_css(); render_header()
    with st.sidebar:
        role = render_access_panel()
        st.markdown("---")
        st.caption("USDC Planning Law Chat")
        st.caption("Public = ถามทั่วไป / Member = วิเคราะห์เอกสารและ memo")
    render_member_workspace() if is_member(role) else render_public_home()

if __name__ == "__main__":
    main()
