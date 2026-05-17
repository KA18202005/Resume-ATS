import os
from dotenv import load_dotenv

import streamlit as st
import google.generativeai as genai
import fitz  # PyMuPDF

# -------------------- CONFIG -------------------- #

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

st.set_page_config(
    page_title="AI Resume Expert",
    page_icon="📄",
    layout="wide"
)

# -------------------- CUSTOM CSS -------------------- #

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.stButton button {
    width: 100%;
    border-radius: 12px;
    height: 3em;
    font-size: 16px;
    font-weight: 600;
}

.result-box {
    padding: 1.5rem;
    border-radius: 12px;
    background-color: #f7f7f7;
    border: 1px solid #ddd;
}

.sidebar-title {
    font-size: 22px;
    font-weight: bold;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# -------------------- PDF TEXT EXTRACTION -------------------- #

@st.cache_data
def extract_text_from_pdf(uploaded_file):

    text = ""

    pdf_document = fitz.open(
        stream=uploaded_file.read(),
        filetype="pdf"
    )

    for page in pdf_document:
        text += page.get_text()

    return text

# -------------------- GEMINI RESPONSE -------------------- #

def get_gemini_response(prompt, resume_text, job_description):

    model = genai.GenerativeModel("gemini-2.5-flash")

    final_input = f"""
    {prompt}

    ==============================
    JOB DESCRIPTION:
    ==============================

    {job_description}

    ==============================
    RESUME:
    ==============================

    {resume_text}
    """

    response = model.generate_content(final_input)

    return response.text

# -------------------- PROMPTS -------------------- #

prompts = {

    "Resume Review": """
    You are an expert HR Manager.

    Analyze the resume professionally.

    Give:
    1. Overall evaluation
    2. Strengths
    3. Weaknesses
    4. Technical skills analysis
    5. Resume formatting feedback
    6. Final recommendation
    """,

    "ATS Match Score": """
    You are an advanced ATS scanner.

    Compare the resume with the job description.

    Return:
    1. ATS Match Percentage
    2. Missing Keywords
    3. Missing Skills
    4. Important Improvements
    5. Final ATS Verdict
    """,

    "Resume Improvement": """
    You are an expert resume writer.

    Improve the resume by suggesting:
    1. Better project descriptions
    2. Better action verbs
    3. Better achievements
    4. Stronger resume bullets
    5. Better formatting suggestions
    6. Better technical presentation
    """,

    "Skill Gap Analysis": """
    Compare the resume with the job description.

    Return:
    1. Missing technical skills
    2. Missing tools/frameworks
    3. Suggested technologies to learn
    4. Roadmap to become job ready
    5. Priority skills to learn first
    """,

    "Interview Questions": """
    Generate interview questions based on the resume and job description.

    Include:
    1. Technical Questions
    2. Project-based Questions
    3. HR Questions
    4. Behavioral Questions
    5. Coding Questions
    """,

    "Professional Summary": """
    Create a professional resume summary/profile section
    tailored to the job description.
    """,

    "Cover Letter Generator": """
    Generate a professional cover letter based on
    the resume and job description.
    """
}

# -------------------- HEADER -------------------- #

st.title("📄 AI Resume Expert")
st.markdown(
    "Analyze, improve, and optimize your resume using Gemini AI."
)

# -------------------- SIDEBAR -------------------- #

st.sidebar.markdown(
    '<div class="sidebar-title">⚡ Features</div>',
    unsafe_allow_html=True
)

feature = st.sidebar.selectbox(
    "Choose a Feature",
    [
        "Resume Review",
        "ATS Match Score",
        "Resume Improvement",
        "Skill Gap Analysis",
        "Interview Questions",
        "Professional Summary",
        "Cover Letter Generator",
        "Custom Ask AI"
    ]
)

# -------------------- INPUTS -------------------- #

job_description = st.text_area(
    "🧾 Paste Job Description",
    height=220
)

uploaded_file = st.file_uploader(
    "📤 Upload Resume (PDF)",
    type=["pdf"]
)

custom_query = ""

if feature == "Custom Ask AI":

    custom_query = st.text_input(
        "💬 Ask anything about your resume"
    )

# -------------------- PROCESS BUTTON -------------------- #

analyze_btn = st.button("🚀 Analyze Resume")

# -------------------- MAIN LOGIC -------------------- #

if analyze_btn:

    if uploaded_file is None:
        st.warning("Please upload a resume.")
        st.stop()

    resume_text = extract_text_from_pdf(uploaded_file)

    if not resume_text.strip():
        st.error("Could not extract text from PDF.")
        st.stop()

    with st.spinner("Analyzing Resume..."):

        try:

            if feature == "Custom Ask AI":

                prompt = f"""
                You are an expert AI Resume Mentor.

                Answer the user's question using the resume
                and job description.

                USER QUESTION:
                {custom_query}
                """

            else:
                prompt = prompts[feature]

            response = get_gemini_response(
                prompt,
                resume_text,
                job_description
            )

            st.success("Analysis Complete ✅")

            st.subheader(f"📌 {feature}")

            with st.expander("📄 Analysis Result", expanded=True):
                st.markdown(response)

            # Optional ATS Meter
            if feature == "ATS Match Score":

                import re

                match = re.search(r'(\d+)%', response)

                if match:

                    score = int(match.group(1))

                    st.subheader("📊 ATS Score Meter")

                    st.progress(score)

                    st.metric(
                        label="ATS Match",
                        value=f"{score}%"
                    )

            # Download button
            st.download_button(
                label="📥 Download Analysis",
                data=response,
                file_name="resume_analysis.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"Error: {e}")

# -------------------- FOOTER -------------------- #

st.markdown("---")
st.caption("Built with Streamlit + Gemini 2.5 Flash + PyMuPDF")