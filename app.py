import os
import google.generativeai as genai
import streamlit as st

from wordextractor import doc_text_extractor
from pdfextractor import text_extractor
from image2text import extract_text_image

# Configure GenAI
gemini_key = os.getenv("Google_api_key1")

if not gemini_key:
    st.error("Google API key not found in environment variables")
    st.stop()

genai.configure(api_key=gemini_key)

model = genai.GenerativeModel(
    model_name="gemini-2.5-flash-lite",
    generation_config={"temperature": 0.9}
)

# Sidebar UI
st.sidebar.title("UPLOAD YOUR NOTES")
st.sidebar.subheader("Only upload Images, PDFs and DOCX files")

user_file = st.sidebar.file_uploader(
    "Upload Here",
    type=["pdf", "docx", "png", "jpeg", "jpg", "jfif"]
)

if user_file:
    st.sidebar.success("File Uploaded Successfully")

    if user_file.type == "application/pdf":
        user_text = pdf_text_extractor(user_file)

    elif user_file.type in [
        "image/png",
        "image/jpeg",
        "image/jpg",
        "image/jfif"
    ]:
        user_text = extract_text_image(user_file)

    elif user_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
        user_text = word_text_extractor(user_file)

    else:
        st.sidebar.error("Enter the correct file format")


# Let's create the main page
st.markdown(
    """
    <h1 style="
        font-size:52px;
        font-weight:700;
        display:inline-block;
    ">
        <span style="color:#FFD41D;">MoM Generator:</span>
        <span style="color:#5C3E94;"> AI-Powered Meeting Minutes</span>
    </h1>
    """,
    unsafe_allow_html=True
)
st.markdown(
    "#### This application converts notes into clear, structured, and generalized minutes of meetings."
)
st.write('''
Follow the steps:
1. Upload the notes in PDF, DOCX or Image format in the sidebar.
2. Click 'Generate' to generate the MoM.
''')

if st.button('Generate'):
    with st.spinner('Please wait...'):
        prompt = f'''
        <Role> You are an expert in writing and formating minutes of meetings.
        <Goal> Create minutes of meetings from the notes that the user has provided. 
        <Context> The user has provided some rough notes as text. Here are the notes: {user_text}
        <Format> The output must follow the below format:
        * Title: Assume the title of the meeting.
        * Agenda: Assume agenda of the meeting.
        * Attendees: Name of the attendees (If name of the attendees is not there keep it NA)
        * Date and Place: Date and the place of the meeting (If not provided, keep it Online)
        * Body: The body should follow the following sequence of points -
            * Key points discussed.
            * Highlight any decision that has been taken. 
            * Mention Actionable Items.
            * Mention any deadline if discussed. 
            * Mention next meeting date if discussed.
            * Add a 2-3 line of summary.
        <Instruction>
        * Use bullet points and highlight the important keywords by making them bold.
        * Generate the output in docx format.
        * Dont add any of your extra words.
        '''

        response = model.generate_content(prompt)
        st.write(response.text)

        if st.download_button(label='DOWNLOAD',data=response.text,file_name='mom_generated.txt',mime='text/plain'):
            st.success('You File Has Been Downloaded')
