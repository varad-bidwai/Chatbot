import streamlit as st
import tempfile
import zipfile
import os
from modules.readme_generator import ReadmeGenerator
from modules.docstring_generator import DocstringGenerator
from modules.tutorial_generator import TutorialGenerator
from modules.suggestion_generator import ChangeSuggester
from modules.dependency_analyzer import DependencyAnalyzer
from utils.gemini_wrapper import GeminiLLM

def run_app():
    st.set_page_config(page_title="LLM Code Assistant", layout="wide")
    st.title("🤖 LLM Code Assistant Agent")

    uploaded_file = st.file_uploader("Upload a Python project as .zip", type="zip")
    st.markdown("---")

    st.subheader("Select Modules to Run")
    run_docstrings = st.checkbox("🧾 Generate Docstrings")
    run_readme = st.checkbox("📘 Create README")
    run_tutorials = st.checkbox("📚 Create Tutorials")
    run_suggestions = st.checkbox("💡 Suggest Code Changes")
    run_dependencies = st.checkbox("📊 Generate Dependency Chart")



    if st.button("🚀 Run Agent"):
        if uploaded_file is None:
            st.error("Please upload a Python project zip file first.")
        else:
            st.success("Modules selected. Processing will begin here.")

            with tempfile.TemporaryDirectory() as tmpdir:
                zip_path = os.path.join(tmpdir, "project.zip")
                with open(zip_path, "wb") as f:
                    f.write(uploaded_file.read())

                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(tmpdir)

                project_root = tmpdir

                # DOCSTRING GENERATION
                if run_docstrings:
                    st.subheader("🧾 Docstring Updates")
                    llm = GeminiLLM(api_key=os.getenv("GEMINI_API_KEY", "your-api-key"))
                    doc_gen = DocstringGenerator(llm)
                    updated_files = doc_gen.process_project(project_root)

                    for file_path, updated_code in updated_files.items():
                        filename = os.path.basename(file_path)
                        with open(file_path, "r", encoding="utf-8") as f:
                            original_code = f.read()

                        st.markdown(f"#### 📄 {filename}")
                        with st.expander("🔍 Original Code"):
                            st.code(original_code, language="python")
                        with st.expander("📝 Code with Docstrings"):
                            st.code(updated_code, language="python")

                    # === Prepare ZIP for Download ===
                    st.markdown("---")
                    st.subheader("📦 Download Modified Files")

                    import shutil

                    modified_dir = os.path.join(tmpdir, "modified_project")
                    os.makedirs(modified_dir, exist_ok=True)

                    # Save updated files
                    for file_path, updated_code in updated_files.items():
                        rel_path = os.path.relpath(file_path, project_root)
                        save_path = os.path.join(modified_dir, rel_path)
                        os.makedirs(os.path.dirname(save_path), exist_ok=True)
                        with open(save_path, "w", encoding="utf-8") as f:
                            f.write(updated_code)

                    zip_output_path = os.path.join(tmpdir, "modified_project.zip")
                    shutil.make_archive(zip_output_path.replace(".zip", ""), 'zip', modified_dir)

                    with open(zip_output_path, "rb") as f:
                        st.download_button("⬇️ Download Modified Project", f.read(), file_name="modified_project.zip")

                # README GENERATION
                if run_readme:
                    llm = GeminiLLM(api_key=os.getenv("GEMINI_API_KEY", "your-api-key"))
                    readme_gen = ReadmeGenerator(llm, template_path="templates/readme_template.md.j2")
                    readme_content = readme_gen.generate(project_root)

                    st.subheader("📘 Generated README:")
                    st.code(readme_content, language="markdown")

                    # Save README temporarily for download
                    readme_path = os.path.join(project_root, "README.md")
                    with open(readme_path, "w", encoding="utf-8") as f:
                        f.write(readme_content)

                    with open(readme_path, "rb") as f:
                        st.download_button("📥 Download README.md", f, file_name="README.md", mime="text/markdown")


                # TUTORIAL GENERATION
                if run_tutorials:
                    st.subheader("📚 Tutorials Generated")

                    llm = GeminiLLM(api_key=os.getenv("GEMINI_API_KEY", "your-api-key"))
                    tutorial_gen = TutorialGenerator(llm, template_dir="templates")

                    tutorial_path, all_summaries, project_summary = tutorial_gen.generate_for_directory(project_root)

                    st.markdown("### 🧠 Project Overview")
                    st.markdown(project_summary)

                    for summary in all_summaries:
                        st.markdown(f"### 📄 {summary['path']}")
                        st.markdown(summary["summary"])

                    with open(tutorial_path, "rb") as f:
                        st.download_button("📥 Download Full Tutorial", f, file_name="main_tutorial.md", mime="text/markdown")


                
                # CHANGE SUGGESTIONS
                if run_suggestions:
                    st.subheader("💡 Suggested Improvements")

                    llm = GeminiLLM(api_key=os.getenv("GEMINI_API_KEY", "your-api-key"))
                    suggester = ChangeSuggester(llm)

                    all_suggestions = suggester.suggest_for_project(project_root)

                    for rel_path, suggestion in all_suggestions:
                        st.markdown(f"### 📄 {rel_path}")
                        st.markdown(suggestion)
                

                if run_dependencies:
                    st.subheader("📈 File Dependency Graph")

                    llm = GeminiLLM(api_key=os.getenv("GEMINI_API_KEY", "your-api-key"))
                    dep_gen = DependencyAnalyzer(llm)
                    raw_import_map = dep_gen.build_import_map(project_root)
                    mermaid_code = dep_gen.generate_dependency_flowchart(raw_import_map)

                    st.markdown("### 📄 Flowchart of Internal Dependencies")
                    st.markdown(mermaid_code)
