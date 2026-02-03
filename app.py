import streamlit as st
import anthropic
import pdfplumber
from docx import Document
from io import BytesIO

st.set_page_config(page_title="AI Career Architect", layout="wide", page_icon="🚀")

with st.sidebar:
    st.header("Podešavanja")
    api_key = st.text_input("Unesite Anthropic API Key:", type="password")
    model_choice = st.selectbox("Izaberi AI Model:", [
        "claude-3-haiku-20240307", 
        "claude-3-5-sonnet-20240620",
        "claude-3-5-sonnet-latest"
    ])
    st.warning("Napomena: Ako dobiješ 404 grešku, prebaci na 'haiku' model.")

st.title("🚀 AI Career Architect")

def extract_text_from_pdf(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            content = page.extract_text()
            if content: text += content + "\n"
    return text

def create_docx(text):
    doc = Document()
    clean_text = "".join(c for c in text if c.isprintable() or c == '\n')
    for line in clean_text.split('\n'):
        doc.add_paragraph(line)
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio

col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("Upload CV (PDF)", type="pdf")
    job_description = st.text_area("Job Description", height=300)
    generate_btn = st.button("GENERISI")

if generate_btn:
    if not api_key or not uploaded_file or not job_description:
        st.error("Fale podaci!")
    else:
        with st.spinner(f"Radi koristeći {model_choice}..."):
            try:
                cv_text = extract_text_from_pdf(uploaded_file)
                client = anthropic.Anthropic(api_key=api_key)
                
                prompt = f"Optimize this CV for this JD.\n\nCV:\n{cv_text}\n\nJD:\n{job_description}\n\nFormat:\n--- OPTIMIZED CV ---\n--- CUSTOM COVER LETTER ---"

                message = client.messages.create(
                    model=model_choice,
                    max_tokens=4000,
                    system="You are an expert resume writer.",
                    messages=[{"role": "user", "content": prompt}]
                )
                
                res = message.content[0].text
                parts = res.split("--- CUSTOM COVER LETTER ---")
                cv_res = parts[0].replace("--- OPTIMIZED CV ---", "").strip()
                cl_res = parts[1].strip() if len(parts) > 1 else "Greška u formatu."

                with col2:
                    st.subheader("📄 Rezultat")
                    st.download_button("Preuzmi CV", create_docx(cv_res), "CV.docx")
                    st.download_button("Preuzmi Pismo", create_docx(cl_res), "Pismo.docx")
                    st.text_area("Preview", res, height=500)
            except Exception as e:
                st.error(f"Greška: {e}")