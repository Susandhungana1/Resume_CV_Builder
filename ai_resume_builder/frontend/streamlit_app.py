import streamlit as st
import os
import sys
import time

# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.append(root_dir)

from backend.services.preprocess_file import extract_text_from_file
from backend.services.langgraph_flow import run_resume_optimization
from backend.services.pdf_generator import generate_pdf
from backend.services.ats_scoring import calculate_ats_score

st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide",
)

if 'optimized_resume' not in st.session_state:
    st.session_state['optimized_resume'] = ""
if 'ats_result' not in st.session_state:
    st.session_state['ats_result'] = None
if 'original_resume_text' not in st.session_state:
    st.session_state['original_resume_text'] = ""
if 'initial_score' not in st.session_state:
    st.session_state['initial_score'] = 0
    
with st.sidebar:
    st.title("Settings")
    
    template_option = st.selectbox(
        "Choose Resume Template",
        ("professional", "modern", "attractive")
    )
    
    st.info(f"**{template_option.capitalize()}**: " +
            ("Clean & Traditional"
             if template_option == "professional" else
             "Sleek & Blue"
             if template_option == "modern" else
             "Creative & Bold"))
    
    st.divider()
    st.markdown("### How it works")
    st.markdown(
        """
    1. Upload your current Resume.
    2. Paste the Job Description.
    3. AI optimizes your content.
    4. ATS Score is calculated.
    5. Download polished PDF.
    """
    )
    
st.title("📄 AI Resume & CV Builder")
st.markdown("Optimize your resume for Applicant Tracking Systems (ATS) using AI Agents.")

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Upload Your Resume")
    uploaded_file = st.file_uploader(
        "Upload a PDF, DOCX, TXT, or MD file",
        type=['pdf', 'docx', 'txt', 'md']
    )
    
    with st.expander("Or Paste Resume Text Manually"):
        resume_text_input = st.text_area(
            "Paste your resume content here",
            height=200
        )
        
    st.subheader("2. Job Description")
    job_description = st.text_area(
        "Paste the job description here",
        height=200
    )
    
    # Process uploaded file - always process when a new file is uploaded
    if uploaded_file:
        # Check if this is a new file by comparing name
        if 'last_uploaded_file' not in st.session_state or st.session_state['last_uploaded_file'] != uploaded_file.name:
            temp_path = os.path.join("backend\\data\\sample_resumes", uploaded_file.name)
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            
            with open(temp_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            try:
                extract_text = extract_text_from_file(temp_path)
                st.session_state['original_resume_text'] = extract_text
                st.session_state['last_uploaded_file'] = uploaded_file.name
                st.success("Resume processed successfully!")
            except Exception as e:
                st.error(f"Error processing file: {e}")
                
    elif resume_text_input:
        # Use pasted text if no file uploaded
        st.session_state['original_resume_text'] = resume_text_input
        
        
    if st.button("✨ Optimize Resume",type="primary"):
        if not st.session_state['original_resume_text'] or not job_description.strip():
            st.warning("Please provide both a resume and a job description.")
        else:
            with st.spinner("AI Agents are optimizing your resume... (This may take a minute)"):
                
                initial_analysis = calculate_ats_score(
                    st.session_state['original_resume_text'], 
                    job_description
                )
                st.session_state['initial_score'] = initial_analysis['ats_score']
                
                final_state = run_resume_optimization(
                    st.session_state['original_resume_text'],
                    job_description
                )
                
                st.session_state['optimized_resume'] = final_state['resume_markdown']
                st.session_state['ats_result'] = {
                    "score": final_state['ats_score'],
                    "feedback": final_state['feedback']
                }
                st.rerun()
                
with col2:
    st.subheader("3. Optimization Results")
    
    if st.session_state['ats_result']:
        
        if 'initial_score' in st.session_state:
            c1, c2 = st.columns(2)
            c1.metric("Original Score", f"{st.session_state['initial_score']}%")
            c2.metric("Optimized Score", f"{st.session_state['ats_result']['score']}%", 
                      delta=f"{st.session_state['ats_result']['score'] - st.session_state['initial_score']}%")
        
        score = st.session_state['ats_result']['score']
        
        st.metric(label="ATS Match Score", value=f"{score}/100")
        st.progress(score / 100)
        
        if score < 70:
            st.error("Low match - Consider manual edits below.")
        elif score < 85:
            st.warning("Good match - Nearly there!")
        else:
            st.success("Excellent match - Well done!")
            
        with st.expander("ATS Feedback & Suggestions"):
            st.write("\n".join(st.session_state['ats_result']['feedback']))
            
    if st.session_state['optimized_resume']:
        st.markdown("### Review & Edit Content (Markdown)")
        edited_resume = st.text_area(
            "Make final tweaks here before generating PDF:",
            value=st.session_state['optimized_resume'],
            height=400
        )

        if st.button("📥 Generate & Download PDF",type="primary"):
            timestamp = int(time.time())
            output_filename = f"optimized_resume_{timestamp}.pdf"
            output_dir = "backend/data/generated_pdfs"
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, output_filename)
            
            try:
                generate_pdf(
                    st.session_state['optimized_resume'],
                    template_option,
                    output_path
                )
                with open(output_path, "rb") as f:
                    pdf_data = f.read()
                    
                st.download_button(
                    label="Download PDF",
                    data=pdf_data,
                    file_name=output_filename,
                    mime="application/pdf"
                )
                st.success("PDF generated successfully!")
                
            except Exception as e:
                st.error(f"Error generating PDF: {e}")
    
    else:
        st.info("Upload your resume and click 'Optimize' to see results here.")