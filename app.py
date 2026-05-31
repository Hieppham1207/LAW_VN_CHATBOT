import streamlit as st
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/chat")

# =========================

# PAGE CONFIG

# =========================

st.set_page_config(
    page_title="Trợ lý pháp lý AI",
    page_icon="⚖️",
    layout="wide"
    )

# =========================

# CUSTOM CSS

# =========================

# CUSTOM CSS
st.markdown("""
            <style>

            /* =========================
            GLOBAL
            ========================= */

            .stApp {
                background-color: #FFFFFF;
                color: #111827;
                font-family: "Segoe UI", sans-serif;
            }

            TOP BAR - Fix đen
            ========================= */

            /* Decoration bar (dải màu trên cùng) */
            [data-testid="stDecoration"] {
                background-color: #1565C0 !important;
                height: 100% !important;
            }

            /* Header wrapper */
            [data-testid="stHeader"] {
                background-color: #1565C0 !important;
            }

            /* Toolbar */
            [data-testid="stToolbar"] {
                background-color: #1565C0 !important;
            }

            /* Toàn bộ icon/button trên topbar */
            [data-testid="stToolbar"] *,
            [data-testid="stHeader"] * {
                color: #FFFFFF !important;
                fill: #FFFFFF !important;
            }

            /* =========================
            SIDEBAR
            ========================= */

            [data-testid="stSidebar"] {
                background-color: #87CEEB !important;
                border-right: 1px solid #6BAED4;
            }

            [data-testid="stSidebar"] * {
                color: #000000 !important;
            }
            /* =========================
            SIDEBAR BUTTONS   
            ========================= */

            [data-testid="stSidebar"] .stButton > button {
                background-color: #90EE90 !important;
                color: #1a5c1a !important;
                border: 1px solid #5cb85c !important;
                border-radius: 10px !important;
            }

            [data-testid="stSidebar"] .stButton > button:hover {
                background-color: #6dd96d !important;
                border-color: #4a9a4a !important;
            }

            /* =========================
            MAIN BLOCK
            ========================= */

            .block-container {
                background-color: #FFFFFF;
                padding-top: 2rem !important;
                padding-bottom: 2rem !important;
                max-width: 860px !important;
            }

            /* =========================
            HEADER
            ========================= */

            .main-title {
                text-align: center;
                color: #1565C0;
                font-size: 42px;
                font-weight: 700;
                margin-top: 10px;
                margin-bottom: 5px;
                letter-spacing: -0.5px;
            }

            .subtitle {
                text-align: center;
                color: #111827;
                font-size: 18px;
                margin-bottom: 30px;
            }

            /* =========================
            CHAT MESSAGE
            ========================= */

            [data-testid="stChatMessage"] {
                border-radius: 18px;
                padding: 14px 18px;
                margin: 12px 0;
                animation: fadeIn 0.25s ease-in-out;
            }

            [data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-user"]) {
                background-color: #DBEAFE;
                border: 1px solid #BFDBFE;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
            }

            [data-testid="stChatMessage"]:has(div[data-testid="chatAvatarIcon-assistant"]) {
                background-color: #FFFFFF;
                border: 1px solid #E5E7EB;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
            }

            [data-testid="stChatMessage"] p,
            [data-testid="stChatMessage"] span,
            [data-testid="stChatMessage"] div,
            [data-testid="stChatMessage"] li,
            [data-testid="stChatMessage"] ul,
            [data-testid="stChatMessage"] ol,
            [data-testid="stChatMessage"] strong,
            [data-testid="stChatMessage"] em,
            [data-testid="stChatMessage"] code,
            [data-testid="stChatMessage"] a {
                color: #111827 !important;
            }

            /* =========================
            CHAT INPUT
            ========================= */

            [data-testid="stChatInput"] {
                background-color: #FFFFFF !important;
                border-radius: 16px !important;
                border: 1.5px solid #CBD5E1 !important;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.07) !important;
            }

            [data-testid="stChatInput"]:focus-within {
                border-color: #1565C0 !important;
                box-shadow: 0 0 0 3px rgba(21, 101, 192, 0.12) !important;
            }

            textarea {
                background-color: #FFFFFF !important;
                color: #111827 !important;
                border-radius: 14px !important;
                border: none !important;
                font-size: 16px !important;
            }

            /* =========================
            BOTTOM BAR
            ========================= */

            .stBottom,
            [data-testid="stBottom"],
            [data-testid="stBottom"] > div {
                background-color: #D1D5DB !important;
                border-top: 1px solid #E5E7EB !important;
            }

                        
            /* =========================
            SOURCE BOX
            ========================= */

            .source-box {
                background-color: #EFF6FF;
                border-left: 4px solid #1565C0;
                padding: 14px;
                border-radius: 12px;
                margin-top: 10px;
                margin-bottom: 10px;
                color: #111827;
            }

            /* =========================
            METRICS CARD
            ========================= */

            .metric-card {
                background: #FFFFFF;
                padding: 16px;
                border-radius: 14px;
                border: 1px solid #E5E7EB;
                text-align: center;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
                color: #111827;
            }

            /* =========================
            SCROLLBAR
            ========================= */

            ::-webkit-scrollbar {
                width: 8px;
            }

            ::-webkit-scrollbar-track {
                background: #E5E7EB;
                border-radius: 10px;
            }

            ::-webkit-scrollbar-thumb {
                background: #93C5FD;
                border-radius: 10px;
            }

            ::-webkit-scrollbar-thumb:hover {
                background: #60A5FA;
            }

            /* =========================
            ANIMATION
            ========================= */

            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(5px); }
                to   { opacity: 1; transform: translateY(0px); }
            }

            </style>
            """, unsafe_allow_html=True)
