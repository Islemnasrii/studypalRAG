import streamlit as st

CUSTOM_CSS = """
<style>
/* ---------- Google Fonts ---------- */
@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&family=Poppins:wght@400;500;600;700&display=swap');

:root {
    --pink-light: #FFF0F5;
    --pink-main: #FFB6C1;
    --pink-deep: #FF69B4;
    --lavender: #E6E6FA;
    --lavender-deep: #D8B4FE;
    --peach: #FFDAB9;
    --mint: #E0F2F1;
    --ink: #4A3B4C;
    --muted: #8E7C91;
    --bg-main: #FDFBF7; /* Very soft warm white */
}

/* ---------- Global Reset ---------- */
html, body, [class*="css"] {
    font-family: 'Quicksand', sans-serif !important;
    color: var(--ink) !important;
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Poppins', sans-serif !important;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 6rem;
}

/* Smooth fade-in */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Bouncy hover effect */
@keyframes bounceHover {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-4px); }
}

/* ---------- Sidebar (Dreamy Pastel) ---------- */
[data-testid="stSidebar"] {
    width: 300px !important;
    min-width: 300px !important;
    background: linear-gradient(180deg, #FFF5F8 0%, #F3E8FF 100%) !important;
    border-right: 2px solid #FFE4E1;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }

[data-testid="stSidebar"] .stMarkdown, 
[data-testid="stSidebar"] .stTextInput label,
[data-testid="stSidebar"] .stSelectbox label {
    color: var(--ink) !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] input {
    border-radius: 16px !important;
    border: 2px solid #FFD1DC !important;
    padding: 10px 14px !important;
    font-size: 14px !important;
    background: #FFFFFF !important;
    color: var(--ink) !important;
    transition: all 0.3s ease;
}
[data-testid="stSidebar"] input:focus {
    border-color: var(--pink-deep) !important;
    box-shadow: 0 0 0 4px rgba(255, 105, 180, 0.15) !important;
}

/* Sidebar Buttons */
[data-testid="stSidebar"] .stButton button {
    background: #FFFFFF !important;
    border: 2px solid #E6E6FA !important;
    color: var(--ink) !important;
    border-radius: 16px !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 6px rgba(255, 182, 193, 0.1);
}
[data-testid="stSidebar"] .stButton button:hover {
    background: var(--pink-light) !important;
    border-color: var(--pink-main) !important;
    transform: translateX(4px);
    box-shadow: 0 6px 12px rgba(255, 105, 180, 0.2);
}

/* ---------- Hero Section ---------- */
.hero-wrap { 
    text-align: center; 
    padding: 10vh 0 5vh 0; 
    animation: fadeIn 0.8s ease-out;
}
.hero-title {
    font-size: 3.5rem;
    font-weight: 700;
    font-family: 'Poppins', sans-serif !important;
    background: linear-gradient(135deg, #FF69B4 0%, #D8B4FE 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 1rem;
    letter-spacing: -0.02em;
    line-height: 1.1;
    filter: drop-shadow(0px 4px 10px rgba(255, 105, 180, 0.2));
}
.hero-sub { 
    font-size: 1.2rem; 
    color: var(--muted); 
    margin-bottom: 2rem; 
    font-weight: 500;
}


/* ---------- Custom Chat Layout ---------- */
.chat-row {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    margin-bottom: 24px;
    margin-top: 12px; /* Adds breathing room at the top so it doesn't get clipped */
    width: 100%;
    overflow: visible !important; /* Prevents Streamlit from cutting off the top */
    animation: fadeIn 0.4s ease-out;
}

/* Alignment */
.chat-row.row-left {
    flex-direction: row; /* Assistant left */
}
.chat-row.row-right {
    flex-direction: row-reverse; /* User right */
}

/* Avatars */
.avatar {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    flex-shrink: 0;
    background: #FFFFFF;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    margin-top: 4px; /* Aligns avatar with the first line of text */
}

/* Base Bubble Styles */
.user-bubble, .assistant-bubble {
    padding: 12px 20px;
    border-radius: 20px;
    font-size: 15px;
    line-height: 1.6;
    max-width: 80%;
    word-wrap: break-word;
    box-shadow: 0 4px 12px rgba(0,0,0,0.03);
}

/* USER BUBBLE (Readable Text + Pink Gradient) */
.user-bubble {
    background: linear-gradient(135deg, #FFB6C1 0%, #FFDAB9 100%);
    color: #4A152B !important; /* Darker plum for high contrast and readability */
    border-top-right-radius: 4px;
    font-weight: 500;
}

/* Make sure any markdown inside the user bubble inherits the dark text */
.user-bubble p, .user-bubble span, .user-bubble div {
    color: #4A152B !important;
}

/* ASSISTANT BUBBLE (White/Lavender) */
.assistant-bubble {
    background: linear-gradient(135deg, #FFFFFF 0%, #F8F6FC 100%);
    border: 1px solid #E6E6FA;
    color: var(--ink);
    border-top-left-radius: 4px;
}

/* Streaming Cursor */
@keyframes blink {
    0%, 100% { opacity: 1; }
    50% { opacity: 0; }
}
.streaming-cursor {
    display: inline-block;
    width: 6px;
    height: 16px;
    background-color: var(--pink-deep);
    margin-left: 4px;
    vertical-align: middle;
    animation: blink 1s step-end infinite;
    border-radius: 2px;
}
/* ---------- Chat Input (Glowing Pill) ---------- */
[data-testid="stChatInput"] {
    max-width: 800px;
    margin: 0 auto;
    padding-bottom: 2rem;
}
[data-testid="stChatInput"] > div {
    border-radius: 32px !important;
    background: #FFFFFF !important;
    border: 2px solid #F3E8FF !important;
    box-shadow: 0 8px 25px rgba(216, 180, 254, 0.2) !important;
    transition: all 0.3s ease !important;
    padding: 6px 12px !important;
}
[data-testid="stChatInput"] > div:focus-within {
    border-color: var(--pink-main) !important;
    box-shadow: 0 8px 25px rgba(255, 182, 193, 0.3) !important;
}
[data-testid="stChatInput"] textarea {
    font-size: 15px !important;
    color: var(--ink) !important;
    font-family: 'Quicksand', sans-serif !important;
}
[data-testid="stChatInput"] textarea::placeholder {
    color: #B8A6BB !important;
}

/* Send Button (Pulsing Gradient) */
[data-testid="stChatInputSubmitButton"] {
    background: linear-gradient(135deg, #FFB6C1, #D8B4FE) !important;
    border-radius: 50% !important;
    width: 42px !important;
    height: 42px !important;
    color: white !important;
    border: none !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 12px rgba(216, 180, 254, 0.5) !important;
}
[data-testid="stChatInputSubmitButton"]:hover {
    transform: scale(1.05) rotate(-10deg);
    box-shadow: 0 6px 20px rgba(255, 182, 193, 0.6) !important;
}

/* File Upload Button */
[data-testid="stChatInputFileUploadButton"] {
    background: #FFF0F5 !important;
    border-radius: 50% !important;
    color: var(--pink-deep) !important;
    transition: all 0.3s ease !important;
}
[data-testid="stChatInputFileUploadButton"]:hover {
    background: #FFE4E1 !important;
    transform: scale(1.05);
}

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar { width: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #FFD1DC; border-radius: 4px; }
::-webkit-scrollbar-thumb:hover { background: #FFB6C1; }

</style>
"""

def inject_custom_css() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)