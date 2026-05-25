import streamlit as st
import os, json, base64, io, re
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from PIL import Image

try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

#  PAGE CONFIG 
st.set_page_config(page_title="Generative UI", layout="wide", page_icon="✦")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── ROOT VARIABLES ── */
    :root {
        --bg:         #ffffff;
        --bg2:        #f8f9fc;
        --bg3:        #f1f3f9;
        --surface:    #ffffff;
        --border:     #e8eaf0;
        --border2:    #d0d4e0;
        --accent:     #5b5ef4;
        --accent-lt:  #eeeeff;
        --accent2:    #f4525b;
        --accent3:    #10b981;
        --text:       #0f1117;
        --text2:      #4a5068;
        --muted:      #9299b0;
        --radius:     12px;
        --shadow:     0 1px 3px rgba(0,0,0,0.06), 0 4px 16px rgba(0,0,0,0.04);
        --shadow-md:  0 4px 12px rgba(91,94,244,0.12), 0 1px 3px rgba(0,0,0,0.06);
    }

    /* ── GLOBAL ── */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif !important;
        background-color: #ffffff !important;
        color: var(--text) !important;
    }

    /* ── PURE WHITE BACKGROUND ── */
    .stApp {
        background-image: none !important;
        background-color: #ffffff !important;
    }

    /* Remove any grey tint from the main block */
    .main, section.main, [data-testid="stAppViewContainer"],
    [data-testid="stAppViewBlockContainer"] {
        background-color: #ffffff !important;
    }

    /* ── CONTAINER ── */
    .main .block-container {
        max-width: 1120px;
        margin: 0 auto;
        padding: 2rem 2rem 4rem;
    }

    /* ── HERO ── */
    .hero {
        text-align: center;
        padding: 2.5rem 0 2.5rem;
    }
    .hero-title {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.6rem;
        margin-bottom: 0.7rem;
    }
    .hero-sparkle {
        font-size: 2.6rem;
        line-height: 1;
    }
    .hero-text {
        font-family: 'Outfit', sans-serif;
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: var(--text);
        line-height: 1.1;
    }
    .hero-sub {
        color: var(--text2);
        font-size: 1rem;
        font-weight: 400;
        margin: 0 auto 1.2rem;
        max-width: 520px;
        line-height: 1.6;
        text-align: center;
    }

    /* ── PANEL LABEL (standalone, not wrapping widgets) ── */
    .panel-label {
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: #5b5ef4;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }

    /* ── COLUMN PANEL CARDS ── */
    /* Style the column containers themselves as cards */
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div:first-child {
        background: #ffffff !important;
        border: 1.5px solid #e2e5f0 !important;
        border-radius: 18px !important;
        padding: 1.6rem 1.8rem 1.8rem !important;
        box-shadow: 0 2px 8px rgba(91,94,244,0.06), 0 1px 3px rgba(0,0,0,0.04) !important;
        transition: box-shadow 0.25s, border-color 0.25s, transform 0.2s !important;
        position: relative !important;
    }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > div:first-child:hover {
        border-color: #b8bbf7 !important;
        box-shadow: 0 6px 24px rgba(91,94,244,0.13), 0 1px 4px rgba(0,0,0,0.05) !important;
        transform: translateY(-2px) !important;
    }

    /* Upload card — blue-tinted left accent border */
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child > div:first-child {
        border-left: 4px solid #5b5ef4 !important;
        background: linear-gradient(135deg, #fafbff 0%, #ffffff 100%) !important;
    }

    /* Prompt card — purple-tinted left accent border */
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child > div:first-child {
        border-left: 4px solid #8b5cf6 !important;
        background: linear-gradient(135deg, #fdf9ff 0%, #ffffff 100%) !important;
    }

    /* ── FILE UPLOADER OVERRIDES ── */
    [data-testid="stFileUploader"] {
        background: transparent !important;
    }
    [data-testid="stFileUploader"] > label {
        display: none !important;       /* hide the auto-generated widget label */
    }
    [data-testid="stFileUploaderDropzone"] {
        background: var(--bg2) !important;
        border: 1.5px dashed var(--border2) !important;
        border-radius: 10px !important;
        transition: border-color 0.2s, background 0.2s !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: var(--accent) !important;
        background: var(--accent-lt) !important;
    }
    [data-testid="stFileUploaderDropzone"] * {
        color: var(--text2) !important;
        font-family: 'Outfit', sans-serif !important;
    }
    /* Hide Streamlit's own "Browse files" button text duplication */
    [data-testid="stFileUploaderDropzoneInstructions"] > div > span {
        display: none !important;
    }
    /* Inject clean single label via CSS */
    [data-testid="stFileUploaderDropzoneInstructions"] > div::before {
        content: 'Drop file here or click to browse';
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        color: var(--text2) !important;
        display: block;
        margin-bottom: 0.3rem;
    }
    [data-testid="stFileUploaderDropzoneInstructions"] > div > small {
        color: var(--muted) !important;
        font-size: 0.78rem !important;
    }

    /* ── TEXT AREA ── */
    .stTextArea textarea {
        background: var(--bg2) !important;
        border: 1.5px solid var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 0.95rem !important;
        font-weight: 400 !important;
        line-height: 1.6 !important;
        resize: none !important;
        transition: border-color 0.2s, box-shadow 0.2s !important;
    }
    .stTextArea textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px rgba(91,94,244,0.1) !important;
        background: var(--surface) !important;
    }
    .stTextArea textarea::placeholder {
        color: var(--muted) !important;
        font-weight: 400 !important;
    }
    /* Hide auto-generated textarea label */
    .stTextArea > label {
        display: none !important;
    }

    /* ── GENERATE BUTTON ── */
    .stButton > button {
        background: var(--accent) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 2rem !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.01em !important;
        width: 100% !important;
        box-shadow: 0 4px 14px rgba(91,94,244,0.35) !important;
        transition: all 0.2s !important;
    }
    .stButton > button:hover {
        background: #4a4de0 !important;
        box-shadow: 0 6px 20px rgba(91,94,244,0.45) !important;
        transform: translateY(-1px) !important;
        color: #ffffff !important;
    }
    .stButton > button:active {
        transform: translateY(0) !important;
        box-shadow: 0 2px 8px rgba(91,94,244,0.3) !important;
    }
    .stButton > button p,
    .stButton > button span,
    .stButton > button div {
        color: #ffffff !important;
        font-family: 'Outfit', sans-serif !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
    }

    /* ── OUTPUT SECTION ── */
    .output-header {
        display: flex;
        align-items: center;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .output-header-line {
        flex: 1;
        height: 1px;
        background: var(--border);
    }
    .output-header-label {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        background: var(--accent-lt);
        border: 1px solid rgba(91,94,244,0.2);
        color: var(--accent);
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 0.35rem 1rem;
        border-radius: 999px;
        white-space: nowrap;
    }

    /* ── METRICS ── */
    [data-testid="stMetric"] {
        background: var(--bg2) !important;
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        padding: 1.1rem 1.3rem !important;
        box-shadow: var(--shadow) !important;
    }
    [data-testid="stMetricLabel"] {
        color: var(--text2) !important;
        font-size: 0.78rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
    }
    [data-testid="stMetricValue"] {
        font-family: 'Outfit', sans-serif !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: var(--text) !important;
        letter-spacing: -0.02em !important;
    }

    /* ── HEADINGS IN OUTPUT ── */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        font-family: 'Outfit', sans-serif !important;
        color: var(--text) !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em !important;
    }
    .stMarkdown h1 { font-size: 1.8rem !important; }
    .stMarkdown h2 { font-size: 1.35rem !important; }
    .stMarkdown h3 { font-size: 1.1rem !important; }
    .stMarkdown p  { color: var(--text2) !important; line-height: 1.7 !important; }

    /* ── st.header / st.subheader ── */
    h2[data-testid], h3[data-testid] {
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        color: var(--text) !important;
    }

    /* ── DATAFRAME ── */
    [data-testid="stDataFrame"] {
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        overflow: hidden !important;
        box-shadow: var(--shadow) !important;
    }

    /* ── CODE BLOCKS ── */
    .stCode code, .stCode pre, pre code,
    .highlight, .highlight span {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.84rem !important;
        color: #1e1e2e !important;
        background-color: #f5f5ff !important;
    }
    .stCode > div {
        background-color: #f5f5ff !important;
        border: 1px solid #e0e0f5 !important;
        border-radius: 10px !important;
    }
    .highlight .kn, .highlight .k  { color: #5b5ef4 !important; }
    .highlight .s, .highlight .s1, .highlight .s2 { color: #10b981 !important; }
    .highlight .mi, .highlight .mf { color: #f4525b !important; }
    .highlight .c, .highlight .c1  { color: #9299b0 !important; }
    .highlight .nf { color: #7c3aed !important; }
    .highlight .nn, .highlight .n  { color: #0369a1 !important; }

    /* ── ALERT / INFO BOXES ── */
    [data-testid="stAlert"] {
        border-radius: 10px !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* ── EXPANDER ── */
    [data-testid="stExpander"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        box-shadow: var(--shadow) !important;
    }
    [data-testid="stExpander"] summary {
        color: var(--text2) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 500 !important;
    }

    /* ── TABS ── */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg3) !important;
        border-radius: 10px !important;
        padding: 0.3rem !important;
        gap: 0.15rem !important;
        border: 1px solid var(--border) !important;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border-radius: 8px !important;
        color: var(--text2) !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        padding: 0.4rem 1.1rem !important;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background: var(--surface) !important;
        color: var(--accent) !important;
        box-shadow: var(--shadow) !important;
    }

    /* ── SELECTBOX / MULTISELECT ── */
    .stSelectbox > div > div,
    .stMultiSelect > div > div {
        background: var(--bg2) !important;
        border-color: var(--border) !important;
        border-radius: 8px !important;
        color: var(--text) !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* ── SIDEBAR ── */
    [data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border) !important;
    }
    [data-testid="stSidebar"] * {
        font-family: 'Outfit', sans-serif !important;
        color: var(--text) !important;
    }

    /* ── SLIDER ── */
    .stSlider [data-baseweb="slider"] { padding: 0.5rem 0; }

    /* ── CAPTION ── */
    .stCaption, [data-testid="stCaptionContainer"] {
        color: var(--muted) !important;
        font-size: 0.8rem !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* ── DIVIDER ── */
    hr { border-color: var(--border) !important; }

    /* ── SCROLLBAR ── */
    ::-webkit-scrollbar { width: 5px; height: 5px; }
    ::-webkit-scrollbar-track { background: var(--bg2); }
    ::-webkit-scrollbar-thumb { background: var(--border2); border-radius: 999px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--accent); }

    /* ── FEATURE PILLS ── */
    .feature-pills {
        display: flex;
        gap: 0.5rem;
        justify-content: center;
        flex-wrap: wrap;
        margin-top: 1.2rem;
    }
    .pill {
        background: var(--surface);
        border: 1px solid var(--border);
        color: var(--text2);
        font-size: 0.75rem;
        font-weight: 500;
        padding: 0.3rem 0.8rem;
        border-radius: 999px;
        box-shadow: var(--shadow);
    }

    /* ── ANIMATIONS ── */
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(10px); }
        to   { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)


#  SYSTEM PROMPT
SYSTEM_PROMPT = """
You are a UI architect. Analyze the user's input and return a JSON layout specification ONLY.
Never return plain text — always return valid JSON.

Return a JSON object with:
- "layout_style": one of "default" | "tabs" | "sidebar_filters" | "cards_grid"
- "tabs": (only when layout_style is "tabs") array of {"label":"...", "layout":[...]}
- "sidebar": (only when layout_style is "sidebar_filters") array of filter widgets
- "layout": array of widget objects (used for "default" and "cards_grid")

Allowed widget types:

DISPLAY:
1.  {"type":"header",       "text":"...", "level":1|2|3}
2.  {"type":"text",         "content":"..."}
3.  {"type":"markdown",     "content":"..."}
4.  {"type":"metric",       "label":"...", "value":"...", "delta":"..."(opt)}
5.  {"type":"metrics_row",  "metrics":[{"label":"...","value":"...","delta":"..."(opt)},...]}
6.  {"type":"bar_chart",    "title":"...", "data":{"Col1":[...],"Col2":[...]}}
7.  {"type":"line_chart",   "title":"...", "data":{"Col1":[...],"Col2":[...]}}
8.  {"type":"pie_chart",    "title":"...", "labels":["a","b",...], "values":[1,2,...]}
9.  {"type":"scatter_plot", "title":"...", "x":[1,2,...], "y":[1,2,...], "labels":["a","b",...](opt)}
10. {"type":"dataframe",    "title":"...", "data":{"Col1":[...],"Col2":[...]}}
11. {"type":"code",         "language":"python|js|json|bash", "content":"..."}
12. {"type":"info_box",     "style":"info|success|warning|error", "content":"..."}
13. {"type":"json_viewer",  "title":"...", "data":{...}}
14. {"type":"image_info",   "caption":"...", "details":["...",...]}
15. {"type":"html_viewer",  "title":"...", "content":"<html>...</html>", "height":500}
    Use this to render a fully styled HTML page of the uploaded code file with:
    - syntax-highlighted code using <pre><code> tags styled with CSS
    - section headings for each function/class
    - a clean readable layout with proper fonts and colors

INTERACTIVE:
15. {"type":"slider",       "label":"...", "min":0, "max":100, "default":50, "key":"..."}
16. {"type":"selectbox",    "label":"...", "options":["a","b",...], "key":"..."}
17. {"type":"multiselect",  "label":"...", "options":["a","b",...], "default":["a"], "key":"..."}
18. {"type":"date_range",   "label":"...", "key":"..."}
19. {"type":"toggle",       "label":"...", "default":true|false, "key":"..."}

LAYOUT:
20. {"type":"two_columns",  "left":[...widgets...], "right":[...widgets...]}
21. {"type":"divider"}
22. {"type":"spacer"}

Layout style rules:

- CSV/Excel → ALWAYS "tabs" layout:
    Tab 1 "📋 Overview":       metrics_row (row count, col count, numeric cols) + info_box summary
    Tab 2 "📊 Charts":         bar_chart + line_chart + pie_chart (use real column names/values)
    Tab 3 "🔍 Data Explorer":  multiselect (filter categorical cols) + dataframe
    Tab 4 "📝 Raw Data":       dataframe (all rows, all columns)

- Code files → ALWAYS "tabs" layout:
    Tab 1 "📄 Source Code":    header + code (FULL source, never truncate a single line)
    Tab 2 "🌐 HTML View":      html_viewer (self-contained styled HTML with syntax highlighting, function index, line numbers)
    Tab 3 "🔎 Explanation":    markdown (detailed breakdown: purpose, inputs, outputs, logic flow)
    Tab 4 "📊 Structure":      two_columns — left: markdown list of all functions/classes with one-line descriptions, right: info_box with stats (line count, function count, imports)

- JSON/YAML → ALWAYS "tabs" layout:
    Tab 1 "🗂 Viewer":         json_viewer (full data)
    Tab 2 "📊 Analysis":       metrics_row (key count, depth, array sizes) + markdown summary
    Tab 3 "✏️ Raw":            code (raw text, language json)

- Text/Markdown → ALWAYS "tabs" layout:
    Tab 1 "📖 Content":        header + markdown (full content)
    Tab 2 "📊 Insights":       metrics_row (word count, line count, reading time) + info_box

- Images → "default": image_info + markdown analysis

- Plain text prompt for dashboard → "tabs" with 3-4 meaningful tabs (Overview, Charts, Details, Settings)
- Plain text prompt for a form/tool → "default" with interactive widgets

CRITICAL RULES:
1. For ANY file upload → ALWAYS use "tabs" layout_style. Never use "default" or "sidebar_filters" for files.
2. Charts, graphs, metrics, and analysis ALWAYS go in their own dedicated tab — never on the same tab as raw file content.
3. Every tab must have at least 2 widgets.
4. Use real column names and actual data values from the uploaded file — never invent placeholder data.

Strict output rules:
- Return ONLY raw JSON — no markdown fences, no prose
- All "content" fields are plain strings
- Max 20 data points per chart
- Use real column names and values from data when available
- Interactive widget "key" must be unique snake_case strings
- For html_viewer: the "content" field must be a complete self-contained HTML string starting with "<html>" or "<!DOCTYPE". NEVER put HTML strings into text or markdown widgets — they will render as raw tag text.
- NEVER place a text or markdown widget immediately after an html_viewer on the same tab that contains raw HTML in its content field. Use info_box for plain-text notes about the HTML view instead.
"""


#  FILE READER
def read_file_content(uploaded_file):
    name = uploaded_file.name
    ext  = name.split(".")[-1].lower()
    raw  = uploaded_file.read()

    if ext == "csv":
        df          = pd.read_csv(io.BytesIO(raw))
        preview     = df.head(20).to_csv(index=False)
        dtypes_str  = {col: str(dtype) for col, dtype in df.dtypes.items()}
        num_cols    = df.select_dtypes(include="number")
        cat_cols    = df.select_dtypes(include="object").columns.tolist()
        num_summary = num_cols.describe().to_string() if not num_cols.empty else "No numeric columns"
        summary = (
            f"CSV FILE: {name}\nShape: {df.shape[0]} rows x {df.shape[1]} cols\n"
            f"Columns: {list(df.columns)}\nCategorical columns: {cat_cols}\n"
            f"Dtypes: {dtypes_str}\nNumeric Summary:\n{num_summary}\n"
            f"Preview (first 20 rows):\n{preview}"
        )
        return summary, raw, "csv", df

    elif ext in ["xlsx", "xls"]:
        df          = pd.read_excel(io.BytesIO(raw))
        preview     = df.head(20).to_csv(index=False)
        dtypes_str  = {col: str(dtype) for col, dtype in df.dtypes.items()}
        num_cols    = df.select_dtypes(include="number")
        cat_cols    = df.select_dtypes(include="object").columns.tolist()
        num_summary = num_cols.describe().to_string() if not num_cols.empty else "No numeric columns"
        summary = (
            f"EXCEL FILE: {name}\nShape: {df.shape[0]} rows x {df.shape[1]} cols\n"
            f"Columns: {list(df.columns)}\nCategorical columns: {cat_cols}\n"
            f"Dtypes: {dtypes_str}\nNumeric Summary:\n{num_summary}\n"
            f"Preview (first 20 rows):\n{preview}"
        )
        return summary, raw, "csv", df

    elif ext in ["py","js","ts","html","css","java","cpp","c","go","rb","rs"]:
        text = raw.decode("utf-8", errors="ignore")
        return f"CODE FILE ({ext.upper()}): {name}\n\n{text}", raw, "code", None

    elif ext == "json":
        text = raw.decode("utf-8", errors="ignore")
        return f"JSON FILE: {name}\n\n{text[:3000]}", raw, "json", None

    elif ext in ["txt", "md"]:
        text = raw.decode("utf-8", errors="ignore")
        return f"TEXT FILE: {name}\n\n{text[:3000]}", raw, "text", None

    elif ext in ["png", "jpg", "jpeg"]:
        b64 = base64.b64encode(raw).decode()
        return None, raw, "image", b64

    else:
        text = raw.decode("utf-8", errors="ignore")
        return f"FILE: {name}\n\n{text[:2000]}", raw, "unknown", None


#  LLM CALL 
def call_llm_streaming(user_message, image_b64=None):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if image_b64:
        messages.append({
            "role": "user",
            "content": [
                {"type": "text",      "text": "Analyze this image and return the UI layout JSON."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
            ]
        })
    else:
        messages.append({"role": "user", "content": user_message})

    progress    = st.progress(0, text="Designing your interface…")
    collected   = ""
    chunk_count = 0

    try:
        # Use response_format for non-vision requests to guarantee valid JSON output
        create_kwargs = dict(
            model="gpt-5.4-mini",
            messages=messages,
            max_completion_tokens=8000,   
            temperature=0.3,
            stream=True,
        )
        if not image_b64:
            create_kwargs["response_format"] = {"type": "json_object"}

        stream = client.chat.completions.create(**create_kwargs)

        for chunk in stream:
            delta = chunk.choices[0].delta.content or ""
            if delta:
                collected   += delta
                chunk_count += 1
                prog = min(90, chunk_count * 2)
                progress.progress(prog, text=f"Building layout… ({len(collected)} chars)")

    except Exception as e:
        progress.empty()
        st.error(f"API error: {e}")
        return None

    progress.progress(100, text="Done!")
    progress.empty()

    raw_text = collected.strip()

    # ── Parse attempts 
    # 1. Direct parse
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        pass

    # 2. Strip markdown fences
    fence = re.search(r"```(?:json)?\s*([\s\S]+?)```", raw_text)
    if fence:
        try:
            return json.loads(fence.group(1).strip())
        except Exception:
            pass

    # 3. Extract first {...} block
    obj = re.search(r"\{[\s\S]+\}", raw_text)
    if obj:
        try:
            return json.loads(obj.group(0))
        except Exception:
            pass

    # 4. Attempt to auto-repair truncated JSON by closing open brackets
    try:
        repaired = _repair_truncated_json(raw_text)
        if repaired:
            return json.loads(repaired)
    except Exception:
        pass

    st.error("Could not parse JSON from LLM output. The response may have been cut off.")
    with st.expander("🔍 Raw LLM output (for debugging)", expanded=False):
        st.code(raw_text, language="json")
    return None


def _repair_truncated_json(text: str) -> str | None:
    """Best-effort repair of truncated JSON by balancing brackets."""
    # Find the start of the JSON object
    start = text.find("{")
    if start == -1:
        return None
    text = text[start:]

    # Remove any trailing partial key/value (cut at last complete value boundary)
    # by stripping to the last clean comma or closing bracket
    text = re.sub(r',\s*"[^"]*$', '', text)   # trailing incomplete key
    text = re.sub(r',\s*$', '', text)           # trailing comma

    # Count open brackets and close them
    opens = text.count("{") - text.count("}")
    arr_opens = text.count("[") - text.count("]")

    text += "]" * max(arr_opens, 0)
    text += "}" * max(opens, 0)

    try:
        json.loads(text)
        return text
    except Exception:
        return None


# ── WIDGET RENDERERS ──────────────────────────────────────────────────────────
def _render_header(w, df, state):
    level = w.get("level", 2)
    {1: st.title, 2: st.header, 3: st.subheader}.get(level, st.subheader)(w.get("text",""))

def _is_raw_html(text: str) -> bool:
    """Return True if text looks like raw HTML that escaped into a text/markdown widget."""
    t = text.strip()
    return bool(t.startswith("<") and "</" in t and len(t) > 20)

def _render_text(w, df, state):
    content = w.get("content", "")
    if _is_raw_html(content):
        return   # silently suppress — the html_viewer widget owns this content
    st.write(content)

def _render_markdown(w, df, state):
    content = w.get("content", "")
    if _is_raw_html(content):
        return   # silently suppress — the html_viewer widget owns this content
    st.markdown(content)

def _render_metric(w, df, state):
    st.metric(label=w.get("label",""), value=w.get("value",""), delta=w.get("delta"))

def _render_metrics_row(w, df, state):
    metrics = w.get("metrics", [])
    if metrics:
        cols = st.columns(len(metrics))
        for col, m in zip(cols, metrics):
            col.metric(label=m.get("label",""), value=m.get("value",""), delta=m.get("delta"))

def _get_chart_df(w, df):
    data = w.get("data", {})
    if df is not None:
        try:
            cdf      = df.head(20)
            num_cols = cdf.select_dtypes(include="number").columns.tolist()
            if num_cols:
                return cdf.set_index(cdf.columns[0])[num_cols[:4]]
        except Exception:
            pass
    return pd.DataFrame(data) if data else None

def _render_bar_chart(w, df, state):
    st.subheader(w.get("title",""))
    cdf = _get_chart_df(w, df)
    if cdf is not None: st.bar_chart(cdf)

def _render_line_chart(w, df, state):
    st.subheader(w.get("title",""))
    cdf = _get_chart_df(w, df)
    if cdf is not None: st.line_chart(cdf)

def _render_pie_chart(w, df, state):
    if not PLOTLY_AVAILABLE:
        st.warning("Plotly not installed — run: pip install plotly")
        return
    labels = w.get("labels", [])
    values = w.get("values", [])
    if not labels or not values: return
    COLORS = ["#5b5ef4","#f4525b","#10b981","#f59e0b","#8b5cf6","#06b6d4","#ec4899"]
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=0.44,
        marker=dict(colors=COLORS[:len(labels)], line=dict(color="#fff", width=2)),
        textfont=dict(family="Outfit", size=13),
    ))
    fig.update_layout(
        title=dict(text=w.get("title",""), font=dict(family="Outfit", size=15, color="#0f1117"), x=0.01),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#4a5068", family="Outfit"),
        legend=dict(font=dict(color="#4a5068", family="Outfit"), bgcolor="rgba(0,0,0,0)"),
        margin=dict(t=50, b=20, l=20, r=20),
    )
    st.plotly_chart(fig, use_container_width=True)

def _render_scatter_plot(w, df, state):
    if not PLOTLY_AVAILABLE:
        st.warning("Plotly not installed — run: pip install plotly")
        return
    x = w.get("x", []); y = w.get("y", [])
    if not x or not y: return
    fig = go.Figure(go.Scatter(
        x=x, y=y, mode="markers",
        text=w.get("labels") or None,
        marker=dict(color="#5b5ef4", size=10, opacity=0.75,
                    line=dict(color="#ffffff", width=1.5)),
    ))
    fig.update_layout(
        title=dict(text=w.get("title",""), font=dict(family="Outfit", size=15, color="#0f1117"), x=0.01),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#f8f9fc",
        font=dict(color="#4a5068", family="Outfit"),
        xaxis=dict(gridcolor="#e8eaf0", color="#9299b0", linecolor="#e8eaf0"),
        yaxis=dict(gridcolor="#e8eaf0", color="#9299b0", linecolor="#e8eaf0"),
        margin=dict(t=50, b=40, l=40, r=20),
    )
    st.plotly_chart(fig, use_container_width=True)

def _render_dataframe(w, df, state):
    st.subheader(w.get("title",""))
    if df is not None:
        st.dataframe(df, use_container_width=True)
    else:
        data = w.get("data", {})
        if data: st.dataframe(pd.DataFrame(data), use_container_width=True)

def _render_code(w, df, state):
    st.code(w.get("content",""), language=w.get("language","python"))

def _render_info_box(w, df, state):
    content = w.get("content","")
    {"success": st.success, "warning": st.warning, "error": st.error}.get(
        w.get("style","info"), st.info)(content)

def _render_json_viewer(w, df, state):
    st.subheader(w.get("title","JSON"))
    st.json(w.get("data", {}))

def _render_image_info(w, df, state):
    if w.get("caption"): st.caption(w["caption"])
    for d in w.get("details",[]): st.markdown(f"- {d}")

def _render_html_viewer(w, df, state):
    """Render raw HTML content inside a scrollable iframe."""
    import streamlit.components.v1 as components
    html_content = w.get("content", "")
    # LLM sometimes wraps HTML in a dict {"html": "..."}
    if isinstance(html_content, dict):
        html_content = html_content.get("html", str(html_content))
    # Guard: if content is not actual HTML, don't render garbage
    if not html_content.strip().startswith("<"):
        st.caption("⚠️ HTML content unavailable — model returned plain text.")
        return
    if w.get("title"):
        st.subheader(w["title"])
    components.html(html_content, height=w.get("height", 560), scrolling=True)

def _render_slider(w, df, state):
    key = w.get("key","slider")
    val = st.slider(w.get("label",""), min_value=w.get("min",0),
                    max_value=w.get("max",100), value=w.get("default",0), key=f"gen_{key}")
    state[key] = val

def _render_selectbox(w, df, state):
    key     = w.get("key","select")
    options = w.get("options",[])
    label   = w.get("label","")
    if df is not None and label in df.columns:
        options = ["All"] + sorted(df[label].dropna().unique().tolist())
    state[key] = st.selectbox(label, options, key=f"gen_{key}")

def _render_multiselect(w, df, state):
    key     = w.get("key","multi")
    label   = w.get("label","")
    options = w.get("options",[])
    default = w.get("default", options[:1] if options else [])
    if df is not None and label in df.columns:
        options = sorted(df[label].dropna().unique().tolist())
        default = options
    state[key] = st.multiselect(label, options, default=default, key=f"gen_{key}")

def _render_toggle(w, df, state):
    key = w.get("key","toggle")
    state[key] = st.toggle(w.get("label",""), value=w.get("default",True), key=f"gen_{key}")

def _render_date_range(w, df, state):
    key = w.get("key","daterange")
    st.caption(w.get("label","Date Range"))
    c1, c2 = st.columns(2)
    d1 = c1.date_input("From", key=f"gen_{key}_from")
    d2 = c2.date_input("To",   key=f"gen_{key}_to")
    state[key] = (d1, d2)

def _render_two_columns(w, df, state):
    c1, c2 = st.columns(2)
    with c1:
        for sub in w.get("left",[]): render_widget(sub, df, state)
    with c2:
        for sub in w.get("right",[]): render_widget(sub, df, state)

def _render_divider(w, df, state): st.divider()
def _render_spacer(w, df, state):  st.markdown("<br>", unsafe_allow_html=True)
def _render_unknown(w, df, state): st.warning(f"Unknown widget: `{w.get('type','?')}`")

# ── REGISTRY ──────────────────────────────────────────────────────────────────
WIDGET_REGISTRY = {
    "header": _render_header, "text": _render_text, "markdown": _render_markdown,
    "metric": _render_metric, "metrics_row": _render_metrics_row,
    "bar_chart": _render_bar_chart, "line_chart": _render_line_chart,
    "pie_chart": _render_pie_chart, "scatter_plot": _render_scatter_plot,
    "dataframe": _render_dataframe, "code": _render_code,
    "info_box": _render_info_box, "json_viewer": _render_json_viewer,
    "image_info": _render_image_info, "html_viewer": _render_html_viewer,
    "slider": _render_slider,
    "selectbox": _render_selectbox, "multiselect": _render_multiselect,
    "toggle": _render_toggle, "date_range": _render_date_range,
    "two_columns": _render_two_columns, "divider": _render_divider,
    "spacer": _render_spacer,
}

def render_widget(w, df, state):
    WIDGET_REGISTRY.get(w.get("type",""), _render_unknown)(w, df, state)


# ── LAYOUT ENGINE ─────────────────────────────────────────────────────────────
def render_layout(layout_json, df=None):
    if not layout_json:
        st.error("Invalid layout received.")
        return

    state        = {}
    layout_style = layout_json.get("layout_style", "default")

    st.markdown("""
    <div class="output-header">
        <div class="output-header-line"></div>
        <div class="output-header-label">✦ Generated Interface</div>
        <div class="output-header-line"></div>
    </div>
    """, unsafe_allow_html=True)

    if layout_style == "tabs" and "tabs" in layout_json:
        tab_specs = layout_json["tabs"]
        tabs      = st.tabs([t.get("label", f"Tab {i+1}") for i, t in enumerate(tab_specs)])
        for tab_ui, tab_spec in zip(tabs, tab_specs):
            with tab_ui:
                for w in tab_spec.get("layout", []):
                    render_widget(w, df, state)

    elif layout_style == "sidebar_filters":
        sidebar_widgets = layout_json.get("sidebar", [])
        main_widgets    = layout_json.get("layout", [])
        if sidebar_widgets:
            with st.sidebar:
                st.markdown("""
                <div style='font-family:Outfit,sans-serif;font-size:0.72rem;font-weight:700;
                letter-spacing:0.1em;text-transform:uppercase;color:#9299b0;
                margin-bottom:1rem;padding-top:0.5rem;'>✦ Filters</div>
                """, unsafe_allow_html=True)
                for w in sidebar_widgets:
                    render_widget(w, df, state)
        for w in main_widgets:
            render_widget(w, df, state)

    elif layout_style == "cards_grid":
        widgets = layout_json.get("layout", [])
        for i in range(0, len(widgets), 2):
            cols = st.columns(2)
            for j, col in enumerate(cols):
                if i + j < len(widgets):
                    with col:
                        render_widget(widgets[i+j], df, state)
    else:
        for w in layout_json.get("layout", []):
            render_widget(w, df, state)


# ── PAGE ──────────────────────────────────────────────────────────────────────

# Hero
st.markdown("""
<div class="hero">
    <div class="hero-title">
        <span class="hero-sparkle">✨</span>
        <span class="hero-text">Generative UI App</span>
    </div>
    <p class="hero-sub">Upload any file or type a prompt — the LLM designs the UI for you.</p>
    <div class="feature-pills">
        <span class="pill"> CSV &amp; Excel</span>
        <span class="pill"> Code files</span>
        <span class="pill"> Images</span>
        <span class="pill"> Text &amp; JSON</span>
        <span class="pill"> Text prompts</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── INPUT PANELS ─────────────────────────────────────────────────────────────
# KEY FIX: No <div class="panel"> wrappers around Streamlit widgets.
# The column containers are styled as cards via CSS targeting [data-testid="stColumn"].
# Labels are plain st.markdown calls (not inside wrapping divs).
# label_visibility="collapsed" on both widgets prevents any auto-generated label text.

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown(
        '<p class="panel-label">📂 &nbsp;Upload a file</p>',
        unsafe_allow_html=True
    )
    uploaded_file = st.file_uploader(
        "file_upload_widget",                  #
        type=["csv","xlsx","xls","py","js","ts","txt","json","png","jpg","jpeg","md"],
        label_visibility="collapsed"           
    )

with col2:
    st.markdown(
        '<p class="panel-label"> &nbsp;Or describe what you want</p>',
        unsafe_allow_html=True
    )
    user_prompt = st.text_area(
        "prompt_text_area",                    
        placeholder=(
            "e.g. Build a sales dashboard with filters and charts\n"
            "e.g. Create a BMI calculator with sliders\n"
            "e.g. Explain this code and show its structure"
        ),
        height=122,
        label_visibility="collapsed"           
    )

st.markdown("<br>", unsafe_allow_html=True)
generate = st.button("✦  Generate Interface", use_container_width=True)

if generate:
    if not uploaded_file and not user_prompt.strip():
        st.warning("Please upload a file or enter a prompt first.")
    else:
        df        = None
        image_b64 = None
        llm_input = user_prompt.strip()

        if uploaded_file:
            content, raw, ftype, extra = read_file_content(uploaded_file)
            if ftype == "image":
                image_b64 = extra
                img = Image.open(io.BytesIO(raw))
                st.image(img, caption=uploaded_file.name, use_container_width=True)
            else:
                df        = extra if ftype == "csv" else None
                llm_input = content
                if user_prompt.strip():
                    llm_input += f"\n\nUser instruction: {user_prompt.strip()}"

        layout_json = call_llm_streaming(llm_input, image_b64=image_b64)

        if layout_json:
            with st.expander(" View raw JSON spec", expanded=False):
                st.json(layout_json)
            render_layout(layout_json, df=df)