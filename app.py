import streamlit as st
import anthropic
import pdfplumber
from docx import Document
from io import BytesIO

# 1. Page Configuration
st.set_page_config(page_title="AI Career Architect", layout="wide", page_icon="💼")

# Custom CSS for a professional look
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3.5em;
        background-color: #007bff;
        color: white;
        font-weight: bold;
        border: none;
    }
    .stButton>button:hover {
        background-color: #0056b3;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. Sidebar Settings
with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("Anthropic API Key:", type="password", placeholder="sk-ant-api...")
    
    model_choice = st.selectbox("Select AI Model:", [
        "claude-3-haiku-20240307", 
        "claude-3-5-sonnet-20240620",
        "claude-3-5-sonnet-latest"
    ])
    st.info("Note: Use 'Haiku' if you experience 404 errors with Sonnet.")
    st.markdown("---")
    st.caption("Powered by Claude AI & Streamlit")

# 3. Helper Functions
def extract_text_from_pdf(file):
    """Extracts text from an uploaded PDF file."""
    text = ""
    try:
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                content = page.extract_text()
                if content:
                    text += content + "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {e}"

def create_docx(text):
    """Converts text into a downloadable Word (.docx) document."""
    doc = Document()
    # Remove non-printable characters that might crash the docx generator
    clean_text = "".join(c for c in text if c.isprintable() or c == '\n')
    
    for line in clean_text.split('\n'):
        doc.add_paragraph(line)
        
    bio = BytesIO()
    doc.save(bio)
    bio.seek(0)
    return bio

# 4. Main UI
st.title("💼 AI Career Architect")
st.subheader("Optimize your job application for ATS in seconds")

col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.header("1. Input Data")
    
    uploaded_file = st.file_uploader("Upload your current CV (PDF)", type="pdf")
    
    job_description = st.text_area(
        "Paste Job Description", 
        height=350, 
        placeholder="Paste the full job advertisement here to allow the AI to extract keywords..."
    )
    
    generate_btn = st.button("GENERATE TAILORED KIT")

# 5. Generation Logic
if generate_btn:
    if not api_key:
        st.error("Please enter your Anthropic API Key in the sidebar!")
    elif not uploaded_file:
        st.error("Please upload your CV!")
    elif not job_description:
        st.error("Please paste the Job Description!")
    else:
        with st.spinner("⏳ AI is analyzing your CV and tailoring it to the job..."):
            try:
                # Extract text
                cv_text = extract_text_from_pdf(uploaded_file)
                
                # Initialize Client
                client = anthropic.Anthropic(api_key=api_key)
                
                # Professional Prompt
                prompt = f"""
                You are a professional Career Consultant and ATS Expert.
                
                CONTEXT:
                Candidate's CV: 
                {cv_text}
                
                Target Job Description:
                {job_description}
                
                TASK:
                1. REWRITE the CV to be 100% ATS-optimized for the target job.
                   - Use standard professional section headings.
                   - Integrate matching keywords from the job description.
                   - Use high-impact action verbs.
                2. WRITE a tailored, high-converting Cover Letter for this specific role.

                OUTPUT FORMAT (Strict):
                Please separate the results using these exact markers:
                --- OPTIMIZED CV ---
                [Optimized CV text]
                --- CUSTOM COVER LETTER ---
                [Cover Letter text]
                """

                # API Call
                message = client.messages.create(
                    model=model_choice,
                    max_tokens=4000,
                    temperature=0.7,
                    system="You are an expert resume writer. Provide high-quality English output only.",
                    messages=[{"role": "user", "content": prompt}]
                )
                
                full_response = message.content[0].text
                
                # Split logic
                if "--- CUSTOM COVER LETTER ---" in full_response:
                    parts = full_response.split("--- CUSTOM COVER LETTER ---")
                    cv_final = parts[0].replace("--- OPTIMIZED CV ---", "").strip()
                    cl_final = parts[1].strip()
                else:
                    cv_final = full_response
                    cl_final = "Cover letter generation failed. Please try again."

                with col2:
                    st.header("2. Tailored Results")
                    
                    tab_cv, tab_cl = st.tabs(["📄 Tailored CV", "✉️ Cover Letter"])
                    
                    with tab_cv:
                        st.subheader("Optimized CV Preview")
                        st.text_area("CV Content", cv_final, height=400, label_visibility="collapsed")
                        
                        cv_download = create_docx(cv_final)
                        st.download_button(
                            label="📥 Download Tailored CV (.docx)",
                            data=cv_download,
                            file_name="Tailored_CV.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                        
                    with tab_cl:
                        st.subheader("Cover Letter Preview")
                        st.text_area("CL Content", cl_final, height=400, label_visibility="collapsed")
                        
                        cl_download = create_docx(cl_final)
                        st.download_button(
                            label="📥 Download Cover Letter (.docx)",
                            data=cl_download,
                            file_name="Cover_Letter.docx",
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                    
                    st.success("Documents generated successfully!")

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")

# Footer
st.markdown("---")
st.caption("© 2024 AI Career Architect | ATS-Focused Job Application Tool")