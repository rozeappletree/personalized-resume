import streamlit as st
import os
import google.generativeai as genai
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
from latex import build_pdf
import re

load_dotenv()


# Function to get job description from a URL
def get_job_description_from_url(url):
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an exception for bad status codes
        soup = BeautifulSoup(response.content, "html.parser")
        return soup.get_text()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching URL: {e}")
        return None


# Function to generate content using Gemini API
def generate_content(prompt):
    try:
        genai.configure(api_key=os.environ["GEMINI_API_KEY"])
        model = genai.GenerativeModel("gemini-2.5-pro")
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        st.error(f"An error occurred with the Gemini API: {e}")
        return None


# Function to compile LaTeX to PDF
def compile_latex_to_pdf(latex_string, filename):
    """Compiles a LaTeX string to a PDF using the 'latex' library and returns the PDF data."""
    try:
        # Use regex to find the content within ```latex and ```
        match = re.search(r"```latex(.*?)```", latex_string, re.DOTALL)
        if match:
            latex_string = match.group(1).strip()
        else:
            # Fallback for cases where the LLM doesn't use markdown
            match = re.search(r"\\documentclass", latex_string)
            if match:
                latex_string = latex_string[match.start() :]
            else:
                st.error(
                    "The generated content does not appear to be a valid LaTeX document (missing \\documentclass)."
                )
                # Display the problematic string for debugging
                st.code(latex_string)
                return None

        # The build_pdf function handles the compilation and returns the PDF bytes.
        # It automatically manages temporary files and runs pdflatex.
        return build_pdf(latex_string)
    except Exception as e:
        st.error(f"Error during PDF compilation: {e}")
        st.error(
            "Please ensure a LaTeX distribution (like TeX Live) is installed and in your system's PATH."
        )
        return None


# Streamlit App
st.title("Personalized Resume and Cover Letter Generator")

st.write(
    "This app helps you create a customized resume and cover letter for a specific job description."
)

# Input for professional experience
st.header("Your Professional Experience")
professional_experience = st.text_area(
    "Paste your professional experience here:", height=300
)

# Input for job description
st.header("Job Description")
job_description_option = st.radio(
    "Choose input method for job description:", ("Text", "URL")
)

job_description = ""
if job_description_option == "Text":
    job_description = st.text_area("Paste the job description here:", height=300)
else:
    job_url = st.text_input("Enter the URL of the job description:")
    if job_url:
        job_description = get_job_description_from_url(job_url)
        if job_description:
            st.text_area("Scraped Job Description:", job_description, height=300)

# Generate button
if st.button("Generate Resume and Cover Letter"):
    if professional_experience and job_description:
        # Generate Resume
        resume_prompt = f"""
        Based on the following professional experience and job description, create a personalized resume in LaTeX format. Use a standard article class.
        Your response should be only the LaTeX code itself, and nothing else.

        **Professional Experience:**
        {professional_experience}

        **Job Description:**
        {job_description}
        """
        st.subheader("Generated Resume")
        with st.spinner("Generating Resume..."):
            resume_latex = generate_content(resume_prompt)
            if resume_latex:
                st.code(resume_latex, language="latex")
                pdf_data = compile_latex_to_pdf(resume_latex, "resume")
                if pdf_data:
                    st.download_button(
                        label="Download Resume as PDF",
                        data=pdf_data,
                        file_name="resume.pdf",
                        mime="application/pdf",
                    )

        # Generate Cover Letter
        cover_letter_prompt = f"""
        Based on the following professional experience and job description, create a personalized cover letter.

        **Professional Experience:**
        {professional_experience}

        **Job Description:**
        {job_description}
        """
        st.subheader("Generated Cover Letter")
        with st.spinner("Generating Cover Letter..."):
            cover_letter = generate_content(cover_letter_prompt)
            if cover_letter:
                st.markdown(cover_letter)
    else:
        st.warning(
            "Please provide both your professional experience and the job description."
        )
