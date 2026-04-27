import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate

# Load environment variables from .env file
load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

# Initialize the ChatGroq model
llm = ChatGroq(model_name="mistral-saba-24b")


def analyze_resume(full_resume: str, job_description: str) -> str:
    """Analyze a resume against a job description and return a structured report."""

    template = """
You are an expert ATS (Applicant Tracking System) analyst and career coach with 10+ years of experience in technical recruiting.
Analyze the resume against the job description and return a thorough, structured report using the exact format below.

---

**MATCH SCORE**
Overall Match: [X]% - [One-line verdict: e.g. "Strong candidate", "Moderate fit", "Significant gaps present"]

---

**MATCHED SKILLS AND STRENGTHS**
List every skill, tool, technology, or experience from the resume that aligns with the job description.
- [item]
- [item]

---

**MISSING SKILLS AND GAPS**
List every required or preferred skill/qualification from the job description that is absent or weak in the resume.
- [item]
- [item]

---

**RESUME IMPROVEMENT SUGGESTIONS**
Give 4-5 specific, actionable suggestions to strengthen this resume for this role.
1. [suggestion]
2. [suggestion]
3. [suggestion]
4. [suggestion]
5. [suggestion]

---

**ATS OPTIMIZATION TIPS**
Give 4-5 tips to make this resume pass ATS filters for this specific job description (keywords, formatting, structure).
1. [tip]
2. [tip]
3. [tip]
4. [tip]
5. [tip]

---

**RECRUITER NOTES**
Write 2-3 sentences summarizing what a recruiter or hiring manager would think when reviewing this resume for this role.

---

Resume:
{resume}

Job Description:
{job_description}

Analysis:
"""

    prompt = PromptTemplate(
        input_variables=["resume", "job_description"],
        template=template
    )

    chain = prompt | llm
    response = chain.invoke({"resume": full_resume, "job_description": job_description})
    return response.content