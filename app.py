import streamlit as st
import os
import json
from src.llm_engine import LLMEngine
from src.ocr_engine import OCREngine
from src.pdf_generator import create_pdf
from src.storage import StorageEngine
from dotenv import load_dotenv

# Load Env
load_dotenv()

# Config
st.set_page_config(page_title="AI CV Generator", layout="wide")

# Helpers
def load_locale(lang_code):
    path = os.path.join("locales", f"{lang_code}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

# Session State Init
if "cv_data" not in st.session_state:
    st.session_state.cv_data = {
        "personal_info": {},
        "summary": "",
        "experience": [],
        "education": [],
        "skills": []
    }
if "job_desc" not in st.session_state:
    st.session_state.job_desc = ""

# Sidebar
st.sidebar.title("⚙️ Config")
lang = st.sidebar.selectbox("Language / Idioma", ["en", "es", "pt"], index=1)
texts = load_locale(lang)

mode = st.sidebar.radio(texts["mode"], ["Online (API)", "Offline (Local LLM)"])
llm_mode = "online" if "Online" in mode else "offline"
api_key = st.sidebar.text_input("OpenAI API Key", type="password") if llm_mode == "online" else None

theme_color = st.sidebar.selectbox(texts["theme"], ["blue", "black", "green"])

# Storage
st.sidebar.divider()
st.sidebar.subheader("💾 Storage")
storage = StorageEngine()
cv_id = st.sidebar.text_input("CV ID (e.g. my_cv_1)")
if st.sidebar.button("Save CV"):
    if cv_id:
        storage.save_cv(cv_id, st.session_state.cv_data)
        st.sidebar.success("Saved!")

saved_cvs = storage.list_cvs()
selected_cv = st.sidebar.selectbox("Load CV", [""] + saved_cvs)
if st.sidebar.button("Load"):
    if selected_cv:
        loaded = storage.load_cv(selected_cv)
        if loaded:
            st.session_state.cv_data = loaded
            st.rerun()

# Main
st.title(f"📄 {texts['title']}")

# Tabs
tab1, tab2, tab3 = st.tabs([texts["step1"], texts["step2"], texts["step3"]])

with tab1:
    st.header(texts["step1"])
    job_url = st.text_input(texts["job_url_label"])
    st.session_state.job_desc = st.text_area(texts["job_desc_label"], height=200)
    
    if job_url and not st.session_state.job_desc:
        # Placeholder for scraping
        st.info("Scraping feature would go here. Using text area for now.")

with tab2:
    st.header(texts["step2"])
    upload_option = st.radio("Input Method", [texts["upload_cv"], texts["manual_entry"]])
    
    if upload_option == texts["upload_cv"]:
        uploaded_file = st.file_uploader("Upload PDF/Image", type=["pdf", "png", "jpg"])
        if uploaded_file:
            if st.button("Procesar con OCR"):
                with st.spinner("Leyendo documento..."):
                    # Save temp file
                    temp_path = f"temp_{uploaded_file.name}"
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    ocr = OCREngine()
                    if temp_path.endswith(".pdf"):
                        extracted_text = ocr.extract_text_from_pdf(temp_path)
                    else:
                        extracted_text = ocr.extract_text_from_image(temp_path)
                    
                    st.success("OCR Completado")
                    st.text_area("Texto Extraído", extracted_text, height=200)
                    
                    # Here we would parse the text into struct (simplified for demo)
                    st.session_state.cv_data["summary"] = extracted_text[:500] 
                    os.remove(temp_path)

    st.subheader("Editar Datos / Edit Data")
    st.session_state.cv_data["personal_info"]["name"] = st.text_input(texts["name"], value=st.session_state.cv_data["personal_info"].get("name", ""))
    st.session_state.cv_data["summary"] = st.text_area(texts["summary"], value=st.session_state.cv_data["summary"], height=150)
    
    # Simple Experience Editor (JSON list for MVP)
    st.caption("Experiencia (JSON Format for Demo)")
    exp_str = st.text_area("Experience (JSON)", value=json.dumps(st.session_state.cv_data["experience"], indent=2))
    try:
        st.session_state.cv_data["experience"] = json.loads(exp_str)
    except:
        st.error("Invalid JSON")

with tab3:
    st.header(texts["step3"])
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button(texts["generate_btn"], type="primary"):
            if not st.session_state.job_desc:
                st.warning("Please provide a job description first.")
            else:
                with st.spinner(texts["optimizing"]):
                    try:
                        llm = LLMEngine(mode=llm_mode, api_key=api_key)
                        # Check model if offline
                        if llm_mode == "offline" and not llm.local_model:
                             st.warning(texts["offline_note"])
                             if st.button("Descargar Modelo (1.1GB)"):
                                 llm.download_small_model()
                                 st.rerun()
                        else:
                            # Optimize
                            st.session_state.cv_data = llm.optimize_cv(st.session_state.cv_data, st.session_state.job_desc)
                            st.success("Optimized!")
                            st.rerun()
                    except Exception as e:
                        st.error(f"Error AI: {str(e)}")

    with col2:
        st.subheader("Preview")
        st.json(st.session_state.cv_data)

    # Export
    if st.button("Render PDF"):
        pdf_path = "output_cv.pdf"
        create_pdf(st.session_state.cv_data, pdf_path, color=theme_color)
        
        with open(pdf_path, "rb") as f:
            st.download_button(
                label=texts["download_cv"],
                data=f,
                file_name="my_optimized_cv.pdf",
                mime="application/pdf"
            )
            
        # Cover Letter
        if st.checkbox("Incluir Carta de Presentación"):
            if st.button("Generar Carta"):
                llm = LLMEngine(mode=llm_mode, api_key=api_key)
                cl_text = llm.generate_cover_letter(st.session_state.cv_data, st.session_state.job_desc)
                st.text_area("Carta Generada", cl_text)
                st.download_button("Descargar Carta (.txt)", cl_text, "cover_letter.txt")

