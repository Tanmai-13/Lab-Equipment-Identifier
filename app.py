
import streamlit as st
from PIL import Image
from google import genai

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
    background: linear-gradient(135deg, #eef2ff, #e0f2fe, #f5f3ff);
}

.hero {
    text-align: center;
    padding: 28px 18px;
    border-radius: 20px;
    background: linear-gradient(120deg, #4f46e5, #7c3aed, #0891b2);
    color: white;
    margin-bottom: 22px;
}

.hero h1, .hero p {
    color: white !important;
}

.panel {
    background: white;
    border: 1px solid #c7d2fe;
    border-radius: 16px;
    padding: 18px;
    color: #1e293b;
}

.stButton button {
    border-radius: 10px;
    font-weight: bold;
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


# ---------------- API KEY ----------------
api_key = st.secrets.get("GEMINI_API_KEY", None)


# ---------------- MAIN LAYOUT ----------------
left, right = st.columns(2)


# ---------------- LEFT SECTION ----------------
with left:

    st.subheader("📸 Upload Your Image")

    st.write("Choose a clear laboratory equipment image.")

    uploaded_file = st.file_uploader(
        "Upload Laboratory Equipment Image",
        type=["png", "jpg", "jpeg", "webp"],
        key="equipment_image"
    )

    # IMAGE PREVIEW
    if uploaded_file is not None:

        st.image(
            uploaded_file,
            caption="Uploaded Laboratory Equipment",
            use_container_width=True
        )

    identify_clicked = st.button(
        "🔍 Identify Equipment",
        type="primary",
        use_container_width=True
    )

    clear_clicked = st.button(
        "🗑️ Clear",
        use_container_width=True
    )


# ---------------- CLEAR BUTTON ----------------
if clear_clicked:

    st.session_state.result = (
        "Your equipment identification details will appear here."
    )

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

First, check whether the uploaded image contains laboratory equipment.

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

            with st.spinner("🔍 Analyzing image with Gemini AI..."):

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

    st.markdown(
        '<div class="panel">',
        unsafe_allow_html=True
    )

    st.markdown(st.session_state.result)

    st.markdown(
        '</div>',
        unsafe_allow_html=True
    )


# ---------------- FOOTER ----------------
st.markdown("---")

st.caption(
    "💡 Powered by Gemini AI | "
    "AI-based Laboratory Equipment Identification Project"
)
