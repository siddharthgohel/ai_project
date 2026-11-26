%%writefile app.py
import streamlit as st
from google import genai
from google.genai import types
import PyPDF2
import io

st.set_page_config(page_title="ATS Resume Expert", layout="wide")
st.header("Smart ATS Resume Analyzer")

# Input API Key
api_key = st.sidebar.text_input("Enter Google Gemini API Key:", type="password")

# Job Description Input
job_description = st.text_area("Paste the Job Description (JD) here:", height=200)

# Resume Upload
uploaded_file = st.file_uploader("Upload your Resume (PDF format only):", type=["pdf"])

def extract_pdf_text(uploaded_file):
    reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text

# Analysis prompt template
prompt_template = """
Act as an experienced and highly technical ATS (Applicant Tracking System) specialist, recruiter, and hiring manager.
Your task is to analyze the provided resume against the job description below.

--- Job Description ---
{job_description}

--- Resume Content ---
{resume_text}

Provide the evaluation results strictly in the following format:

### 📊 Match Percentage
[Insert percentage matching score here, e.g., 75%]

### 🎯 Keyword Analysis
- **Missing Keywords:** [List important keywords from JD that are missing or weak in the resume]
- **Matched Keywords:** [List strong matches found]

### 📝 Profile Summary and Recommendations
[Provide a brief paragraph on overall compatibility, detailing key areas where the applicant stands out and concrete suggestions for resume improvement based on the target job profile.]
"""

if st.button("Analyze Resume"):
    if not api_key:
        st.error("Please enter your Gemini API Key in the sidebar.")
    elif not job_description:
        st.error("Please paste a Job Description to compare against.")
    elif not uploaded_file:
        st.error("Please upload your resume in PDF format.")
    else:
        with st.spinner("Extracting text and analyzing with Gemini..."):
            try:
                # Extract text
                resume_text = extract_pdf_text(uploaded_file)

                # Initialize Gemini Client
                client = genai.Client(api_key=api_key)

                # Format Prompt
                full_prompt = prompt_template.format(job_description=job_description, resume_text=resume_text)

                # Call Gemini
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=full_prompt,
                )

                st.success("Analysis Complete!")
                st.markdown(response.text)

            except Exception as e:
                st.error(f"An error occurred during processing: {e}")
