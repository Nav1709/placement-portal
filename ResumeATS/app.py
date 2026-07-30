import os
import streamlit as st
from pypdf import PdfReader
import json
import anthropic
from dotenv import load_dotenv

# ===============================
# Load Environment Variables
# ===============================
load_dotenv()

API_KEY = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=API_KEY)

if not API_KEY:
    st.error("API_KEY not found in .env file")
    st.stop()



# ===============================
# Gemini Functions
# ===============================

@st.cache_data
def get_claude_response(input_text, pdf_text, prompt):

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": f"""
Job Description:
{input_text}

Resume:
{pdf_text}

Task:
{prompt}
"""
            }
        ]
    )

    return message.content[0].text

@st.cache_data
def get_claude_response_keywords(input_text, pdf_text, prompt):

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        messages=[
            {
                "role": "user",
                "content": f"""
Job Description:
{input_text}

Resume:
{pdf_text}

Task:
{prompt}
"""
            }
        ]
    )

    try:
        text = message.content[0].text

        if text.startswith("```json"):
            text = text.replace("```json", "").replace("```", "").strip()

        return json.loads(text)

    except Exception:
        return {
            "Technical Skills": [],
            "Analytical Skills": [],
            "Soft Skills": []
        }
# ===============================
# PDF Processing
# ===============================
@st.cache_data
def input_pdf_setup(uploaded_file):

    if uploaded_file is None:
        raise FileNotFoundError("No file uploaded")

    reader = PdfReader(uploaded_file)

    text = ""

    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"

    return text


# ===============================
# Streamlit UI
# ===============================

st.set_page_config(page_title="ATS Resume Scanner")

st.header("Application Tracking System")

input_text = st.text_area(
    "Job Description:",
    key="input"
)

uploaded_file = st.file_uploader(
    "Upload your Resume (PDF)",
    type=["pdf"]
)

if "resume" not in st.session_state:
    st.session_state.resume = None

if uploaded_file is not None:
    st.success("PDF Uploaded Successfully")
    st.session_state.resume = uploaded_file

col1, col2, col3 = st.columns(3)

with col1:
    submit1 = st.button("Tell Me About the Resume")

with col2:
    submit2 = st.button("Get Keywords")

with col3:
    submit3 = st.button("Percentage Match")

# ============================================
# Prompts
# ============================================

input_prompt1 = """
You are an experienced Technical Human Resource Manager.

Review the provided resume against the job description.

Share your professional evaluation of whether the candidate's profile matches the role.

Highlight:
- Strengths
- Weaknesses
- Suggestions for improvement
"""

input_prompt2 = """
You are an expert ATS scanner.

Analyze the resume against the provided job description.

Return ONLY valid JSON in the following format:

{
    "Technical Skills": [],
    "Analytical Skills": [],
    "Soft Skills": []
}

Only include skills that appear in the Job Description.
"""

input_prompt3 = """
You are an ATS Resume Scanner.

Compare the resume with the Job Description.

Return:

1. ATS Match Percentage
2. Missing Keywords
3. Profile Summary
4. Suggestions to Improve Resume

Keep the answer professional.
"""


# ============================================
# Button Actions
# ============================================

if submit1:

    if st.session_state.resume is None:

        st.warning("Please upload your resume first.")

    else:

        with st.spinner("Analyzing Resume..."):

            pdf_content = input_pdf_setup(
                st.session_state.resume
            )

            response = get_claude_response(
                input_text,
                pdf_content,
                input_prompt1
            )

        st.subheader("Resume Review")

        st.write(response)


elif submit2:

    if st.session_state.resume is None:

        st.warning("Please upload your resume first.")

    else:

        with st.spinner("Finding Keywords..."):

            pdf_content = input_pdf_setup(
                st.session_state.resume
            )

            response = get_claude_response_keywords(
                input_text,
                pdf_content,
                input_prompt2
            )

        st.subheader("Extracted Skills")

        st.markdown("### Technical Skills")

        st.write(
            ", ".join(
                response.get("Technical Skills", [])
            )
        )

        st.markdown("### Analytical Skills")

        st.write(
            ", ".join(
                response.get("Analytical Skills", [])
            )
        )

        st.markdown("### Soft Skills")

        st.write(
            ", ".join(
                response.get("Soft Skills", [])
            )
        )


elif submit3:

    if st.session_state.resume is None:

        st.warning("Please upload your resume first.")

    else:

        with st.spinner("Calculating ATS Score..."):

            pdf_content = input_pdf_setup(
                st.session_state.resume
            )

            response = get_claude_response(
                input_text,
                pdf_content,
                input_prompt3
            )

        st.subheader("ATS Resume Analysis")

        st.write(response)