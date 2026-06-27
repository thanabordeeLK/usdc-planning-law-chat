# USDC Planning Law Chat

ระบบพูดคุยข้อกฎหมายผังเมือง / Planning Law Assistant สำหรับเชื่อมกับ USDC / Urban OS Portal

## Features

- Public Legal Chat
- Member Legal Assistant
- Rule-based fallback without OpenAI
- Optional GPT assistant with `OPENAI_API_KEY`
- Upload PDF / TXT / Markdown
- Extract document text
- Generate Planning Legal Memo
- Export Markdown / JSON
- External links back to Portal / Urban OS / Land Use Checker

## Local run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Secrets

```toml
LAW_CHAT_AUTH_MODE = "passcode"
LAW_CHAT_MEMBER_CODE = "member-code"
LAW_CHAT_ADMIN_CODE = "admin-code"

OPENAI_API_KEY = "your-key"
OPENAI_MODEL = "gpt-4.1-mini"

PORTAL_HOME_URL = "https://your-usdc-city-portal.app"
URBAN_OS_APP_URL = "https://your-urban-os.streamlit.app"
LANDUSE_APP_URL = "https://your-landuse-checker.streamlit.app"
```

For local development without passcode:

```toml
LAW_CHAT_AUTH_MODE = "open"
```

## Disclaimer

This app provides preliminary planning/legal information. It is not legal advice, not a legal ruling, and must be verified with official documents and competent agencies.
