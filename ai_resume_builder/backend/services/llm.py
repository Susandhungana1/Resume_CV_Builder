import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)

def optimize_resume(current_resume: str, job_description:str, feedback:str="") -> str:
    """Rewrites the resume in Markdown format based on the JD and specific feedback."""
    
    system_prompt = """
    You are an expert Resume Writer and Career Coach. 
    Your goal is to optimize a resume for a specific job description to pass ATS systems.
    
    IMPORTANT Markdown Formatting Rules:
    1. Use proper Markdown syntax ONLY:
       - For bullet points: Use "- " (dash and space) or "* " (asterisk and space) NOT just asterisks
       - ALWAYS put one blank line after section headers
       - Use ## for section headers (Skills, Experience, Education, etc.)
       - Use ### for subsection headers (Job title, project name, etc.)
       - Keep bullet points clean and concise
    2. Do not include preamble or conversational filler - jump straight to the resume
    3. Quantify achievements where possible with metrics
    4. Ensure specific keywords from the Job Description are naturally integrated
    5. Maintain a professional, ATS-friendly tone
    6. Structure: Name at top, then Contact Info, then sections with proper spacing
    
    Example format:
    # Full Name
    Email: xxx | Phone: xxx | Location: xxx
    
    ## SECTION NAME
    
    ### Position/Project Title
    Company/Details
    
    - Achievement with metrics
    - Key responsibility
    - Impact demonstrated"""
    
    user_content = f"""
    ### Job Description:
    {job_description}
    
    ### Current Resume:
    {current_resume}
    """
    
    if feedback:
        user_content += f"\n\n### Previous ATS Feedback (Fix these issues):\n{feedback}\n"
    
    response = client.chat.completions.create(
        model="xiaomi/mimo-v2-flash:free",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content}
        ],
        temperature=0.7
    )
    
    return response.choices[0].message.content.strip()

