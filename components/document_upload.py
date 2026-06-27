from __future__ import annotations
import io
from pathlib import Path
import streamlit as st

def _read_pdf(uploaded_file) -> str:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(uploaded_file.getvalue()))
    return "\n\n".join((page.extract_text() or "") for page in reader.pages[:50])

def _read_text(uploaded_file) -> str:
    raw = uploaded_file.getvalue()
    for enc in ["utf-8", "utf-8-sig", "cp874", "tis-620"]:
        try: return raw.decode(enc)
        except Exception: pass
    return raw.decode("latin1", errors="ignore")

def render_document_upload() -> None:
    st.markdown("#### 📎 Upload Legal / Planning Documents")
    uploaded_files = st.file_uploader("Upload documents", type=["pdf", "txt", "md"], accept_multiple_files=True, key="law_doc_uploader")
    if "law_documents" not in st.session_state: st.session_state["law_documents"] = []
    if uploaded_files:
        for f in uploaded_files:
            try:
                suffix = Path(f.name).suffix.lower()
                text = _read_pdf(f) if suffix == ".pdf" else _read_text(f)
                if f.name not in {d.get("name") for d in st.session_state["law_documents"]}:
                    st.session_state["law_documents"].append({"name": f.name, "type": suffix.replace(".", ""), "text": text, "chars": len(text)})
            except Exception as exc:
                st.error(f"อ่านไฟล์ {f.name} ไม่สำเร็จ: {exc}")
    docs = st.session_state.get("law_documents", [])
    if not docs:
        st.info("ยังไม่มีเอกสาร"); return
    st.success(f"มีเอกสารใน session: {len(docs)} ไฟล์")
    for i, d in enumerate(docs):
        st.markdown(f"**{i+1}. {d.get('name')}**")
        st.caption(f"type={d.get('type')} / chars={d.get('chars'):,}")
        with st.expander("Preview text", expanded=False):
            st.text_area("Extracted text", value=d.get("text", "")[:8000], height=220, key=f"law_doc_preview_{i}")
    combined = "\n\n".join(f"### {d.get('name')}\n{d.get('text')}" for d in docs)
    st.download_button("Download extracted text", data=combined.encode("utf-8"), file_name="planning_law_documents_extracted.txt", mime="text/plain", use_container_width=True)
    if st.button("Clear uploaded documents", use_container_width=True):
        st.session_state["law_documents"] = []
        st.rerun()
