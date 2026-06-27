from __future__ import annotations
import os
import streamlit as st

APP_TITLE = "⚖️ USDC Planning Law Chat"
APP_SUBTITLE = "ระบบพูดคุยข้อกฎหมายผังเมือง / Planning Law Assistant"

def get_secret(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, None)
        if value: return str(value)
    except Exception:
        pass
    return os.getenv(name, default)

def get_external_url(name: str) -> str:
    return get_secret(name, "")

def auth_mode() -> str:
    return get_secret("LAW_CHAT_AUTH_MODE", "public").lower().strip()

def member_code() -> str:
    return get_secret("LAW_CHAT_MEMBER_CODE", "")

def admin_code() -> str:
    return get_secret("LAW_CHAT_ADMIN_CODE", "")

def openai_model() -> str:
    return get_secret("OPENAI_MODEL", "gpt-4.1-mini")

def has_openai_key() -> bool:
    return bool(get_secret("OPENAI_API_KEY", ""))

def ask_openai(prompt: str, *, system_prompt: str = "", temperature: float = 0.2) -> str:
    api_key = get_secret("OPENAI_API_KEY", "")
    if not api_key:
        return "ยังไม่ได้ตั้งค่า OPENAI_API_KEY ระบบจึงใช้คำตอบแบบ rule-based แทน"
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        messages = []
        if system_prompt: messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        res = client.chat.completions.create(model=openai_model(), messages=messages, temperature=temperature)
        return res.choices[0].message.content or ""
    except Exception as exc:
        return f"เรียก OpenAI ไม่สำเร็จ: {exc}"
