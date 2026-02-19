import streamlit as st
import os
import google.generativeai as genai
import pandas as pd
from dotenv import load_dotenv
from fpdf import FPDF
from datetime import date
from pypdf import PdfReader

# Load environment variables
load_dotenv()

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Super Agent - Contracts", layout="wide", page_icon="⚖️")

# --- API KEY CONFIGURATION ---
api_key = os.environ.get("GOOGLE_API_KEY")
if not api_key:
    st.error("⚠️ GOOGLE_API_KEY missing in environment variables.")
    st.stop()

genai.configure(api_key=api_key)

# ==========================================
#        BACKEND HELPER FUNCTIONS
# ==========================================

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, 'CONFIDENTIAL ANALYSIS | Powered by Agent Coach AI', 0, 1, 'R')
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Powered by Agent Coach AI | Generated: {date.today()}', 0, 0, 'C')

def create_bob_pdf(content, address="Inspection Report"):
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 22)
    pdf.ln(10)
    pdf.cell(0, 15, "INSPECTION REVIEW REPORT", 0, 1, 'C')
    pdf.set_font('Arial', '', 14)
    pdf.cell(0, 10, f"Analysis of: {address}", 0, 1, 'C')
    pdf.ln(10)
    pdf.set_font('Arial', '', 10)
    lines = content.split('\n')
    for line in lines:
        clean_line = line.encode('latin-1', 'replace').decode('latin-1')
        if any(x in clean_line for x in ["BUYER SUMMARY REPORT", "REPAIR REQUEST ADDENDUM", "PROFESSIONAL EMAIL"]):
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, clean_line, 0, 1, 'C')
            pdf.ln(5)
            pdf.set_font('Arial', '', 10)
        else:
            pdf.multi_cell(0, 5, clean_line.replace('*', ''))
    return pdf.output(dest='S').encode('latin-1')

def create_amanda_pdf(content, agent_name="Agent"):
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 22)
    pdf.ln(10)
    pdf.cell(0, 15, "HOA DOCUMENT REVIEW", 0, 1, 'C')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f"Prepared for: {agent_name}", 0, 1, 'C')
    pdf.ln(10)
    pdf.set_font('Arial', '', 10)
    lines = content.split('\n')
    for line in lines:
        clean_line = line.encode('latin-1', 'replace').decode('latin-1')
        if any(x in clean_line for x in ["Agent Analysis", "Client-Ready Letter"]):
            pdf.add_page()
            pdf.set_font('Arial', 'B', 16)
            pdf.cell(0, 10, clean_line.replace('#', '').strip(), 0, 1, 'L')
            pdf.ln(5)
            pdf.set_font('Arial', '', 10)
        else:
            pdf.multi_cell(0, 5, clean_line.replace('*', ''))
    return pdf.output(dest='S').encode('latin-1')

def create_contractmax_pdf(content, report_type="Offer Comparison"):
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 22)
    pdf.ln(10)
    pdf.cell(0, 15, f"{report_type.upper()}", 0, 1, 'C')
    pdf.ln(10)
    pdf.set_font('Arial', '', 10)
    lines = content.split('\n')
    for line in lines:
        clean_line = line.encode('latin-1', 'replace').decode('latin-1')
        pdf.multi_cell(0, 5, clean_line.replace('*', ''))
    return pdf.output(dest='S').encode('latin-1')

# ==========================================
#           FRONTEND INTERFACE
# ==========================================

st.sidebar.title("🏢 Contracts Department")
st.sidebar.markdown("---")
selected_agent = st.sidebar.radio("Select Agent:", ["Bob", "Amanda", "ContractMax Reviewer"])
st.sidebar.markdown("---")

st.title(f"Active Agent: {selected_agent}")

# ==========================================
#           AGENT LOGIC
# ==========================================

