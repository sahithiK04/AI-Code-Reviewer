# app.py
import streamlit as st
import os
from dotenv import load_dotenv
from fpdf import FPDF
import io
from review_engine import review_code, generate_unit_tests, analyze_complexity
from github_fetcher import fetch_repo_files, parse_github_url

load_dotenv()
DEFAULT_MODEL = "gpt-4o-mini"

st.set_page_config(page_title="AI Code Reviewer", layout="wide")
st.title("🤖 AI Code Reviewer & Bug Finder")

with st.sidebar:
    st.header("Settings")
    model = st.selectbox("Model", options=[DEFAULT_MODEL, "gpt-3.5-turbo"], index=0)
    temp = st.slider("Temperature", 0.0, 1.0, 0.0)

tab1, tab2, tab3 = st.tabs(["Paste code", "Upload files / zip", "GitHub repo"])

with tab1:
    st.subheader("Paste a single file or function")
    language = st.selectbox("Language", ["python", "javascript", "java", "c++", "go"], index=0)
    code_input = st.text_area("Paste code here", height=300)

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🔍 Review Code (Paste)"):
            if not code_input.strip():
                st.warning("Paste some code first.")
            else:
                with st.spinner("Reviewing..."):
                    review = review_code(code_input, language=language, model=model)
                    st.subheader("Review")
                    st.write(review)

    with col2:
        if st.button("🧪 Generate Unit Tests (Paste)"):
            if not code_input.strip():
                st.warning("Paste some code first.")
            else:
                with st.spinner("Generating tests..."):
                    tests = generate_unit_tests(code_input, language=language, model=model)
                    st.subheader("Unit tests")
                    st.code(tests, language="python")

    with col3:
        if st.button("📈 Analyze Complexity (Paste)"):
            if not code_input.strip():
                st.warning("Paste some code first.")
            else:
                with st.spinner("Analyzing complexity..."):
                    comp = analyze_complexity(code_input, language=language, model=model)
                    st.subheader("Complexity analysis")
                    st.write(comp)

    # Download PDF of the last review
    if 'review' in locals():
        if st.download_button("📥 Download latest review as PDF", data=io.BytesIO(), file_name="review_report.pdf"):
            # generate PDF
            pdf = FPDF()
            pdf.add_page()
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.set_font("Arial", size=12)
            for line in review.split("\n"):
                pdf.multi_cell(0, 6, line)
            pdf_bytes = pdf.output(dest="S").encode("latin-1")
            st.download_button("Download PDF", data=pdf_bytes, file_name="code_review_report.pdf", mime="application/pdf")

# ---------- Upload files / zip ----------
with tab2:
    st.subheader("Upload files (.py/.js) or a zip of a repo")
    uploaded_files = st.file_uploader("Upload one or more code files (or a zip)", accept_multiple_files=True)

    if uploaded_files:
        combined = ""
        for f in uploaded_files:
            if f.type == "application/x-zip-compressed" or f.name.endswith(".zip"):
                import zipfile, io
                z = zipfile.ZipFile(io.BytesIO(f.read()))
                for fileinfo in z.infolist():
                    if fileinfo.filename.endswith((".py", ".js", ".java", ".cpp")):
                        combined += f"\n# FILE: {fileinfo.filename}\n"
                        combined += z.read(fileinfo.filename).decode("utf-8", errors="ignore") + "\n\n"
            else:
                content = f.read().decode("utf-8", errors="ignore")
                combined += f"\n# FILE: {f.name}\n{content}\n\n"

        if combined.strip():
            if st.button("🔍 Review Uploaded Files"):
                with st.spinner("Reviewing uploaded files..."):
                    review = review_code(combined, language="python", model=model)
                    st.subheader("Review")
                    st.write(review)

# ---------- GitHub repo ----------
with tab3:
    st.subheader("Scan a public GitHub repo (optional, limited files)")
    repo_url = st.text_input("GitHub repo URL (e.g. https://github.com/owner/repo)")
    max_files = st.number_input("Max files to fetch", value=10, step=1, min_value=1, max_value=100)

    if st.button("Fetch and Review GitHub Repo"):
        if not repo_url.strip():
            st.warning("Enter a GitHub repo URL.")
        else:
            try:
                owner, repo = parse_github_url(repo_url)
                st.info(f"Fetching up to {max_files} files from {owner}/{repo}...")
                files = fetch_repo_files(owner, repo, max_files=max_files)
                combined = ""
                for path, text in files:
                    combined += f"\n# FILE: {path}\n{text}\n\n"
                if combined.strip():
                    with st.spinner("Running review on fetched files..."):
                        review = review_code(combined, language="python", model=model)
                        st.subheader("Review")
                        st.write(review)
                else:
                    st.warning("No supported files found.")
            except Exception as e:
                st.error(f"Error: {e}")

st.markdown("---")
st.caption("Tip: Use model gpt-3.5-turbo if you don't have access to gpt-4.")
