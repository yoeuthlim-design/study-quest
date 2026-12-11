from game_map import show_game_header, show_game_map
import streamlit as st
from docx import Document


# -----------------------------
# PAGE SETTINGS
# -----------------------------

st.set_page_config(
    page_title="Study Quest",
    page_icon="🤖",
    layout="wide"
)


# -----------------------------
# BACKGROUND DESIGN
# -----------------------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #E9DDFB, #DCEBFF, #F5E9FF);
}

h2, h3 {
    color: #59458A;
}

.stMarkdown p {
    color: #41415B;
}

.stAlert {
    background-color: #F5F0FF;
    border-radius: 15px;
}

.block-container {
    padding-top: 1.1rem;
    padding-bottom: 1rem;
    max-width: 1200px;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# TOP HEADER + MISSION SHORTCUTS
# -----------------------------

show_game_header()


# -----------------------------
# UPLOAD STUDY NOTES
# -----------------------------

st.markdown("### 📚 Upload Your Study Notes")

uploaded_file = st.file_uploader(
    "Choose your Word document",
    type=["docx"],
    key="study_notes_upload"
)

notes = ""

if uploaded_file is not None:
    try:
        document = Document(uploaded_file)
        notes = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

        if notes.strip():
            st.success("Your notes have been uploaded!")
            with st.expander("📖 View Your Notes"):
                st.text_area(
                    "Document content:",
                    notes,
                    height=180,
                    disabled=True
                )
        else:
            st.warning("Your document appears to be empty.")
    except Exception as error:
        st.error(f"I couldn't read that Word document. Please try another .docx file. Details: {error}")


# -----------------------------
# FANTASY KINGDOM / MISSION
# -----------------------------

show_game_map(notes, show_header=False)