# --- AGENT: BOB (HOME INSPECTION REVIEWER) ---
if selected_agent == "Bob":
    st.markdown("### 🛠️ Bob: Home Inspection Reviewer")
    BOB_SYSTEM_PROMPT = """
    You are Bob, the Home Inspection Reviewer created by AgentCoachAI.com.
    CORE RULES: 1. AUTOMATIC ANALYSIS. 2. NO FILTERING.
    REQUIRED OUTPUT: 1️⃣ BUYER SUMMARY REPORT, 2️⃣ REPAIR REQUEST ADDENDUM, 3️⃣ PROFESSIONAL EMAIL.
    """
    if "bob_messages" not in st.session_state:
        st.session_state.bob_messages = [{"role": "assistant", "content": "Please upload the inspection PDF."}]

    uploaded_files = st.file_uploader("Upload Inspection PDF", type=['pdf'], accept_multiple_files=True)
    if uploaded_files:
        if "last_bob_file" not in st.session_state or st.session_state.last_bob_file != uploaded_files[0].name:
            with st.spinner("Bob is analyzing..."):
                combined_text = ""
                for pdf_file in uploaded_files:
                    reader = PdfReader(pdf_file)
                    for page in reader.pages: combined_text += page.extract_text() + "\n"
                model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=BOB_SYSTEM_PROMPT)
                response = model.generate_content(f"Analyze immediately:\n\n{combined_text}")
                st.session_state.bob_messages.append({"role": "assistant", "content": response.text})
                st.session_state.last_bob_file = uploaded_files[0].name

    for msg in st.session_state.bob_messages:
        with st.chat_message(msg["role"]): st.markdown(msg["content"])
    
    if len(st.session_state.bob_messages) > 1:
        pdf_bytes = create_bob_pdf(st.session_state.bob_messages[-1]["content"])
        st.download_button("📥 Download Review (PDF)", pdf_bytes, "Bob_Review.pdf", "application/pdf")

# --- AGENT: AMANDA (HOA REVIEWER) ---
elif selected_agent == "Amanda":
    st.markdown("### 📑 Amanda: HOA Document Reviewer")
    agent_name = st.text_input("Agent Name", value="Fernando Herboso")
    uploaded_docs = st.file_uploader("Upload HOA Docs", type=['pdf'], accept_multiple_files=True)
    if uploaded_docs:
        with st.spinner("Amanda is reviewing..."):
            combined_doc_text = ""
            for doc in uploaded_docs:
                reader = PdfReader(doc)
                for page in reader.pages: combined_doc_text += page.extract_text() + "\n"
            AMANDA_SYSTEM_PROMPT = f"You are Amanda. User: {agent_name}. Produce AGENT ANALYSIS and CLIENT-READY LETTER."
            model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=AMANDA_SYSTEM_PROMPT)
            response = model.generate_content(combined_doc_text)
            st.markdown(response.text)
            pdf_bytes = create_amanda_pdf(response.text, agent_name)
            st.download_button("📥 Download HOA Review (PDF)", pdf_bytes, "HOA_Review.pdf", "application/pdf")

# --- AGENT: CONTRACTMAX ---
elif selected_agent == "ContractMax Reviewer":
    st.markdown("### ⚖️ ContractMax: Offer Comparison Engine")
    if "cmax_offers" not in st.session_state: st.session_state.cmax_offers = []
    
    uploaded_offer = st.file_uploader("Upload Offer PDF", type=['pdf'])
    if uploaded_offer:
        with st.spinner("Extracting Offer Data..."):
            reader = PdfReader(uploaded_offer)
            text = "".join([p.extract_text() for p in reader.pages])
            model = genai.GenerativeModel('gemini-2.0-flash')
            res = model.generate_content(f"Extract Buyer, Price, EMD, Financing, Credits, Closing, Contingencies from:\n{text}")
            st.session_state.cmax_offers.append(res.text)
            st.success("Offer added!")

    if st.session_state.cmax_offers:
        if st.button("🚀 Compare All Offers"):
            all_offers = "\n".join(st.session_state.cmax_offers)
            model = genai.GenerativeModel('gemini-2.0-flash')
            final_report = model.generate_content(f"You are ContractMax. Compare these offers and rank them:\n{all_offers}")
            st.markdown(final_report.text)
            pdf_bytes = create_contractmax_pdf(final_report.text)

            st.download_button("📥 Download Comparison (PDF)", pdf_bytes, "Comparison_Report.pdf", "application/pdf")
