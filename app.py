from openai import OpenAI, OpenAIError
import streamlit as st
from dotenv import load_dotenv
import os
import json
import shelve
import unicodedata
from fpdf import FPDF # type: ignore
import base64
# from prompts.coursify_prompt import COURSIFY_PROMPT
from prompts.tabler_prompt import TABLER_PROMPT
from prompts.dictator_prompt import DICTATOR_PROMPT
from prompts.quizzy_prompt import QUIZZY_PROMPT


def generate_pdf(content, filename):
    content = unicodedata.normalize('NFKD', content).encode('ascii', 'ignore').decode('ascii')
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 12)
    pdf.multi_cell(0, 10, content)
    pdf.output(filename, 'F')
    return pdf

# Customizing the page configuration
st.set_page_config(
    page_title="Resilient Researcher",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

load_dotenv()

st.title("Resilient Researcher 🔍")

USER_AVATAR = "👤"
BOT_AVATAR = "🤖"

try:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise OpenAIError("Please provide OPENAI_API_KEY")
    client = OpenAI(api_key=api_key)
except OpenAIError as e:
    st.error(str(e))

# Ensure openai_model is initialized in session state
if "openai_model" not in st.session_state:
    st.session_state["openai_model"] = "gpt-3.5-turbo"

# Load chat history from shelve file
def load_chat_history():
    with shelve.open("chat_history") as db:
        return db.get("messages", [])

# Save chat history to shelve file
def save_chat_history(messages):
    with shelve.open("chat_history") as db:
        db["messages"] = messages

# Initialize or load chat history
if "messages" not in st.session_state:
    st.session_state.messages = load_chat_history()

# Sidebar with a button to delete chat history
with st.sidebar:
    if st.button("Delete Chat History"):
        st.session_state.messages = []
        save_chat_history([])

# Example of using columns for advanced layouts
col1, col2 = st.columns(2)

col1, col_divider, col2 = st.columns([3.0,0.1,7.0])

with col1:
    st.header("Research Parameters 📋")
    # Interactive widgets for research details
    topic_name = st.text_input("Research Topic")
    domain = st.selectbox(
        "Domain",
        ["Academic", "Technical", "Business", "Scientific", "Creative"]
    )
    research_depth = st.radio(
        "Research Depth",
        ["Overview", "In-depth", "Comprehensive"]
    )
    num_sections = st.slider(
        "No. of Sections",
        min_value=1, max_value=10
    )
    research_focus = st.text_input("Specific Focus/Question")

    # Save widget states in session_state
    st.session_state.topic_name = topic_name
    st.session_state.domain = domain
    st.session_state.research_depth = research_depth
    st.session_state.num_sections = num_sections
    st.session_state.research_focus = research_focus



    button1, button2 = st.columns([1, 0.8])
    with button1:
        generate_button = st.button("Generate Research Outline", help="Click me to generate research outline!🔍")
    with button2:
        if "pdf" in st.session_state:
            new_research_button = st.button("Start a New Research", help="Click me to start a new research!💡")
            if new_research_button:
                st.session_state.topic_name = ""
                st.session_state.domain = ""
                st.session_state.research_depth = ""
                st.session_state.num_sections = 1
                st.session_state.research_focus = ""
                st.session_state.pdf = False
                st.experimental_rerun()
                
    


with col2:
    st.header("Generated Course Content 📝")
    # Display the generated content here
    if generate_button and "pdf" not in st.session_state:
        # Include user selections in the message history
        user_selections = f"Course Name: {course_name}\nTarget Audience Edu Level: {target_audience_edu_level}\nDifficulty Level: {difficulty_level}\nNo. of Modules: {num_modules}\nCourse Duration: {course_duration}\nCourse Credit: {course_credit}"
        st.session_state.messages.append({"role": "user", "content": user_selections})

        PROMPT=f"You are Prompter, the world's best Prompt Engineer. I am using another GenAI tool, Tabler, that helps in generating a course outline for trainers and professionals for the automated course content generation for their courses. Your job is to strictly use the only following inputs: 1) Course Name: {course_name} 2) Target Audience Edu Level: {target_audience_edu_level} 3) Course Difficulty Level: {difficulty_level} 4) No. of Modules: {num_modules} 5) Course Duration: {course_duration} 6) Course Credit: {course_credit}.  to generate a prompt for Tabler so that it can produce the best possible outputs. The prompt that you generate must be comprehensive and strictly follow the above given inputs and also mention the given inputs in the prompt you generate. Moreover, it is your job to also identify if the course name is appropriate and not gibberish."

        response = client.chat.completions.create(
            model=st.session_state["openai_model"],
            messages=[
                {"role": "system", "content": PROMPT},
            ]
        )
        generated_prompt = response.choices[0].message.content
        # st.success("Prompt generated successfully!")
        # st.write(generated_prompt)
        
        
        with st.spinner("Generating course outline..."):
            response = client.chat.completions.create(
                model=st.session_state["openai_model"],
                messages=[
                    {"role": "system", "content": TABLER_PROMPT},
                    {"role": "user", "content": generated_prompt},
                ]
            )
            Course_outline = response.choices[0].message.content
            st.success("Course outline generated successfully!")

            # with st.expander("Course Outline"):
            #     st.write(Course_outline)

            st.session_state['course_outline'] = Course_outline
            st.session_state['buttons_visible'] = True

    
    if 'course_outline' in st.session_state and "pdf" not in st.session_state:
        with st.expander("Course Outline"):
            st.write(st.session_state['course_outline'])

        if 'buttons_visible' in st.session_state and st.session_state['buttons_visible']:
            button1, button2 = st.columns([1, 2])
            with button1:
                complete_course_button = st.button("Looks cool. Generate complete course!", help="Click me to generate complete course!😍")
            with button2:
                modifications_button = st.button("Wai wait..!, I need to make some modifications", help="Click me to modify the course outline!🧐")

            # Handle button actions
            if complete_course_button:
                st.session_state['complete_course'] = True
                st.session_state['modifications'] = False
            elif modifications_button:
                st.session_state['modifications'] = True
                st.session_state['complete_course'] = False

            if 'complete_course' in st.session_state and st.session_state['complete_course']:
                with st.spinner("Generating complete course..."):
                    response = client.chat.completions.create(
                        model=st.session_state["openai_model"],
                        messages=[
                            {"role": "system", "content": DICTATOR_PROMPT},
                            {"role": "user", "content": st.session_state['course_outline']},
                        ]
                    )
                    Dict = response.choices[0].message.content
                    # st.success("DICTator is here!")
                    # st.write(Dict)

                    
                    module_lessons = json.loads(Dict)
                    # st.write(module_lessons)

                    for module_name in module_lessons:
                        module_content = ""

                        for lesson_name in module_lessons[module_name]:
                            module_lesson_prompt =f"""You are Coursify, an AI assistant specialized in generating high-quality educational content for online courses. Your knowledge spans a wide range of academic and professional domains, allowing you to create in-depth and engaging material on any given topic. For this task, you will be generating detailed content for the lesson '{lesson_name}' which is part of the module '{module_name}' in the course '{course_name}'. Your goal is to provide a comprehensive and learner-friendly exploration of this specific topic, covering all relevant concepts, theories, and practical applications, as if you were an experienced instructor teaching the material.

                            To ensure the content is effective and aligns with best practices in instructional design, you will follow Bloom's Taxonomy approach. This means structuring the material in a way that progressively builds learners' knowledge and skills, starting from foundational concepts and working up to higher-order thinking and application. Your response should be verbose, with in-depth explanations, multiple examples, and a conversational tone that mimics an instructor's teaching style.

                            The structure of your response should include (but NOT limited to) the following elements:

                            1) Introduce the topic and provide context, explaining its relevance and importance within the broader course and domain, as an instructor would do in a classroom setting.
                            2) Define and clarify key terms, concepts, and principles related to the topic, with detailed explanations, analogies, and examples to aid comprehension.
                            3) Present thorough, step-by-step explanations of the concepts, using real-world scenarios, visual aids, and analogies to ensure learners grasp the material.
                            4) Discuss real-world applications, case studies, or scenarios that demonstrate the practical implications of the topic, drawing from industry best practices and authoritative sources.
                            5) Incorporate interactive elements, such as reflective questions, exercises, or problem-solving activities, to engage learners and reinforce their understanding, as an instructor would do in a classroom.
                            6) Seamlessly integrate relevant tangential concepts or background information as needed to provide a well-rounded learning experience, ensuring learners have the necessary foundational knowledge.
                            7) Maintain a conversational, approachable tone while ensuring accuracy and depth of content, as if you were an experienced instructor teaching the material.

                            Remember, the goal is to create a comprehensive and self-contained learning resource on the specified topic, with the level of detail and instructional quality that one would expect from an expert instructor. Your output should be formatted using Markdown for clarity and easy integration into course platforms.
                            Note: Add a blank line at the end of the course content.
                            Make sure the content generated is easily convertible to a sensible using HTML Tags.
                            """
                            with st.spinner(f"Generating content for {module_name}, {lesson_name}"):
                                response = client.chat.completions.create(
                                    model=st.session_state["openai_model"],
                                    messages=[
                                        {"role": "system", "content": module_lesson_prompt},
                                        # {"role": "user", "content": st.session_state['course_outline']},
                                    ]
                                )
                                complete_course = response.choices[0].message.content
                                st.success(f"Generated content for {module_name}, {lesson_name}")

                                with st.expander("Click to view!"):
                                    st.write(complete_course)
                                
                                module_content +=  complete_course + "\n"*2
                            summary_prompt_final = QUIZZY_PROMPT + full_research_content
                        with st.spinner(f"Generating summary for {section_name}"):
                            res = client.chat.completions.create(
                                model=st.session_state["openai_model"],
                                messages=[
                                    {"role": "system", "content": summary_prompt_final},
                                    # {"role": "user", "content": st.session_state['research_outline']},
                                ]
                            )
                            summary = res.choices[0].message.content

                            st.success(f"Summary for {section_name} generated.")
                            with st.expander("Click to view!"):
                                st.write(quiz_questions)

                            if "pdf" not in st.session_state:
                                complete_course_content = module_content + "\n\n" + quiz_questions
                                st.session_state.pdf = generate_pdf(complete_course_content, "course.pdf")
                                b64 = base64.b64encode(st.session_state.pdf.output(dest="S").encode('latin1')).decode()
                                st.success("Your PDF file is ready!")

                            button_label = "Download PDF"
                            st.download_button(label=button_label, data=b64, file_name="course.pdf", mime="application/pdf", key="download_pdf_button")
                                    

                        break

                
            elif 'modifications' in st.session_state:
                modifications = st.text_input("Please enter the modifications you'd like to make:")
                if modifications:
                    st.session_state.modifications = modifications
                    Mod = f""" I have provided you with the "research outline" and "modifications". Your task is to modify the existing research outline using modifications provided, and give complete modified research outline as the output. 
                    modifications:
                    {st.session_state.modifications} 
                    research outline:
                    {st.session_state['research_outline']}"""

                    response = client.chat.completions.create(
                        model=st.session_state["openai_model"],
                        messages=[
                            {"role": "system", "content": TABLER_PROMPT},
                            {"role": "user", "content": Mod},
                        ]
                    )
                    Mod_RO = response.choices[0].message.content

                    with st.spinner("Conducting full research with the specified modifications..."):
                        response = client.chat.completions.create(
                            model=st.session_state["openai_model"],
                            messages=[
                                {"role": "system", "content": DICTATOR_PROMPT},
                                {"role": "user", "content": Mod_RO},
                            ]
                        )
                        Research_Dict = response.choices[0].message.content

                        section_content_map = json.loads(Research_Dict)

                        for section_name in section_content_map:
                            full_research_content = ""

                            for subsection_name in section_content_map[section_name]:
                                section_subsection_prompt =f"""You are a specialized Researcher assistant. Your goal is to generate high-quality, deeply researched content for the subsection '{subsection_name}' which is part of the section '{section_name}' in the research topic '{topic_name}'.
                                
                                Your goal is to provide a comprehensive and scholarly exploration of this specific topic, covering all relevant concepts, arguments, and practical implications, as if you were an expert researcher writing a report.
                                
                                Structure your response with:
                                1) Introduction to the subsection topic and its context.
                                2) In-depth analysis of concepts and evidence.
                                3) Integration of diverse perspectives and critical evaluation.
                                4) References to methodology, data, or theoretical frameworks.
                                5) Synthesis and implications.

                                Use Markdown for clarity.
                                """
                                with st.spinner(f"Generating content for {section_name}, {subsection_name}"):
                                    response = client.chat.completions.create(
                                        model=st.session_state["openai_model"],
                                        messages=[
                                            {"role": "system", "content": section_subsection_prompt},
                                        ]
                                    )
                                    complete_section = response.choices[0].message.content
                                    st.success(f"Generated content for {section_name}, {subsection_name}")

                                    with st.expander("Click to view!"):
                                        st.write(complete_section)
                                    
                                    full_research_content +=  complete_section + "\n"*2
                            
                            # Generate summary/conclusions for the section
                            summary_prompt = f"Summarize and provide key takeaways for the section '{section_name}' based on the content generated: {full_research_content}"
                            with st.spinner(f"Generating summary for {section_name}"):
                                res = client.chat.completions.create(
                                    model=st.session_state["openai_model"],
                                    messages=[
                                        {"role": "system", "content": summary_prompt},
                                    ]
                                )
                                summary = res.choices[0].message.content

                                st.success(f"Summary for {section_name} generated.")
                                with st.expander("Click to view summary!"):
                                    st.write(summary)

                                if "pdf" not in st.session_state:
                                    complete_report_content = full_research_content + "\n\n" + summary
                                    st.session_state.pdf = generate_pdf(complete_report_content, "research_report.pdf")
                                    b64 = base64.b64encode(st.session_state.pdf.output(dest="S").encode('latin1')).decode()
                                    st.success("Your PDF report is ready!")

                                button_label = "Download PDF Report"
                                st.download_button(label=button_label, data=b64, file_name="research_report.pdf", mime="application/pdf", key="download_pdf_button", help="Click me to download PDF Report 😌")

                            break



    else:
        st.write("Your generated content will appear here.")

# Save chat history after each interaction
save_chat_history(st.session_state.messages)