# =========================

# SIDEBAR

# =========================

with st.sidebar:

    st.title("⚙️ Legal AI")

    st.markdown("---")

    st.markdown("### 🧠 Các câu hỏi thường gặp")

    faq_questions = [
        "Thời gian thử việc tối đa là bao lâu?",
        "Người lao động được nghỉ bao nhiêu ngày phép năm?",
        "Bảo hiểm xã hội bắt buộc áp dụng đối với những đối tượng nào?",
        "Quyền lợi khi nghỉ việc?",
        "Người lao động nữ được nghỉ thai sản bao lâu?",
        "Quy định về làm thêm giờ?"
    ]

    for q in faq_questions:

        if st.button(q,use_container_width=True):
            st.session_state["faq_query"] = q

    st.markdown("---")

    st.markdown("""
                ### 📚 Các lĩnh vực

                - Luật Lao động
                - Bảo hiểm xã hội
                - Thuế TNCN
                """)


# =========================

# HEADER

# =========================

st.markdown("""

        <div class="main-title">
        ⚖️ Legal AI Assistant
        </div>

        <div class="subtitle">
        Hệ thống hỏi đáp pháp luật Việt Nam sử dụng RAG + LLM
        </div>
        """, unsafe_allow_html=True)

# =========================

# SESSION STATE

# =========================

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

# =========================

# USER INPUT

# =========================

query = st.chat_input("Nhập câu hỏi pháp lý của bạn...")
if "faq_query" in st.session_state:

    query = st.session_state["faq_query"]

    del st.session_state["faq_query"]

# =========================

# HANDLE QUERY

# =========================

if query:

    st.session_state.messages.append({
        "role": "user",
        "content": query
    })

    with st.chat_message("user"):
        st.markdown(query)

    with st.spinner("🤖 Đang phân tích luật..."):

        try:

            response = requests.post(
                API_URL,
                json={
                    "question": query
                },
                timeout=60
            )

            data = response.json()

            answer = data.get(
                "answer",
                "Không có câu trả lời."
            )
            source = data.get(
                "source",
                "unknown"
            )

        except Exception as e:

            answer = f"❌ Lỗi kết nối API: {e}"

    with st.chat_message("assistant"):

        st.markdown(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
    })