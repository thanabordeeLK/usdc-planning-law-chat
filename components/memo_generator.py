from __future__ import annotations
import json
from datetime import datetime
import streamlit as st
from config.app_config import ask_openai, has_openai_key

def _docs_context() -> str:
    return "\n\n".join(f"### {d.get('name')}\n{d.get('text','')[:7000]}" for d in st.session_state.get("law_documents", [])[:5])

def _chat_context() -> str:
    return "\n\n".join(f"Q: {x.get('question')}\nA: {x.get('answer')}" for x in st.session_state.get("law_chat_history", [])[-10:])

def _rule_memo(topic, facts, issue, recommendation) -> str:
    return f"""# Planning Legal Memo

วันที่จัดทำ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 1. หัวข้อ
{topic or '_ยังไม่ได้ระบุ_'}

## 2. ข้อเท็จจริงเบื้องต้น
{facts or '_ยังไม่ได้ระบุ_'}

## 3. ประเด็นที่ต้องตรวจสอบ
{issue or '_ยังไม่ได้ระบุ_'}

## 4. ข้อมูล/เอกสารประกอบ
- ผังเมืองรวมและข้อกำหนดการใช้ประโยชน์ที่ดินที่มีผลใช้บังคับ
- เอกสารสิทธิ์และแผนที่แปลงที่ดิน
- ข้อบัญญัติท้องถิ่น / กฎหมายควบคุมอาคาร / ประกาศเฉพาะพื้นที่
- ข้อมูลพื้นที่เสี่ยงภัย พื้นที่อนุรักษ์ และข้อจำกัดสิ่งแวดล้อม

## 5. ข้อเสนอแนะเบื้องต้น
{recommendation or 'ควรตรวจสอบเอกสารทางกฎหมายและข้อเท็จจริงเพิ่มเติมก่อนสรุปผล'}

## 6. Disclaimer
เอกสารนี้เป็นบันทึกวิเคราะห์เบื้องต้น ไม่ใช่คำวินิจฉัยทางกฎหมาย และต้องตรวจสอบกับหน่วยงานที่เกี่ยวข้องก่อนใช้งานจริง
"""

def _ai_prompt(topic, facts, issue, recommendation) -> str:
    return f"""โปรดจัดทำ Planning Legal Memo ภาษาไทยอย่างเป็นระบบ โดยไม่ใช่คำวินิจฉัยทางกฎหมาย

หัวข้อ: {topic}
ข้อเท็จจริง: {facts}
ประเด็นที่ต้องตรวจสอบ: {issue}
ข้อเสนอแนะเบื้องต้น: {recommendation}

ประวัติคำถาม:
{_chat_context()}

เอกสารที่อัปโหลด:
{_docs_context()}

รูปแบบ: Executive Summary, Facts, Issues, Documents to Check, Risk/Constraints, Next Steps, Disclaimer
"""

def render_memo_generator() -> None:
    st.markdown("#### 📝 Planning Legal Memo Generator")
    topic = st.text_input("หัวข้อ Memo", key="memo_topic")
    facts = st.text_area("ข้อเท็จจริงเบื้องต้น", height=120, key="memo_facts")
    issue = st.text_area("ประเด็นที่ต้องตรวจสอบ", height=120, key="memo_issue")
    recommendation = st.text_area("ข้อเสนอแนะเบื้องต้น", height=120, key="memo_recommendation")
    use_ai = st.checkbox("ใช้ GPT ช่วยร่าง Memo", value=has_openai_key(), key="memo_use_ai")
    if st.button("Generate Planning Legal Memo", use_container_width=True):
        memo = ask_openai(_ai_prompt(topic, facts, issue, recommendation), system_prompt="You are a cautious Thai urban planning legal memo assistant. Generate structured planning memo, not legal judgment.", temperature=0.2) if use_ai else _rule_memo(topic, facts, issue, recommendation)
        st.session_state["planning_law_memo_md"] = memo
        st.session_state["planning_law_memo_payload"] = {"topic": topic, "facts": facts, "issue": issue, "recommendation": recommendation, "generated_at": datetime.now().isoformat(), "ai": use_ai}
    memo = st.session_state.get("planning_law_memo_md", "")
    if memo:
        st.markdown(memo)
        st.download_button("Download Legal Memo Markdown", data=memo.encode("utf-8"), file_name="planning_legal_memo.md", mime="text/markdown", use_container_width=True)
        st.download_button("Download Memo Evidence JSON", data=json.dumps(st.session_state.get("planning_law_memo_payload", {}), ensure_ascii=False, indent=2).encode("utf-8"), file_name="planning_legal_memo_evidence.json", mime="application/json", use_container_width=True)
