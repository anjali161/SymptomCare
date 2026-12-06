import uuid
import streamlit as st
import pandas as pd
import joblib
from datetime import datetime, timezone
from supabase_rest import signup, login, logout, save_prediction, save_chat_message, get_prediction_history, get_profile, save_profile,get_chat_history,get_chat_conversations
from gemini_rest import get_gemini_response

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SymptomCare | Healthcare Assistant",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM CSS - SAGE & TEAL HEALTHCARE THEME
# =====================================================

st.markdown("""
<style>

/* Overall page */
.stApp {
    background-color: #F0F7F5 !important;
    color: #263D3D !important;
}

[data-testid="stAppViewContainer"] {
    background-color: #F0F7F5 !important;
}

[data-testid="stHeader"] {
    background-color: transparent !important;
}

/* Main content spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

/* Text visibility */
html, body, p, label, li,
.stMarkdown, .stMarkdown p,
[data-testid="stWidgetLabel"] {
    color: #263D3D !important;
}

/* Headings */
h1, h2, h3, h4 {
    color: #155D60 !important;
    font-weight: 750 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #DCEBE6 !important;
    border-right: 1px solid #C8DDD6;
}

[data-testid="stSidebar"] * {
    color: #174F50 !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background-color: transparent;
    border-radius: 9px;
    padding: 7px;
}

/* Main hero section */
.hero {
    background: linear-gradient(120deg, #DCEFE9, #EAF5F1);
    border: 1px solid #C8E1D9;
    border-radius: 22px;
    padding: 35px;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 39px;
    color: #145C60 !important;
    margin-bottom: 8px;
}

.hero p {
    font-size: 17px;
    color: #52716E !important;
    margin-bottom: 0;
}

/* White cards */
.info-card {
    background-color: #FFFFFF;
    border: 1px solid #D8E8E2;
    border-radius: 17px;
    padding: 23px;
    min-height: 145px;
    box-shadow: 0 4px 15px rgba(30, 75, 68, 0.06);
    margin-bottom: 15px;
}

.info-card h3 {
    color: #17666A !important;
    font-size: 19px;
    margin-bottom: 10px;
}

.info-card p {
    color: #607875 !important;
    font-size: 14px;
}

/* Section heading */
.section-heading {
    color: #155D60;
    font-size: 25px;
    font-weight: 750;
    margin-top: 25px;
    margin-bottom: 15px;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D8E8E2 !important;
    border-radius: 15px !important;
    padding: 18px !important;
    box-shadow: 0 4px 15px rgba(30, 75, 68, 0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #155D60 !important;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #176C70 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 650 !important;
    min-height: 43px;
}

.stButton > button p,
.stFormSubmitButton > button p {
    color: #FFFFFF !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #105357 !important;
    border: none !important;
}

/* Inputs */
input, textarea {
    background-color: #FFFFFF !important;
    color: #263D3D !important;
    border-color: #B8D2CA !important;
}

input::placeholder,
textarea::placeholder {
    color: #718A85 !important;
}

/* Select and multiselect */
[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #263D3D !important;
    border-color: #B8D2CA !important;
}

[data-baseweb="tag"] {
    background-color: #D8EEE6 !important;
}

[data-baseweb="tag"] span {
    color: #155D60 !important;
}

/* Dropdown options */
[role="listbox"],
[role="option"] {
    background-color: #FFFFFF !important;
    color: #263D3D !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #D8E8E2 !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: #155D60 !important;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 12px !important;
}

/* Divider */
hr {
    border-color: #D2E3DD !important;
}

/* Footer */
.footer {
    color: #718A85 !important;
    text-align: center;
    font-size: 13px;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# USER AUTHENTICATION
# =====================================================
import requests
if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.access_token:

    st.markdown("""
    <div class="hero">
        <h1>🩺 Welcome to SymptomCare</h1>
        <p>Sign in or create an account to continue.</p>
    </div>
    """, unsafe_allow_html=True)

    auth_mode = st.radio(
        "Choose an option",
        ["Login", "Create Account"],
        horizontal=True
    )

    with st.form("authentication_form"):

        full_name = ""

        if auth_mode == "Create Account":
            full_name = st.text_input("Full Name")

        email = st.text_input("Email address")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            auth_mode,
            use_container_width=True
        )

    if submitted:

        if auth_mode == "Create Account" and not full_name.strip():
            st.warning("Please enter your full name.")

        elif not email.strip() or not password:
            st.warning("Please enter both email and password.")
    elif len(password) < 6:
        st.warning("Password must contain at least 6 characters.")

    else:
        try:
                if auth_mode == "Create Account":
                    response = signup(
                      email.strip(),
                      password,
                      full_name.strip()
)
                else:
                    response = login(email.strip(), password)

                result = response.json()

                if response.ok:

                    if result.get("access_token"):

                        st.session_state.access_token = result["access_token"]
                        st.session_state.user = result.get("user")

                        st.success("Authentication successful!")
                        st.rerun()

                    elif auth_mode == "Create Account":
                        st.success(
                            "Account created! Please check your email "
                            "to confirm your account, then log in."
                        )

                    else:
                        st.error("Login failed. Please try again.")

                else:
                    st.error(
                        result.get("msg")
                        or result.get("message")
                        or result.get("error_description")
                        or "Authentication failed."
                    )

        except requests.exceptions.RequestException:
                st.error("Could not connect to Supabase. Try again.")

    st.stop()

# =====================================================
# LOAD TRAINED MACHINE LEARNING MODEL
# =====================================================

@st.cache_resource
def load_model():
    return joblib.load("disease_model.pkl")


try:
    saved_data = load_model()
    model = saved_data["model"]
    features = saved_data["features"]
    model_name = saved_data["model_name"]

except FileNotFoundError:
    st.error(
        "Trained model not found. Please make sure "
        "disease_model.pkl is in the project folder."
    )
    st.stop()

except Exception as e:
    st.error(f"Error loading the model: {e}")
    st.stop()


# =====================================================
# SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown(
        "<h1 style='font-size:27px;'>🩺 SymptomCare</h1>",
        unsafe_allow_html=True
    )

    st.caption("Your health information companion")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Home",
            "Symptom Checker",
            "Health Information",
            "Health FAQ",
            "Prediction History",
            "Chat History",
            "My Profile"
        ],
        label_visibility="visible"
    )
    st.divider()

    if st.button("Logout", use_container_width=True):
        st.session_state.access_token = None
        st.session_state.user = None
        st.rerun()
    st.divider()

    st.markdown("**About the project**")
    st.caption("Machine Learning Based Disease Prediction")
    st.caption("Built using Python and Streamlit")


# =====================================================
# HOME PAGE
# =====================================================

if page == "Home":

    st.markdown("""
    <div class="hero">
        <h1>🩺 Welcome to SymptomCare</h1>
        <p>Understand your symptoms. Take informed steps.</p>
        <p style="margin-top:15px;">
        A machine learning-based educational platform
        designed to explore possible disease categories
        from selected symptoms.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Your Health Dashboard</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Available Symptoms", len(features))

    with col2:
        st.metric("ML Algorithms", "2")

    with col3:
        st.metric("Selected Model", model_name)

    st.markdown(
        '<div class="section-heading">Explore SymptomCare</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("""
        <div class="info-card">
            <h3>🔍 Symptom Checker</h3>
            <p>
            Select your symptoms and explore the prediction
            generated by our trained machine learning model.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h3>📚 Health Information</h3>
            <p>
            Learn about general health awareness, medical
            consultation and healthy habits.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="info-card">
            <h3>💬 Health FAQ Assistant</h3>
            <p>
            Ask basic questions about the SymptomCare
            website and its machine learning system.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h3>🤖 Machine Learning</h3>
            <p>
            Explore a project that uses Decision Tree
            and Naive Bayes classification algorithms.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.info(
        "Please remember: SymptomCare is an educational "
        "prototype and does not provide medical diagnoses."
    )


# =====================================================
# SYMPTOM CHECKER
# =====================================================


elif page == "Symptom Checker":

    st.markdown("""
    <div class="hero">
        <h1>🔍 Symptom Checker</h1>
        <p>Select the symptoms you are experiencing
        to explore a machine learning prediction.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Select Your Symptoms</div>',
        unsafe_allow_html=True
    )

    with st.form("symptom_form"):

        selected_symptoms = st.multiselect(
            "Search and select symptoms",
            options=features,
            placeholder="Start typing a symptom...",
        )

        submitted = st.form_submit_button(
            "Generate Prediction",
            use_container_width=True
        )

    if submitted:

        if len(selected_symptoms) == 0:
            st.warning("Please select at least one symptom.")

        else:

            input_data = pd.DataFrame(
                [[0] * len(features)],
                columns=features
            )

            for symptom in selected_symptoms:
                input_data.loc[0, symptom] = 1

            prediction = model.predict(input_data)[0]

            if st.session_state.access_token and st.session_state.user:
                response = save_prediction(
                    st.session_state.access_token,
                    st.session_state.user["id"],
                    selected_symptoms,
                    str(prediction),
                    model_name
                )

                if not response.ok:
                    st.warning("Prediction could not be saved to history.")

            st.divider()

            st.markdown(
                '<div class="section-heading">Prediction Results</div>',
                unsafe_allow_html=True
            )

            st.success(f"Model prediction: {prediction}")

            st.markdown("### Selected Symptoms")

            st.write(
                f"You selected {len(selected_symptoms)} symptoms:"
            )

            for symptom in selected_symptoms:
                st.write(f"✓ {symptom}")

            if hasattr(model, "predict_proba"):

                probabilities = model.predict_proba(input_data)[0]
                classes = model.classes_

                top_indices = probabilities.argsort()[::-1][:3]

                st.markdown("### Top Model Outputs")

                for index in top_indices:

                    st.write(
                        f"**{classes[index]}** — "
                        f"{probabilities[index] * 100:.2f}%"
                    )

                    st.progress(float(probabilities[index]))

                st.caption(
                    "These percentages are model scores, not "
                    "the probability that you actually have a disease."
                )

            st.warning(
                "Medical disclaimer: This prediction is generated "
                "by an educational machine learning model and is "
                "not clinically validated. It is not a medical "
                "diagnosis. Do not use it to decide treatment or "
                "delay medical care. Consult a qualified healthcare "
                "professional for medical advice."
            )


# =====================================================
# HEALTH INFORMATION PAGE
# =====================================================

elif page == "Health Information":

    st.markdown("""
    <div class="hero">
        <h1>📚 Health Information</h1>
        <p>Simple information to encourage health awareness
        and informed decisions.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### General Health Awareness")

    with st.expander("Why is early medical consultation important?"):

        st.write(
            "Consulting a healthcare professional when symptoms "
            "appear can help identify health concerns and determine "
            "whether further examination or treatment is needed."
        )

    with st.expander("Why should I avoid self-medication?"):

        st.write(
            "Taking medicines without proper medical guidance may "
            "cause side effects or interactions. Always follow the "
            "advice of a qualified healthcare professional."
        )

    with st.expander("When should I seek urgent medical help?"):

        st.write(
            "Seek emergency help for severe breathing difficulty, "
            "chest pain, loss of consciousness, signs of stroke, "
            "or other severe or rapidly worsening symptoms."
        )

    with st.expander("How can I maintain general health?"):

        st.write(
            "Maintain a balanced diet, drink enough water, get "
            "adequate sleep, stay physically active and attend "
            "recommended health check-ups."
        )

    st.info(
        "This section provides general health awareness only "
        "and does not replace professional medical advice."
    )


# =====================================================
# HEALTH FAQ ASSISTANT
# =====================================================



elif page == "Health FAQ":

    st.markdown("""
    <div class="hero">
        <h1>💬 SymptomCare AI Assistant</h1>
        <p>Your AI-powered health information companion.
        Ask me anything about general health and wellness.</p>
    </div>
    """, unsafe_allow_html=True)

    
    if "chat_messages" not in st.session_state:
            st.session_state.chat_messages = []

    if "conversation_id" not in st.session_state:
            st.session_state.conversation_id = str(uuid.uuid4())

    if st.button("Clear Chat"):
            st.session_state.chat_messages = []
            st.session_state.conversation_id = str(uuid.uuid4())
            st.rerun()


    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input("Ask your health question...")

    if prompt:

        st.session_state.chat_messages.append({
            "role": "user",
            "content": prompt
        })
        
        if st.session_state.access_token and st.session_state.user:
            response = save_chat_message(
                st.session_state.access_token,
                st.session_state.user["id"],
                st.session_state.conversation_id,
                "user",
                prompt
            )

            if not response.ok:
                st.warning("User message could not be saved.")

        with st.chat_message("user"):
            st.markdown(prompt)

        
        with st.chat_message("assistant"):

            with st.spinner("SymptomCare AI is thinking..."):

                try:
                    answer = get_gemini_response(
                        st.session_state.chat_messages
                    )

                    st.markdown(answer)

                    st.session_state.chat_messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    if st.session_state.access_token and st.session_state.user:
                        response = save_chat_message(
                            st.session_state.access_token,
                            st.session_state.user["id"],
                            st.session_state.conversation_id,
                            "assistant",
                            answer
                        )

                        if not response.ok:
                            st.warning("Assistant message could not be saved.")

                except requests.exceptions.RequestException as e:
                    details = (
                        e.response.text
                        if e.response is not None
                        else str(e)
                    )
                    st.error(f"Gemini API error: {details}")

                except Exception as e:
                    st.error(f"Something went wrong: {e}")


    st.caption(
        "Disclaimer: This AI assistant provides general health "
        "information only. It cannot diagnose diseases or replace "
        "a qualified healthcare professional."
    )

    st.caption(
        "Disclaimer: This AI assistant provides general health "
        "information only. It cannot diagnose diseases or replace "
        "a qualified healthcare professional."
    )

elif page == "Chat History":

    st.title("💬 Chat History")
    st.write("View your previous conversations with SymptomCare AI.")

    if st.session_state.access_token and st.session_state.user:

        try:
            response = get_chat_conversations(
                st.session_state.access_token,
                st.session_state.user["id"]
            )

            if response.ok:

                messages = response.json()
                conversations = {}

                for msg in messages:
                    cid = msg.get("conversation_id")

                    if cid:
                        conversations.setdefault(cid, []).append(msg)

                if conversations:

                    conversation_options = []

                    for cid, msgs in conversations.items():

                        msgs.sort(
                            key=lambda x: x.get("created_at", "")
                        )

                        first_message = next(
                            (
                                m["content"]
                                for m in msgs
                                if m.get("role") == "user"
                            ),
                            "New conversation"
                        )

                        preview = first_message[:45]

                        label = (
                            f"{preview} "
                            f"({msgs[0].get('created_at', '')[:10]}) "
                            f"[{cid[:8]}]"
                        )

                        conversation_options.append((label, cid))

                    selected_label = st.selectbox(
                        "Select a previous conversation",
                        [item[0] for item in conversation_options]
                    )

                    selected_id = next(
                        cid for label, cid in conversation_options
                        if label == selected_label
                    )

                    st.divider()

                    chat_response = get_chat_history(
                        st.session_state.access_token,
                        st.session_state.user["id"],
                        selected_id
                    )

                    if chat_response.ok:

                        chat_messages = chat_response.json()

                        for msg in chat_messages:

                            role = msg.get("role", "assistant")

                            with st.chat_message(role):
                                st.markdown(msg.get("content", ""))

                    else:
                        st.error("Unable to load this conversation.")

                else:
                    st.info("You haven't had any conversations yet.")

            else:
                st.error("Unable to retrieve chat history.")

        except Exception as e:
            st.error(f"Error loading chat history: {e}")

    else:
        st.warning("Please log in to view your chat history.")

elif page == "Prediction History":

    st.title("📋 Prediction History")
    st.write("View your previous disease predictions.")

    if st.session_state.access_token and st.session_state.user:

        try:
            response = get_prediction_history(
                st.session_state.access_token,
                st.session_state.user["id"]
            )

            if response.ok:
                history = response.json()

                if history:
                    df = pd.DataFrame(history)

                    st.success(f"{len(history)} predictions found!")

                    st.dataframe(
                        df[
                            [
                                "predicted_disease",
                                "symptoms",
                                "model_name",
                                "created_at"
                            ]
                        ],
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.info("You haven't made any predictions yet.")

            else:
                st.error("Unable to load prediction history.")

        except Exception as e:
            st.error(f"Error loading history: {e}")

    else:
        st.warning("Please log in to view your prediction history.")


elif page == "My Profile":

    st.title("👤 My Profile")
    st.write("Manage your personal and health information.")

    if st.session_state.user and st.session_state.access_token:

        user = st.session_state.user
        user_id = user.get("id")
        access_token = st.session_state.access_token

        metadata = user.get("user_metadata") or {}

        name = (
            metadata.get("full_name")
            or metadata.get("name")
            or metadata.get("display_name")
            or "SymptomCare User"
        )

        email = user.get("email", "Not available")

        st.subheader(f"Welcome, {name}! 👋")
        st.write(f"**Email:** {email}")

        st.divider()

        # FETCH EXISTING PROFILE
        if "profile_data" not in st.session_state:
            response = get_profile(access_token, user_id)

            if response.ok:
                records = response.json()
                st.session_state.profile_data = (
                    records[0] if records else {}
                )
            else:
                st.error("Unable to load your profile.")
                st.error(response.text)
                st.stop()

        profile = st.session_state.profile_data

        st.subheader("Personal Information")

        with st.form("profile_form"):

            age = st.number_input(
                "Age",
                min_value=1,
                max_value=120,
                value=int(profile.get("age") or 20),
                step=1
            )

            gender = st.selectbox(
                "Gender",
                ["Prefer not to say", "Female", "Male", "Other"],
                index=(
                    ["Prefer not to say", "Female", "Male", "Other"].index(
                        profile.get("gender")
                    )
                    if profile.get("gender") in
                    ["Prefer not to say", "Female", "Male", "Other"]
                    else 0
                )
            )

            st.divider()

            st.subheader("Health Information")

            past_diseases = st.text_area(
                "Past Diseases or Medical Conditions",
                value=profile.get("past_diseases") or "",
                placeholder="Mention any previous medical conditions..."
            )

            allergies = st.text_area(
                "Allergies",
                value=profile.get("allergies") or "",
                placeholder="Mention any known allergies..."
            )

            current_medications = st.text_area(
                "Current Medications",
                value=profile.get("current_medications") or "",
                placeholder="Mention medicines you currently take..."
            )

            other_health_info = st.text_area(
                "Additional Health Information",
                value=profile.get("other_health_info") or "",
                placeholder="Any other health information you would like to share..."
            )

            st.caption(
                "Sharing health information is optional. "
                "Only provide information you are comfortable storing."
            )

            submitted = st.form_submit_button(
                "💾 Save Profile",
                use_container_width=True
            )

            if submitted:

                profile_data = {
                    "age": int(age),
                    "gender": None if gender == "Prefer not to say" else gender,
                    "past_diseases": past_diseases.strip() or None,
                    "allergies": allergies.strip() or None,
                    "current_medications": current_medications.strip() or None,
                    "other_health_info": other_health_info.strip() or None,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }

                save_response = save_profile(
                    access_token,
                    user_id,
                    profile_data
                )

                if save_response.ok:
                    st.session_state.profile_data.update(profile_data)
                    st.success("Your profile has been saved successfully! 🎉")
                    st.rerun()
                else:
                    st.error("Unable to save your profile.")
                    st.error(save_response.text)

        st.divider()

        st.caption(
            "Your health information is intended to support "
            "personalized health guidance. SymptomCare does not "
            "provide a medical diagnosis."
        )

    else:
        st.warning("Please log in to view your profile.")



# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div class="footer">
    <b>SymptomCare</b><br>
    AI & Machine Learning Project | Educational Prototype<br>
    Understand your symptoms. Take informed steps.
</div>
""", unsafe_allow_html=True)

