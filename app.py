
import streamlit as st
from PIL import Image
from google import genai
import hashlib

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Lab Equipment Identifier",
    page_icon="🔬",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #eef2ff,
        #e0f2fe,
        #f5f3ff
    );
}

/* HEADER */
.hero {
    text-align: center;
    padding: 28px 18px;
    border-radius: 20px;
    background: linear-gradient(
        120deg,
        #4f46e5,
        #7c3aed,
        #0891b2
    );
    color: white;
    margin-bottom: 22px;
}

.hero h1,
.hero p {
    color: white !important;
}

/* AI RESULT WHITE BOX */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #ffffff !important;
    border: 1px solid #c7d2fe !important;
    border-radius: 16px !important;
    padding: 20px !important;
    color: #1e293b !important;
    min-height: 220px;
}

div[data-testid="stVerticalBlockBorderWrapper"] p,
div[data-testid="stVerticalBlockBorderWrapper"] li,
div[data-testid="stVerticalBlockBorderWrapper"] h1,
div[data-testid="stVerticalBlockBorderWrapper"] h2,
div[data-testid="stVerticalBlockBorderWrapper"] h3,
div[data-testid="stVerticalBlockBorderWrapper"] strong {
    color: #1e293b !important;
}

/* BUTTONS */
.stButton button {
    border-radius: 10px;
    font-weight: bold;
}

/* HEADINGS */
h2, h3, label {
    color: #1e293b;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
    <h1>🔬 Lab Equipment Identifier</h1>
    <p>Smart AI-powered laboratory equipment recognition</p>
    <p>⚗️ Chemistry | 🔭 Physics | 🧬 Biology | 🧪 Other Labs</p>
</div>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------
if "result" not in st.session_state:
    st.session_state.result = (
        "Your equipment identification details will appear here."
    )

if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0

if "last_uploaded_hash" not in st.session_state:
    st.session_state.last_uploaded_hash = None


# ---------------- API KEY ----------------
api_key = st.secrets.get("GEMINI_API_KEY", None)


# ---------------- MAIN LAYOUT ----------------
left, right = st.columns(2)


# ---------------- LEFT SECTION ----------------
with left:

    st.subheader("📸 Upload Your Image")

    st.write(
        "Choose a clear laboratory equipment image."
    )

    uploaded_file = st.file_uploader(
        "Upload Laboratory Equipment Image",
        type=["png", "jpg", "jpeg", "webp"],
        key=f"equipment_image_{st.session_state.uploader_key}"
    )

    # CHECK WHETHER A NEW IMAGE IS UPLOADED
    current_hash = None

    if uploaded_file is not None:
        current_hash = hashlib.md5(
            uploaded_file.getvalue()
        ).hexdigest()

    if current_hash != st.session_state.last_uploaded_hash:

        st.session_state.last_uploaded_hash = current_hash

        st.session_state.result = (
            "Your equipment identification details will appear here."
        )

    # IMAGE PREVIEW
    if uploaded_file is not None:

        st.image(
            uploaded_file,
            caption="Uploaded Laboratory Equipment",
            width=300
        )

    # IDENTIFY BUTTON
    identify_clicked = st.button(
        "🔍 Identify Equipment",
        type="primary",
        width="stretch"
    )

    # CLEAR BUTTON
    clear_clicked = st.button(
        "🗑️ Clear",
        width="stretch"
    )


# ---------------- CLEAR BUTTON ACTION ----------------
if clear_clicked:

    st.session_state.result = (
        "Your equipment identification details will appear here."
    )

    st.session_state.last_uploaded_hash = None

    # Reset uploader to remove uploaded image
    st.session_state.uploader_key += 1

    st.rerun()


# ---------------- IDENTIFICATION FUNCTION ----------------
if identify_clicked:

    if uploaded_file is None:

        st.session_state.result = (
            "⚠️ Please upload a laboratory equipment image."
        )

    elif not api_key:

        st.session_state.result = (
            "⚠️ Gemini API key is not configured. "
            "Add GEMINI_API_KEY in Streamlit Settings → Secrets."
        )

    else:

        try:

            image = Image.open(uploaded_file).convert("RGB")

            client = genai.Client(api_key=api_key)

            prompt = """
You are an expert AI Laboratory Equipment Identification Assistant.

First, carefully check whether the uploaded image contains laboratory equipment.

If it is NOT laboratory equipment, return:

### Identification Status: Not Laboratory Equipment

**Detected Object:** Name of the object

**Category:** Non-Laboratory Object

**Message:** Please upload a laboratory equipment image.

If it IS laboratory equipment, provide:

### Identification Status: Laboratory Equipment Detected

**1. Equipment Name:** Give the correct equipment name.

**2. Laboratory Category:** Chemistry / Physics / Biology / Other.

**3. Purpose:** Explain why this equipment is used.

**4. How It Is Used:** Explain its basic usage.

**5. Common Applications:** Mention common laboratory applications.

**6. Safety Precautions:** Mention important safety precautions.

Rules:

- Identify Chemistry, Physics, Biology and other laboratory equipment.
- Do not classify ordinary objects as lab equipment.
- Do not guess when the image is unclear.
- If multiple objects are visible, identify them carefully.
- Use simple English.
- Never invent equipment details.
"""

            with st.spinner(
                "🔍 Analyzing image with Gemini AI..."
            ):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=[prompt, image]
                )

            st.session_state.result = (
                response.text
                if response.text
                else "⚠️ Gemini returned an empty response."
            )

        except Exception as error:

            st.session_state.result = (
                "⚠️ AI Identification Failed.\n\n"
                f"Error: {type(error).__name__}: {error}"
            )


# ---------------- RIGHT SECTION ----------------
with right:

    st.subheader("✨ AI Identification")

    # RESULT INSIDE WHITE BOX
    with st.container(border=True):

        st.markdown(
            st.session_state.result
        )


# ---------------- FOOTER ----------------
st.markdown("---")

st.caption(
    "💡 Powered by Gemini AI | "
    "AI-based Laboratory Equipment Identification Project"
)
