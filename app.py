import streamlit as st
import fitz  # PyMuPDF
import pdfplumber
import io
import re
from groq import Groq
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit

# --- 1. CORE AI SETUP (UNTOUCHED) ---
GROQ_API_KEY = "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"
client = Groq(api_key=GROQ_API_KEY)
MODEL_NAME = "llama-3.3-70b-versatile"

# --- 2. ELITE VISUAL REDESIGN (ENHANCED) ---
st.set_page_config(page_title="ProDoc Ultra | Hassan Raza", layout="wide", page_icon="💎")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;800&family=Fira+Code:wght@400;500&display=swap');
    
    /* Root Variables for Modern Theme */
    :root {
        --primary-gradient: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        --accent-glow: 0 0 25px rgba(99, 102, 241, 0.4);
        --glass-bg: rgba(22, 27, 34, 0.8);
        --card-border: 1px solid rgba(255, 255, 255, 0.1);
    }

    html, body, [class*="st-"] { 
        font-family: 'Plus Jakarta Sans', sans-serif; 
        background-color: #030712 !important;
        color: #e2e8f0;
    }

    /* Animations */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(99, 102, 241, 0.4); }
        70% { box-shadow: 0 0 0 15px rgba(99, 102, 241, 0); }
        100% { box-shadow: 0 0 0 0 rgba(99, 102, 241, 0); }
    }

    /* Elite Header Section */
    .hero-container {
        animation: fadeInUp 0.8s ease-out;
        background: radial-gradient(circle at top right, rgba(99, 102, 241, 0.15), transparent),
                    radial-gradient(circle at bottom left, rgba(168, 85, 247, 0.15), transparent);
        border-radius: 30px;
        padding: 60px 20px;
        text-align: center;
        border: var(--card-border);
        margin-bottom: 40px;
        backdrop-filter: blur(10px);
    }

    .main-title {
        font-size: 64px;
        font-weight: 800;
        background: linear-gradient(to right, #fff, #94a3b8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -3px;
        margin-bottom: 0px;
    }

    .signature-badge {
        display: inline-block;
        padding: 8px 20px;
        background: var(--primary-gradient);
        border-radius: 100px;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-top: 20px;
        animation: pulse 2s infinite;
    }

    /* Modern Tabs Styling */
    .stTabs [data-baseweb="tab-list"] { 
        gap: 24px; 
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background: #111827;
        border: var(--card-border);
        border-radius: 12px;
        color: #94a3b8;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .stTabs [aria-selected="true"] { 
        background: var(--primary-gradient) !important;
        color: white !important;
        transform: scale(1.05);
        box-shadow: var(--accent-glow);
    }

    /* Card Styling */
    .stat-card-pro {
        background: #111827;
        padding: 25px;
        border-radius: 20px;
        border: var(--card-border);
        text-align: center;
        transition: all 0.3s ease;
    }
    .stat-card-pro:hover {
        border-color: #6366f1;
        transform: translateY(-8px);
        background: #1e1b4b;
    }

    /* Text Area & Buttons */
    .stTextArea textarea {
        border-radius: 20px !important;
        border: 1px solid #334155 !important;
        background: #0f172a !important;
        font-family: 'Fira Code', monospace !important;
        padding: 20px !important;
        font-size: 15px !important;
    }

    .stButton>button {
        border-radius: 14px !important;
        background: var(--primary-gradient) !important;
        height: 55px !important;
        font-weight: 800 !important;
        letter-spacing: 1px !important;
        border: none !important;
        transition: 0.4s !important;
    }
    .stButton>button:hover {
        transform: scale(1.02) !important;
        box-shadow: var(--accent-glow) !important;
    }

    /* Sidebar Customization */
    [data-testid="stSidebar"] {
        background-color: #030712 !important;
        border-right: var(--card-border);
    }
    </style>
    """, unsafe_allow_html=True)

# --- 3. SESSION ENGINE (UNTOUCHED) ---
if 'master_text' not in st.session_state: st.session_state.master_text = ""
if 'file_vault' not in st.session_state: st.session_state.file_vault = {}
if 'image_vault' not in st.session_state: st.session_state.image_vault = []
if 'stats' not in st.session_state: st.session_state.stats = {"words": 0, "pages": 0, "files": 0}

# --- 4. ADVANCED UTILITIES (UNTOUCHED) ---
def hybrid_extract(file_bytes):
    text = ""
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            raw = page.extract_text(layout=True, x_tolerance=2, y_tolerance=2)
            if raw:
                raw = re.sub(r'([a-zA-Z0-9])\s*([\^²³⁴⁵⁶⁷⁸⁹⁰])', r'\1\2', raw)
                text += raw + "\n\n"
    return text

def create_pdf(text, title):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, title)
    c.setFont("Helvetica", 10)
    c.drawRightString(width - 50, height - 50, "Authorized by: HASSAN RAZA")
    c.line(50, height - 55, width - 50, height - 55)
    y = height - 85
    c.setFont("Helvetica", 11)
    for line in text.split('\n'):
        wrapped = simpleSplit(line, "Helvetica", 11, width - 100)
        for segment in wrapped:
            if y < 50:
                c.showPage()
                y = height - 50
            c.drawString(50, y, segment)
            y -= 15
    c.save()
    buffer.seek(0)
    return buffer

# --- 5. MAIN INTERFACE ---

# HERO SECTION
st.markdown("""
    <div class="hero-container">
        <h1 class="main-title">PRODOC ULTRA <span style="font-weight:300">v11.0</span></h1>
        <div class="signature-badge">Designed & Engineered by HASSAN RAZA</div>
        <p style="color: #94a3b8; margin-top: 25px; font-size: 18px; max-width: 700px; margin-left: auto; margin-right: auto;">
            Experience the next generation of technical document analysis. Precision extraction with AI-powered intelligence.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='text-align:center; color:#6366f1;'>SYSTEM PANEL</h2>", unsafe_allow_html=True)
    search_term = st.text_input("Find Term")
    replace_term = st.text_input("Replace With")
    if st.button("⚡ Apply Global Changes"):
        if search_term:
            st.session_state.master_text = st.session_state.master_text.replace(search_term, replace_term)
            st.toast("Updated successfully!")

    st.divider()
    st.subheader("📦 Final Delivery")
    final_name = st.text_input("Report Title", "Technical_Suite")
    if st.session_state.master_text:
        pdf_bytes = create_pdf(st.session_state.master_text, final_name)
        st.download_button("📥 Download Master PDF", pdf_bytes, file_name=f"{final_name}.pdf", use_container_width=True)
        st.download_button("📄 Export Text File", st.session_state.master_text, file_name=f"{final_name}.txt", use_container_width=True)

# File Uploader with Custom Design
st.markdown("<h3 style='margin-bottom: 20px;'>📂 Document Intake</h3>", unsafe_allow_html=True)
files = st.file_uploader("", type="pdf", accept_multiple_files=True)

if files:
    if st.button("🚀 INITIALIZE CORE EXTRACTION"):
        st.session_state.master_text = ""
        st.session_state.file_vault = {}
        st.session_state.image_vault = []
        total_pages = 0
        total_words = 0
        
        prog = st.progress(0)
        for i, f in enumerate(files):
            f_bytes = f.read()
            extracted_content = hybrid_extract(f_bytes)
            st.session_state.file_vault[f.name] = extracted_content
            st.session_state.master_text += f"\n\n{'='*20} SOURCE: {f.name} {'='*20}\n\n" + extracted_content
            total_words += len(extracted_content.split())
            
            doc = fitz.open(stream=f_bytes, filetype="pdf")
            total_pages += len(doc)
            for page in doc:
                for img in page.get_images(full=True):
                    pix = doc.extract_image(img[0])
                    pix['origin'] = f.name
                    st.session_state.image_vault.append(pix)
            doc.close()
            prog.progress((i + 1) / len(files))
            
        st.session_state.stats = {"words": total_words, "pages": total_pages, "files": len(files)}
        st.success("Analysis Complete.")

    # TABS SECTION
    t_stats, t_extracts, t_editor, t_math, t_ai, t_gallery = st.tabs([
        "📊 System Stats", "📂 File Repository", "🖋️ Live Editor", "📐 Math Suite", "🤖 AI Insight", "🖼️ Media Assets"
    ])

    with t_stats:
        c1, c2, c3 = st.columns(3)
        with c1: st.markdown(f"<div class='stat-card-pro'><div style='color:#94a3b8; font-size:12px; text-transform:uppercase;'>Processed Files</div><div class='stat-val'>{st.session_state.stats['files']}</div></div>", unsafe_allow_html=True)
        with c2: st.markdown(f"<div class='stat-card-pro'><div style='color:#94a3b8; font-size:12px; text-transform:uppercase;'>Document Volume</div><div class='stat-val'>{st.session_state.stats['pages']} Pgs</div></div>", unsafe_allow_html=True)
        with c3: st.markdown(f"<div class='stat-card-pro'><div style='color:#94a3b8; font-size:12px; text-transform:uppercase;'>Total Lexicon</div><div class='stat-val'>{st.session_state.stats['words']}</div></div>", unsafe_allow_html=True)

    with t_extracts:
        for name, text in st.session_state.file_vault.items():
            with st.expander(f"📄 Data Stream: {name}"):
                st.code(text[:5000], language="text")
                st.download_button(f"Save {name}", text, file_name=f"{name}.txt")

    with t_editor:
        st.session_state.master_text = st.text_area("", st.session_state.master_text, height=600)

    with t_math:
        col_in, col_out = st.columns(2)
        with col_in:
            m_input = st.text_area("Input Raw Formula Data:")
            if st.button("Transform to LaTeX"):
                res = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[{"role": "system", "content": "LaTeX expert for Hassan Raza. Output ONLY valid code."},
                              {"role": "user", "content": m_input}]
                )
                st.session_state.latex_output = res.choices[0].message.content
        with col_out:
            if 'latex_output' in st.session_state:
                st.markdown("<div style='background:#111827; padding:40px; border-radius:20px; text-align:center;'>", unsafe_allow_html=True)
                st.latex(st.session_state.latex_output.replace("$", ""))
                st.markdown("</div>", unsafe_allow_html=True)
                st.code(st.session_state.latex_output)

    with t_ai:
        query = st.text_input("Enter technical query:")
        if st.button("Query AI Intelligence"):
            res = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[{"role": "system", "content": "Assistant for Hassan Raza. Be technical and precise."},
                          {"role": "user", "content": f"Context: {st.session_state.master_text[:15000]}\nQ: {query}"}]
            )
            st.info(res.choices[0].message.content)

    with t_gallery:
        if st.session_state.image_vault:
            cols = st.columns(4)
            for idx, img in enumerate(st.session_state.image_vault):
                with cols[idx % 4]:
                    st.image(img["image"], use_column_width=True)
                    st.caption(f"Ref: {img['origin']}")

else:
    st.markdown("""
        <div style='text-align: center; margin-top: 50px; opacity: 0.5;'>
            <img src="https://cdn-icons-png.flaticon.com/512/2311/2311910.png" width="100">
            <p style='margin-top:20px;'>System idling... Waiting for document input.</p>
        </div>
        """, unsafe_allow_html=True)