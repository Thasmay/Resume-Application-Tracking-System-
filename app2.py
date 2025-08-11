import streamlit as st
from streamlit_extras.add_vertical_space import add_vertical_space
import google.generativeai as genai
import os
import PyPDF2 as pdf
from dotenv import load_dotenv
import json
import re

# Load environment variables
load_dotenv()

# Configure GenAI
genai.configure(api_key=os.getenv("AIzaSyDDCHjyX0kEo1I-CLwKGSlNFuAp1B1fRmg"))

def get_gemini_response(input_text):
    """Fetches response from Google Gemini and cleans it."""
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content(input_text)
    sanitized_response = re.sub(r'[\x00-\x1F\x7F]', '', response.text)  # Remove control characters
    return sanitized_response

def input_pdf_text(uploaded_files):
    """Extracts text from uploaded PDF files."""
    texts = {}
    for uploaded_file in uploaded_files:
        reader = pdf.PdfReader(uploaded_file)
        text = ""
        for page in range(len(reader.pages)):
            text += str(reader.pages[page].extract_text())
        texts[uploaded_file.name] = text
    return texts

# Prompt Template
input_prompt_template = """
Hey Act Like a skilled or very experienced ATS(Application Tracking System)
with a deep understanding of tech field, software engineering, data science, data analyst
and big data engineer. Your task is to evaluate the resume based on the given job description.
You must consider the job market is very competitive and you should provide
best assistance for improving the resumes. Assign the percentage matching based
on JD and the missing keywords with high accuracy.

resume: {text}
description: {jd}

I want the response as per below structure:
{{"JD Match": "%", "MissingKeywords": [], "Profile Summary": ""}}
"""

# Streamlit UI
with st.sidebar:
    st.title("ATS for Resumes")
    st.subheader("About")
    st.write("This sophisticated ATS project, developed with Gemini Pro and Streamlit, seamlessly incorporates advanced features including resume match percentage, keyword analysis to identify missing criteria, and the generation of comprehensive profile summaries, enhancing the efficiency and precision of the candidate evaluation process for discerning talent acquisition professionals.")
    st.markdown("""
    - [Streamlit](https://streamlit.io/)
    - [Gemini Pro](https://deepmind.google/technologies/gemini/#introduction)
    - [Makersuite API Key](https://makersuite.google.com/)
    - [GitHub](https://github.com/Akash-oops/Resume-Application-Tracking-System-with-Google-Gemini-Pro) Repository
    """)
    add_vertical_space(5)
    st.write("Made By Backstreet Boys.")

st.markdown(
    """<h1 style='text-align: center; margin-bottom: 0px; font-size: 36px;'>Resume Application Tracking System</h1>""",
    unsafe_allow_html=True
)
st.text("Improve Your Resume ATS")

jd = st.text_area("Paste the Job Description")
uploaded_files = st.file_uploader("Upload Up to 5 Resumes", type="pdf", accept_multiple_files=True, help="Please upload up to 5 PDFs.")

submit = st.button("Submit")

if submit:
    if uploaded_files:
        resumes_text = input_pdf_text(uploaded_files)
        results = []
        
        # Process each resume
        for filename, text in resumes_text.items():
            input_prompt = input_prompt_template.format(text=text, jd=jd)
            try:
                response_json = json.loads(get_gemini_response(input_prompt))
                results.append({"filename": filename, "match": response_json["JD Match"], "response": response_json})
            except json.JSONDecodeError as e:
                st.error(f"Error parsing response for {filename}: {e}")
                st.write(get_gemini_response(input_prompt))  # Show raw response for debugging

        # Display results for each resume
        st.subheader("Resume Evaluations:")
        for result in results:
            st.write(f"**Filename:** {result['filename']}")
            st.write(f"**JD Match:** {result['match']}")
            st.write("**Profile Summary:**")
            st.write(result['response']['Profile Summary'])
            st.write("**Missing Keywords:**")
            st.write(", ".join(result['response']['MissingKeywords']))
            st.write("---")

        # Highlight the best matching resume
        if results:
            best_match = max(results, key=lambda x: float(x["match"].strip('%')))
            st.subheader("Best Matching Resume:")
            st.write(f"**Filename:** {best_match['filename']}")
            st.write(f"**JD Match:** {best_match['match']}")
            st.write("**Profile Summary:**")
            st.write(best_match['response']['Profile Summary'])
            st.write("**Missing Keywords:**")
            st.write(", ".join(best_match['response']['MissingKeywords']))
    else:
        st.warning("Please upload at least one resume.")
