from __future__ import annotations
import json
from datetime import datetime
import streamlit as st
from config.app_config import ask_openai, has_openai_key

def _rule_based_answer(question: str, *, member_mode: bool = False) -> str:
    q = question.lower().strip()
    if not q: return "กรุณาพิมพ์คำถามเกี่ยวกับกฎหมายผังเมือง การใช้ประโยชน์ที่ดิน หรือขั้นตอนตรวจสอบพื้นที่"
    if "ผังเมือง" in q or "zoning" in q or "โซน" in q or "สี" in q:
        base = "ควรเริ่มจากตรวจว่าพื้นที่อยู่ในเขตผังเมืองรวมใด สีผัง/ประเภทการใช้ประโยชน์ที่ดินคืออะไร และกิจการที่ต้องการทำเป็นประเภทที่อนุญาต มีเงื่อนไข หรือห้ามหรือไม่"
    elif "ที่ดิน" in q or "แปลง" in q or "ใช้ประโยชน์" in q:
        base = "ควรตรวจสภาพการใช้ประโยชน์ที่ดินจริง เอกสารสิทธิ์ ข้อกำหนดผังเมือง ระยะร่น พื้นที่เสี่ยงภัย พื้นที่อนุรักษ์ และข้อจำกัดเฉพาะของหน่วยงาน"
    elif "อาคาร" in q or "ก่อสร้าง" in q:
        base = "ควรตรวจข้อกำหนดผังเมืองร่วมกับกฎหมายควบคุมอาคาร เช่น ประเภทอาคาร ความสูง ระยะร่น ที่จอดรถ ทางเข้าออก และข้อกำหนดเฉพาะพื้นที่"
    else:
        base = "ประเด็นนี้ควรพิจารณาจากข้อมูลพื้นที่จริง ผังเมืองที่มีผลใช้บังคับ เอกสารสิทธิ์ ข้อจำกัดสิ่งแวดล้อม และข้อเท็จจริงของโครงการ"
    return base + ("\n\nในโหมดสมาชิก แนะนำให้อัปโหลดเอกสารหรือสรุปข้อเท็จจริงเพื่อสร้าง Planning Legal Memo ได้" if member_mode else "\n\nสำหรับผู้ใช้ทั่วไป คำตอบนี้เป็นข้อมูลเบื้องต้น ไม่ใช่คำวินิจฉัยทางกฎหมาย")

def _build_ai_prompt(question: str, member_mode: bool) -> str:
    docs = st.session_state.get("law_documents", [])
    doc_context = "\n\n".join(f"### {d.get('name')}\n{d.get('text','')[:5000]}" for d in docs[:3])
    return f"""โปรดตอบคำถามกฎหมายผังเมืองภาษาไทยอย่างระมัดระวัง ไม่ใช่คำวินิจฉัยทางกฎหมาย
ให้ระบุขั้นตอนตรวจสอบ ข้อมูลที่ต้องใช้ และหน่วยงานที่ควรตรวจสอบ

โหมดสมาชิก: {member_mode}

คำถาม:
{question}

เอกสารอ้างอิง:
{doc_context if doc_context else "ไม่มีเอกสารอัปโหลด"}
"""

def render_legal_chat(member_mode: bool = False) -> None:
    st.markdown("#### 💬 Legal Chat")
    if "law_chat_history" not in st.session_state: st.session_state["law_chat_history"] = []
    use_ai = False
    if member_mode:
        use_ai = st.checkbox("ใช้ GPT Legal/Planning Assistant", value=has_openai_key(), key="law_chat_use_ai", help="ต้องตั้งค่า OPENAI_API_KEY")
    question = st.text_area("คำถาม", height=120, key="law_chat_question", placeholder="เช่น พื้นที่สีเขียวพัฒนาอาคารได้หรือไม่")
    if st.button("ตอบคำถาม", use_container_width=True, key="law_chat_submit"):
        answer = ask_openai(_build_ai_prompt(question, member_mode), system_prompt="You are a cautious Thai urban planning law assistant. Provide planning/legal information, not legal judgment.", temperature=0.2) if use_ai else _rule_based_answer(question, member_mode=member_mode)
        st.session_state["law_chat_history"].append({"time": datetime.now().isoformat(), "question": question, "answer": answer, "mode": "ai" if use_ai else "rule"})
    hist = st.session_state.get("law_chat_history", [])
    if hist:
        st.markdown("#### ประวัติคำถาม")
        for item in reversed(hist[-10:]):
            st.markdown(f"**Q:** {item.get('question')}")
            st.info(item.get("answer"))
        st.download_button("Download chat history JSON", data=json.dumps(hist, ensure_ascii=False, indent=2).encode("utf-8"), file_name="planning_law_chat_history.json", mime="application/json", use_container_width=True)
