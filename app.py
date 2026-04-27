import streamlit as st
from frontend.main_app import render_main_app
from frontend.chat_interface import render_chat_interface

st.set_page_config(
    page_title="Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Hide default Streamlit header/footer for a cleaner look
st.markdown("""
    <style>
    #MainMenu { visibility: hidden; }
    footer     { visibility: hidden; }
    header     { visibility: hidden; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    </style>
""", unsafe_allow_html=True)


def main():
    with st.sidebar:
        st.image("resume_analyzer_logo.png", width=140)
        st.markdown("---")

    col1, col2 = st.columns([3, 2])

    with col1:
        render_main_app()

    with col2:
        render_chat_interface()


if __name__ == "__main__":
    main()