from PIL import Image
from io import BytesIO
import uuid
import streamlit as st
from gift_engine import recommend_smart_flowers_v2
from flower_recognition import predict_flower
from flower_data import get_flower_information
from auth_db import (
    initialize_database, create_user, authenticate_user,
    add_plant, get_user_plants, delete_plant,
    get_plant_care, save_plant_care, mark_plant_watered, mark_plant_fertilized,
)
from pathlib import Path
from html import escape
from datetime import date, datetime, timedelta

st.set_page_config(
    page_title="Flower Guide",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Create the local account and garden database when the app starts.
initialize_database()

# ---------- BRAND COLORS ----------
GREEN = "#10271B"
GOLD = "#D6BD83"
IVORY = "#F5F0E5"

# ---------- NAVIGATION ----------
st.session_state.setdefault("nav", "Home")

def navigate(page):
    st.session_state.nav = page

# ---------- CUSTOM DESIGN ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600&family=Playfair+Display:wght@400;500;600&display=swap');

.stApp {
    background: #10271B;
    color: #F5F0E5;
    font-family: 'DM Sans', sans-serif;
}

#MainMenu, footer, header {
    visibility: hidden;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #0B1C13;
    border-right: 1px solid #354B39;
}

[data-testid="stSidebar"] * {
    color: #F5F0E5;
}

.brand {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    letter-spacing: 2px;
    color: #E8D6A8;
}

.brand-caption {
    color: #A5B99A;
    font-size: 9px;
    letter-spacing: 3px;
    margin-top: 5px;
}

.gold-line {
    border-top: 1px solid #65583B;
    margin: 22px 0;
}

.hero {
    min-height: 490px;
    padding: 65px 55px;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background:
        linear-gradient(90deg,
        rgba(7, 23, 14, .96),
        rgba(7, 23, 14, .76) 48%,
        rgba(7, 23, 14, .08)),
        url("https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=1800")
        center/cover;
    border: 1px solid #526044;
}

.eyebrow {
    color: #D6BD83;
    font-size: 11px;
    letter-spacing: 4px;
    text-transform: uppercase;
}

.hero h1 {
    font-family: 'Playfair Display', serif;
    color: #F5F0E5;
    font-size: clamp(42px, 5vw, 68px);
    font-weight: 400;
    line-height: 1.12;
    max-width: 650px;
    margin: 22px 0;
}

.hero p {
    color: #E0DFD4;
    max-width: 490px;
    line-height: 1.8;
    font-size: 15px;
}

.section-label {
    color: #D6BD83;
    letter-spacing: 3px;
    font-size: 10px;
    text-transform: uppercase;
}

.section-title {
    font-family: 'Playfair Display', serif;
    color: #F5F0E5;
    font-size: 34px;
    font-weight: 400;
    margin-top: 8px;
}

.feature {
    background: #193426;
    border: 1px solid #526044;
    border-radius: 12px;
    overflow: hidden;
}

.feature img {
    width: 100%;
    height: 220px;
    object-fit: cover;
    display: block;
}

.feature-content {
    padding: 22px;
}

.feature-content h3 {
    font-family: 'Playfair Display', serif;
    font-weight: 400;
    color: #F5F0E5;
    font-size: 25px;
}

.feature-content p {
    color: #C1C9BA;
    font-size: 13px;
    line-height: 1.7;
    min-height: 65px;
}

.flower-card {
    background: #193426;
    border: 1px solid #526044;
    border-radius: 10px;
    overflow: hidden;
    text-align: center;
}

.flower-card img {
    width: 100%;
    height: 155px;
    object-fit: cover;
}

.flower-card h4 {
    font-family: 'Playfair Display', serif;
    font-size: 18px;
    font-weight: 400;
    color: #F5F0E5;
    margin: 10px 0 4px;
}

.flower-card p {
    color: #D6BD83;
    font-size: 11px;
    padding-bottom: 12px;
}

.stButton > button {
    background: #D6BD83;
    color: #10271B;
    border: 1px solid #D6BD83;
    border-radius: 3px;
    padding: 10px 20px;
    font-weight: 600;
    transition: .25s;
}

.stButton > button:hover {
    background: #F5E7C4;
    color: #10271B;
    border-color: #F5E7C4;
}

.footer {
    text-align: center;
    color: #A5B99A;
    font-size: 11px;
    letter-spacing: 2px;
    padding: 35px 0 10px;
}

/* ---------- ACCESSIBLE TEXT & INPUT CONTRAST ---------- */
.stApp, .stApp p, .stApp span, .stApp label,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"] { color: #F5F0E5; }
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] *,
.stApp .stTextInput label, .stApp .stTextArea label,
.stApp .stSelectbox label, .stApp .stFileUploader label {
    color: #F5F0E5 !important;
}
.stApp input, .stApp textarea,
.stApp [data-baseweb="input"] input,
.stApp [data-baseweb="textarea"] textarea {
    color: #10271B !important;
    -webkit-text-fill-color: #10271B !important;
     background-color: #FFFFFF !important;
    caret-color: #D6BD83 !important;
}
.stApp [data-baseweb="input"], .stApp [data-baseweb="textarea"] {
    background-color: #193426 !important;
    border: 1px solid #8A987F !important;
    border-radius: 6px !important;
}
.stApp input::placeholder, .stApp textarea::placeholder {
    color: #C1C9BA !important;
    -webkit-text-fill-color: #C1C9BA !important;
    opacity: 1 !important;
}
.stApp [data-baseweb="tab"], .stApp [data-baseweb="tab"] *,
.stApp [role="radiogroup"] label,
.stApp [data-testid="stCheckbox"] label,
.stApp [data-baseweb="select"] *,
.stApp [data-testid="stFileUploader"] * {
    color: #F5F0E5 !important;
}
.stApp small, .stApp [data-testid="stCaptionContainer"] *,
.stApp [data-testid="stHelp"] { color: #C1C9BA !important; }


/* ---------- MODERN PREMIUM ACCOUNT SCREEN ---------- */
.auth-visual {
    min-height: 650px;
    height: calc(100vh - 150px);
    max-height: 790px;
    border-radius: 18px;
    padding: 30px 34px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    color: #F8F4E9;
    overflow: hidden;
    position: relative;
    border: 1px solid rgba(214,189,131,.45);
    background:
      linear-gradient(180deg, rgba(8,25,16,.22), rgba(8,25,16,.82)),
      url("https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=1400&q=85")
      center/cover;
}
.auth-visual-top, .auth-visual-bottom {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}
.auth-brand-mark {
    color: #E7D3A2;
    font-size: 30px;
}
.auth-brand-name {
    margin-right: auto;
    color: #F8F4E9;
    letter-spacing: 3px;
    font-size: 11px;
    font-weight: 600;
}
.auth-visual-copy { max-width: 510px; padding: 35px 0; }
.auth-kicker {
    color: #E4D1A2;
    letter-spacing: 3px;
    font-size: 10px;
    margin-bottom: 18px;
}
.auth-visual-copy h1 {
    color: #FFF9EC;
    font-family: 'Playfair Display', serif;
    font-size: clamp(43px, 5vw, 70px);
    line-height: 1.08;
    font-weight: 400;
    margin: 0 0 20px;
}
.auth-visual-copy h1 em { color: #E7D3A2; font-weight: 400; }
.auth-visual-copy p {
    color: #F0EBDD;
    font-size: 15px;
    line-height: 1.8;
    max-width: 390px;
}
.auth-visual-bottom {
    color: #E8D8B5;
    letter-spacing: 2px;
    font-size: 9px;
}
.auth-panel-heading { padding: 44px 5px 16px; }
.auth-panel-title {
    color: #F5F0E5;
    font-family: 'Playfair Display', serif;
    font-size: clamp(35px, 4vw, 51px);
    line-height: 1.12;
    margin: 13px 0;
}
.auth-panel-heading p {
    color: #C8CDBF;
    line-height: 1.75;
    font-size: 14px;
    max-width: 430px;
}
.auth-footnote {
    color: #9EAD9D;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 28px;
    text-align: center;
}
/* Readable fields: explicit dark text on ivory/white input surfaces. */
.stApp [data-testid="stTextInput"] input,
.stApp [data-testid="stTextArea"] textarea,
.stApp [data-baseweb="input"] input {
    background: #FFFDF8 !important;
    color: #10271B !important;
    -webkit-text-fill-color: #10271B !important;
    caret-color: #10271B !important;
    border: 1px solid #D8D1C1 !important;
    border-radius: 9px !important;
}
.stApp [data-testid="stTextInput"] input::placeholder {
    color: #777D73 !important;
    -webkit-text-fill-color: #777D73 !important;
    opacity: 1 !important;
}
.stApp [data-testid="stTextInput"] label,
.stApp [data-testid="stTextInput"] label p {
    color: #EDE8DB !important;
}
.stApp [data-testid="stForm"] {
    background: rgba(25,52,38,.78);
    border: 1px solid rgba(214,189,131,.22);
    border-radius: 14px;
    padding: 22px 22px 18px;
}
.stApp [data-testid="stFormSubmitButton"] button {
    background: #D6BD83 !important;
    color: #10271B !important;
    border: 1px solid #D6BD83 !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    letter-spacing: 1.2px;
    min-height: 48px;
}
.stApp [data-testid="stFormSubmitButton"] button:hover {
    background: #E8D5A5 !important;
    border-color: #E8D5A5 !important;
}
.stApp [role="radiogroup"] label,
.stApp [role="radiogroup"] label p {
    color: #F5F0E5 !important;
}
@media (max-width: 850px) {
    .auth-visual { min-height: 360px; height: auto; }
    .auth-panel-heading { padding-top: 28px; }
}


/* Improve alert text visibility */

/* All Streamlit alert messages */
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span {
    color: #10271B !important;
    opacity: 1 !important;
}

/* Success message */
[data-testid="stAlert"][data-baseweb="notification"] {
    background-color: #E8F3EC !important;
    border: 1px solid #A8C5AE !important;
}

[data-testid="stAlert"] {
    color: #10271B !important;
}

/* Information and warning boxes */
[data-testid="stAlert"] svg {
    opacity: 1 !important;
}

</style>
""", unsafe_allow_html=True)

# ---------- ACCOUNT ACCESS ----------
st.session_state.setdefault("authenticated_user", None)

if st.session_state.authenticated_user is None:
    left, right = st.columns([1.08, 0.92], gap="large")

    with left:
        st.markdown("""
        <section class="auth-visual">
            <div class="auth-visual-top">
                <span class="auth-brand-mark">✿</span>
                <span class="auth-brand-name">FLOWER GUIDE</span>
            </div>
            <div class="auth-visual-copy">
                <div class="auth-kicker">THE ART OF BOTANICAL INTELLIGENCE</div>
                <h1>Let nature<br><em>speak to you.</em></h1>
                <p>Discover flowers, understand their language, and nurture your own little garden.</p>
            </div>
            <div class="auth-visual-bottom">
                <span>RECOGNISE · DISCOVER · GROW</span>
                <span>EST. 2026</span>
            </div>
        </section>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div class="auth-panel-heading">
            <div class="section-label">YOUR BOTANICAL SPACE</div>
            <div class="auth-panel-title">Welcome to<br>Flower Guide.</div>
            <p>Sign in to continue your journey, or create an account to start your own garden.</p>
        </div>
        """, unsafe_allow_html=True)

        auth_mode = st.radio(
            "Choose access",
            ["Sign in", "Create account"],
            horizontal=True,
            label_visibility="collapsed",
            key="auth_mode"
        )

        if auth_mode == "Sign in":
            with st.form("flower_guide_login_form", clear_on_submit=False):
                login_email = st.text_input(
                    "Email address", placeholder="you@example.com", key="login_email"
                )
                login_password = st.text_input(
                    "Password", type="password", placeholder="Enter your password",
                    key="login_password"
                )
                login_submitted = st.form_submit_button(
                    "SIGN IN  →", use_container_width=True
                )

            if login_submitted:
                user = authenticate_user(login_email, login_password)
                if user:
                    st.session_state.authenticated_user = user
                    st.success("Welcome back!")
                    st.rerun()
                else:
                    st.error("Email or password is incorrect.")

        else:
            with st.form("flower_guide_register_form", clear_on_submit=False):
                new_username = st.text_input(
                    "Username", placeholder="Choose a username", key="register_username"
                )
                new_email = st.text_input(
                    "Email address", placeholder="you@example.com", key="register_email"
                )
                new_password = st.text_input(
                    "Password (at least 8 characters)", type="password",
                    placeholder="Create a password", key="register_password"
                )
                confirm_password = st.text_input(
                    "Confirm password", type="password",
                    placeholder="Repeat your password", key="confirm_register_password"
                )
                register_submitted = st.form_submit_button(
                    "CREATE MY ACCOUNT  →", use_container_width=True
                )

            if register_submitted:
                if new_password != confirm_password:
                    st.error("The two passwords do not match.")
                else:
                    success, message, created_user = create_user(
                        new_username, new_email, new_password
                    )
                    if success:
                        st.session_state.authenticated_user = created_user
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

        st.markdown(
            '<div class="auth-footnote">PRIVATE BY DESIGN · YOUR GARDEN, YOUR SPACE</div>',
            unsafe_allow_html=True
        )

    st.stop()

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("""
    <div style="padding:18px 5px;">
        <div class="brand">FLOWER GUIDE</div>
        <div class="brand-caption">BOTANICAL INTELLIGENCE</div>
    </div>
    <div class="gold-line"></div>
    """, unsafe_allow_html=True)

    st.radio(
        "EXPLORE",
        ["Home", "Flower Recognition", "Smart Gift Finder", "My Flower Garden", "About"],
        key="nav",
        label_visibility="visible"
    )

    st.markdown(
        f"<p style='color:#D6BD83;'>Signed in as <b>{escape(st.session_state.authenticated_user['username'])}</b></p>",
        unsafe_allow_html=True
    )
    if st.button("SIGN OUT", key="sign_out_button", use_container_width=True):
        st.session_state.authenticated_user = None
        st.rerun()

    st.markdown("""
    <div class="gold-line"></div>
    <p style="font-family:'Playfair Display'; color:#D6BD83;
    font-size:17px; line-height:1.6;">
    "Every flower carries a story."
    </p>
    <p style="font-size:11px; color:#A5B99A;">
    Discover nature through artificial intelligence.
    </p>
    """, unsafe_allow_html=True)

# ---------- HOME ----------
if st.session_state.nav == "Home":

    st.markdown("""
    <div class="hero">
        <div class="eyebrow">The Art of Botanical Intelligence</div>
        <h1>Discover the<br>Language of Flowers.</h1>
        <p>
        Every flower tells a story. Explore their beauty,
        identify their species and discover the perfect
        flowers to express every emotion.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="section-label">DISCOVER OUR WORLD</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-title">Intelligence, inspired by nature.</div>',
                unsafe_allow_html=True)
    st.write("")

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("""
        <div class="feature">
            <img src="https://images.unsplash.com/photo-1494972308805-463bc619d34e?w=900">
            <div class="feature-content">
                <div class="section-label">01 — COMPUTER VISION</div>
                <h3>Flower Recognition</h3>
                <p>
                Discover the identity of a flower from a photograph.
                Explore its botanical characteristics and learn how to care for it.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.button(
            "EXPLORE RECOGNITION →",
            key="recognition_btn",
            on_click=navigate,
            args=("Flower Recognition",),
            use_container_width=True
        )

    with col2:
        st.markdown("""
        <div class="feature">
            <img src="https://images.unsplash.com/photo-1525310072745-f49212b5ac6d?w=900">
            <div class="feature-content">
                <div class="section-label">02 — EMOTION INTELLIGENCE</div>
                <h3>Smart Gift Finder</h3>
                <p>
                Express your thoughts through a message.
                Discover flowers whose meanings reflect the emotions behind your words.
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.button(
            "DISCOVER FLOWER GIFTS →",
            key="gift_btn",
            on_click=navigate,
            args=("Smart Gift Finder",),
            use_container_width=True
        )

    st.write("")
    st.markdown('<div class="gold-line"></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-label">A WORLD OF MEANING</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="section-title">Botanical highlights.</div>',
                unsafe_allow_html=True)
    st.write("")
    flowers = [
        ("Roses", "Love & Passion",
         "https://heirloomroses.com/cdn/shop/files/Eden-214.jpg?v=1727470726&width=900"),
        ("Yellow tulipes", "Joy & Positivity",
         "https://tse3.mm.bing.net/th/id/OIP.cdJYeib6QQ0ZzOx9KTEQ5gHaFj?r=0&w=600&h=450&rs=1&pid=ImgDetMain&o=7&rm=3"),
        ("Lilies", "Purity & Peace",
         "https://cdn.shopify.com/s/files/1/1034/3311/files/Pink-lilies-90636691_3014x2002_9f57690d-3bfd-4858-8370-96a93a8838a9_1024x1024.jpeg?v=1534478089"),
        ("Orchids", "Elegance & Strength",
         "https://i.etsystatic.com/54453007/r/il/52f163/6520795945/il_fullxfull.6520795945_qdee.jpg")
    ]

    cols = st.columns(4, gap="medium")

    for col, flower in zip(cols, flowers):
        with col:
            st.markdown(f"""
            <div class="flower-card">
                <img src="{flower[2]}">
                <h4>{flower[0]}</h4>
                <p>{flower[1]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        FLOWER GUIDE · WHERE NATURE MEETS INTELLIGENCE
    </div>
    """, unsafe_allow_html=True)

# ---------- TEMPORARY FEATURE PAGES ----------

elif st.session_state.nav == "Flower Recognition":

    st.markdown("""
    <div class="section-label">BOTANICAL INTELLIGENCE · 01</div>
    <div class="section-title">Discover the identity of a flower.</div>
    <p style="color:#C1C9BA; line-height:1.8;">
        Upload a photograph and let artificial intelligence
        explore its botanical identity.
    </p>
    """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([1.1, 0.9], gap="large")

    with left:
        st.markdown("""
        <div class="feature-content">
            <div class="section-label">UPLOAD YOUR PHOTOGRAPH</div>
            <h3 style="font-family:'Playfair Display'; color:#F5F0E5;">
                One photograph. A world of discovery.
            </h3>
            <p style="color:#C1C9BA;">
                Choose a clear image of a flower for the best
                identification results.
            </p>
        </div>
        """, unsafe_allow_html=True)

        uploaded_file = st.file_uploader(
            "Choose a flower image",
            type=["jpg", "jpeg", "png"],
            help="Upload a JPG or PNG photograph."
        )

        if uploaded_file is not None:
            image = Image.open(uploaded_file).convert("RGB")

            st.image(
                image,
                caption="Your selected flower",
                use_container_width=True
            )

            st.success("Image uploaded successfully!")

            with st.spinner("Analyzing your flower photograph..."):
                try:
                    predictions = predict_flower(image, top_k=3)
                except Exception as error:
                    predictions = None
                    st.error(f"Flower recognition could not run: {error}")

            if predictions:
                best = predictions[0]
                flower_name = best["flower"]
                flower_info = get_flower_information(flower_name)

                st.markdown("---")
                st.markdown(
                    '<div class="section-label">AI IDENTIFICATION RESULTS</div>',
                    unsafe_allow_html=True
                )
                st.markdown(
                    f'<h2 style="font-family:Playfair Display;color:#D6BD83;">'
                    f'{flower_name.title()}</h2>',
                    unsafe_allow_html=True
                )
                st.metric("Top prediction score", f"{best['confidence']:.2f}%")

                st.markdown("#### Top 3 predictions")
                for rank, item in enumerate(predictions, start=1):
                    st.write(f"**{rank}. {item['flower'].title()}** — {item['confidence']:.2f}%")
                    st.progress(min(max(float(item["confidence"]) / 100, 0.0), 1.0))

                st.markdown("---")
                st.markdown("### Botanical profile")
                st.write(f"**Scientific name:** {flower_info.get('scientific_name', 'Not verified')}")
                st.write(flower_info.get("description", "No description available."))
                st.caption(
                    "Care information is general guidance. Confirm the exact species or cultivar "
                    "before making important growing decisions."
                )

                st.markdown("### Gardening guide")
                care_sections = [
                    ("☀️ Sunlight", "light"),
                    ("💧 Watering", "water"),
                    ("🌱 Soil", "soil"),
                    ("🌡️ Temperature", "temperature"),
                    ("🪴 Planting", "planting"),
                    ("🌿 Fertilizing", "feeding"),
                    ("✂️ Pruning", "pruning"),
                    ("🌸 Blooming season", "bloom"),
                    ("☀️ Hot and dry climate advice", "hot_dry_climate"),
                ]
                for label, key in care_sections:
                    value = flower_info.get(key)
                    if value:
                        with st.expander(label, expanded=(key in ["light", "water", "soil"])):
                            st.write(value)

                if flower_info.get("safety_note"):
                    st.info(flower_info["safety_note"])
                st.caption(
                    "Care profile: " + flower_info.get(
                        "care_confidence", "general guidance"
                    )
                )

                st.markdown("---")
                st.markdown("### Keep this flower in your garden")
                st.write(
                    "Save this AI identification to your personal garden so you can "
                    "return to its information and track its care."
                )
                if st.button(
                    "♡  SAVE TO MY FLOWER GARDEN",
                    key="save_recognized_flower",
                    use_container_width=True,
                    type="primary",
                ):
                    user_id = st.session_state.authenticated_user["user_id"]
                    image_folder = Path(__file__).resolve().parent / "data" / "garden_images" / f"user_{user_id}"
                    image_folder.mkdir(parents=True, exist_ok=True)
                    image_file = image_folder / f"flower_{uuid.uuid4().hex}.jpg"
                    image.save(image_file, format="JPEG", quality=92)
                    notes = (
                        f"Saved from Flower Recognition. AI score: {best['confidence']:.2f}%. "
                        f"Scientific name: {flower_info.get('scientific_name', 'Not verified')}"
                    )
                    try:
                        add_plant(
                            user_id=user_id,
                            flower_name=flower_name.title(),
                            image_path=str(image_file),
                            notes=notes,
                        )
                        st.success(
                            f"{flower_name.title()} was successfully saved to your garden!"
                        )
                    except Exception as error:
                        if image_file.exists():
                            image_file.unlink()
                        st.error(f"Could not save this flower: {error}")

    with right:
        st.markdown("""
        <div class="feature-card">
            <div class="section-label">THE EXPERIENCE</div>
            <h3>What you will discover</h3>
            <p>01 · Flower species identification</p>
            <p>02 · Top three AI predictions</p>
            <p>03 · Botanical description</p>
            <p>04 · Sunlight and watering requirements</p>
            <p>05 · Practical cultivation guidance</p>
        </div>
        """, unsafe_allow_html=True)



elif st.session_state.nav == "Smart Gift Finder":

    # ==========================================
    # 1. PAGE DESIGN
    # ==========================================

    st.markdown("""
    <style>
    .gift-hero {
        padding: 35px 10px 25px 10px;
    }
    .gift-eyebrow {
        color: #D6BD83;
        letter-spacing: 4px;
        font-size: 11px;
        font-weight: 600;
    }
    .gift-title {
        color: #F5F0E5;
        font-family: 'Playfair Display', serif;
        font-size: 48px;
        margin: 12px 0;
    }
    .gift-description {
        color: #B9C3B8;
        font-size: 15px;
        line-height: 1.8;
        max-width: 650px;
    }
    .gift-card {
        background: #193326;
        border: 1px solid #405443;
        border-radius: 15px;
        padding: 25px;
        min-height: 240px;
    }
    .gift-card h3 {
        color: #D6BD83;
        font-family: 'Playfair Display', serif;
        font-size: 23px;
    }
    .gift-card p {
        color: #D5D9D0;
        font-size: 14px;
        line-height: 1.8;
    }
    .gift-label {
        color: #D6BD83;
        letter-spacing: 2px;
        font-size: 11px;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="gift-hero">
        <div class="gift-eyebrow">THE ART OF THOUGHTFUL GIVING</div>
        <div class="gift-title">Smart Gift Finder</div>
        <div class="gift-description">
            Every message carries an emotion. Tell us what you want to express,
            and let Flower Guide help you discover flowers that speak from the heart.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ==========================================
    # 2. INPUT AND INFORMATION COLUMNS
    # ==========================================

    left, right = st.columns([1.5, 1], gap="large")

    with left:

        st.markdown("""
        <div class="gift-label">01 — YOUR MESSAGE</div>
        <h2 style="color:#F5F0E5; font-family:'Playfair Display';">
            What would you like to say?
        </h2>
        <p style="color:#B9C3B8; font-size:14px;">
            Write a message in English. It can be a feeling, a memory,
            a wish, or simply a few words from your heart.
        </p>
        """, unsafe_allow_html=True)

        with st.form("gift_finder_form"):

            message = st.text_area(
                "Your message",
                placeholder="Example: I am so proud of my sister and want to make her graduation unforgettable...",
                height=180,
                max_chars=1000
            )

            recipient = st.selectbox(
                "Who is this gift for?",
                ["mother", "father", "sister", "brother", "friend", "partner"]
            )

            occasion = st.selectbox(
                "What is the occasion?",
                [
                    "birthday",
                    "graduation",
                    "thank_you",
                    "apology",
                    "celebration",
                    "comfort"
                ]
            )

            submitted = st.form_submit_button(
                "✦  DISCOVER MY FLOWERS",
                use_container_width=True
            )

    with right:

        st.markdown("""
        <div class="gift-card">
            <div class="gift-label">HOW IT WORKS</div>
            <h3>More than just flowers.</h3>
            <p>
                Our intelligent system explores the emotions behind
                your words and finds flowers whose meanings match
                what you want to express.
            </p>
            <hr style="border-color:#405443;">
            <p><span style="color:#D6BD83;">01</span> &nbsp; Understand your message</p>
            <p><span style="color:#D6BD83;">02</span> &nbsp; Discover its emotions</p>
            <p><span style="color:#D6BD83;">03</span> &nbsp; Find meaningful flowers</p>
        </div>
        """, unsafe_allow_html=True)

        st.write("")

        st.markdown("""
        <div class="gift-card" style="min-height:150px;">
            <div class="gift-label">A LITTLE INSPIRATION</div>
            <h3>Every flower tells a story.</h3>
            <p>
                Love. Gratitude. Celebration. Comfort.
                Find the perfect way to express what words alone cannot.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # ==========================================
    # 3. RUN THE REAL AI ENGINE
    # ==========================================

    if submitted:

        if not message.strip():

            st.warning("Please write a message first.")

        else:

            # Clear previous results before a new analysis
            st.session_state["gift_message_ready"] = False
            st.session_state["gift_recommendations"] = []
            st.session_state["gift_error"] = None

            st.session_state["gift_message"] = message.strip()

            with st.spinner(
                "Analyzing your message and discovering flowers..."
            ):

                try:

                    recommendations = recommend_smart_flowers_v2(
                        message=message.strip(),
                        recipient=recipient,
                        occasion=occasion,
                        threshold=0.5
                    )

                    st.session_state["gift_recommendations"] = recommendations
                    st.session_state["gift_message_ready"] = True

                except Exception as e:

                    st.session_state["gift_error"] = str(e)

    # Show AI errors
    if st.session_state.get("gift_error"):

        st.error(
            f"Something went wrong: {st.session_state['gift_error']}"
        )

    # ==========================================
    # 4. FLOWER IMAGE AND INFORMATION DATABASE
    # ==========================================

    flower_catalog = {

        "Pink Roses": {
            "image": "pink_roses.jpg",
            "meaning": "Affection, gratitude and appreciation",
            "description": "A graceful expression of love."
        },

        "Red Roses": {
            "image": "red_roses.jpg",
            "meaning": "Deep love, passion and devotion",
            "description": "A timeless symbol of deep affection."
        },

        "Sunflowers": {
            "image": "sunflowers.jpg",
            "meaning": "Joy, positivity and loyalty",
            "description": "A bright gift that brings happiness."
        },

        "Orchids": {
            "image": "orchids.jpg",
            "meaning": "Elegance, admiration and respect",
            "description": "A refined gift for someone special."
        },

        "White Tulips": {
            "image": "white_tulips.jpg",
            "meaning": "Sincerity, peace and forgiveness",
            "description": "A gentle expression of sincerity."
        },

        "White Lilies": {
            "image": "white_lilies.jpg",
            "meaning": "Purity, care and devotion",
            "description": "A thoughtful symbol of care."
        },

        "Yellow Tulips": {
            "image": "yellow_tulips.jpg",
            "meaning": "Happiness, hope and friendship",
            "description": "A cheerful gift full of warmth."
        },

        "Pink Carnations": {
            "image": "pink_carnations.jpg",
            "meaning": "Gratitude, affection and care",
            "description": "A lovely way to express appreciation."
        }
    }

    # ==========================================
    # 5. DISPLAY TOP 5 AI RECOMMENDATIONS
    # ==========================================

    if st.session_state.get("gift_message_ready", False):

        st.markdown("---")

        st.markdown("""
        <div class="gift-label">02 — YOUR FLOWER DISCOVERY</div>

        <h2 style="color:#F5F0E5; font-family:'Playfair Display';">
            Flowers that express your feelings.
        </h2>

        <p style="color:#B9C3B8;">
            Discover flowers selected to give meaning to your message.
        </p>
        """, unsafe_allow_html=True)

        # Retrieve the latest AI results
        recommendations = st.session_state.get(
            "gift_recommendations", []
        )

        # Sort by the actual AI score
        recommendations = sorted(
            recommendations,
            key=lambda item: float(item["final_score"]),
            reverse=True
        )

        # Keep only five recommendations
        recommendations = recommendations[:5]

        if recommendations:

            columns = st.columns(3, gap="medium")

            for index, item in enumerate(recommendations):

                flower_name = item["flower"]

                # Scores from gift_engine.py are between 0 and 1
                raw_score = float(item["final_score"])

                if raw_score <= 1:
                    score = raw_score * 100
                else:
                    score = raw_score

                if flower_name not in flower_catalog:
                    continue

                flower_info = flower_catalog[flower_name]

                image_path = (
                    Path(__file__).parent
                    / "assets"
                    / "flowers"
                    / flower_info["image"]
                )

                with columns[index % 3]:

                    with st.container(border=True):

                        if image_path.exists():

                            st.image(
                                str(image_path),
                                use_container_width=True
                            )

                        else:

                            st.warning(
                                f"Image not found: {flower_info['image']}"
                            )

                        st.markdown(
                            f"""
                            <div class="gift-label">
                                FLOWER SELECTION
                            </div>

                            <h3 style="
                                color:#D6BD83;
                                font-family:'Playfair Display';
                            ">
                                {flower_name}
                            </h3>

                            <p style="color:#D5D9D0;">
                                {flower_info['description']}
                            </p>

                            <p style="color:#D6BD83;">
                                MEANING
                            </p>

                            <p style="color:#D5D9D0;">
                                {flower_info['meaning']}
                            </p>

                            <p style="color:#D6BD83;">
                                MATCH SCORE
                            </p>

                            <h3 style="color:#F5F0E5;">
                                {score:.2f}%
                            </h3>
                            """,
                            unsafe_allow_html=True
                        )

        else:

            st.info("No flower recommendations were returned.")

    # ==========================================
    # 6. FOOTER
    # ==========================================

    st.markdown("""
    <div style="
        text-align:center;
        padding:25px 0;
        color:#B9C3B8;
    ">
        <span style="color:#D6BD83;">FLOWER GUIDE</span>
        &nbsp; — &nbsp; Thoughtful gifts, intelligently chosen.
    </div>
    """, unsafe_allow_html=True)

elif st.session_state.nav == "My Flower Garden":
    st.markdown("""
    <div class="section-label">YOUR PERSONAL BOTANICAL SPACE</div>
    <div class="section-title">My Flower Garden</div>
    <p style="color:#C1C9BA; line-height:1.8;">
        Your personal collection of flowers, with practical tools to care for every plant.
    </p>
    """, unsafe_allow_html=True)

    current_user_id = st.session_state.authenticated_user["user_id"]
    garden_plants = get_user_plants(current_user_id)

    # Build care overview from the signed-in user's plants only.
    care_rows = [(plant, get_plant_care(current_user_id, plant["plant_id"])) for plant in garden_plants]
    today = date.today()
    due_count = 0
    overdue_count = 0
    for plant, care in care_rows:
        if care and care.get("last_watered"):
            last = date.fromisoformat(care["last_watered"])
            next_due = last + timedelta(days=int(care["watering_interval_days"]))
            if next_due < today:
                overdue_count += 1
                due_count += 1
            elif next_due == today:
                due_count += 1

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Flowers in your garden", len(garden_plants))
    metric2.metric("Watering due today", due_count)
    metric3.metric("Overdue watering", overdue_count)
    st.caption("Care reminders are calculated from the schedule you enter for each plant.")

    st.markdown("### Your collection")
    if not garden_plants:
        st.markdown("""
        <div class="feature-card">
            <div class="section-label">A NEW BEGINNING</div>
            <h3>Your garden is waiting to bloom.</h3>
            <p>Recognize a flower and save it here to start building your personal collection.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("DISCOVER YOUR FIRST FLOWER", key="garden_go_recognition"):
            st.session_state.nav = "Flower Recognition"
            st.rerun()
    else:
        for plant in garden_plants:
            plant_id = int(plant["plant_id"])
            care = get_plant_care(current_user_id, plant_id) or {}
            with st.container(border=True):
                image_col, info_col = st.columns([0.9, 1.1], gap="large")
                with image_col:
                    if plant.get("image_path") and Path(plant["image_path"]).is_file():
                        st.image(plant["image_path"], use_container_width=True)
                    else:
                        st.markdown("🌸")
                with info_col:
                    st.markdown(f"#### {escape(plant['flower_name'])}")
                    st.caption(f"Added on: {escape(plant['date_added'])}")
                    if plant.get("notes"):
                        st.write(plant["notes"])
                    if care.get("last_watered"):
                        last_watered = date.fromisoformat(care["last_watered"])
                        next_watering = last_watered + timedelta(days=int(care.get("watering_interval_days", 3)))
                        if next_watering < today:
                            st.error(f"Watering overdue · Due {next_watering.isoformat()}")
                        elif next_watering == today:
                            st.warning("Watering is due today")
                        else:
                            st.success(f"Next watering: {next_watering.isoformat()}")
                    else:
                        st.info("Set a care schedule to start tracking this flower.")

                    if st.button("💧 MARK AS WATERED TODAY", key=f"water_{plant_id}", use_container_width=True):
                        mark_plant_watered(current_user_id, plant_id)
                        st.success("Watering recorded for today.")
                        st.rerun()

                with st.expander("🌿 CARE SETTINGS & SCHEDULE", expanded=False):
                    with st.form(f"care_form_{plant_id}"):
                        c1, c2 = st.columns(2)
                        with c1:
                            watering_interval = st.number_input(
                                "Water every (days)", min_value=1, max_value=60,
                                value=int(care.get("watering_interval_days", 3)), step=1,
                                key=f"watering_interval_{plant_id}"
                            )
                            sunlight = st.selectbox(
                                "Sunlight requirement",
                                ["Full sun", "Partial sun", "Partial shade", "Full shade", "Not sure"],
                                index=["Full sun", "Partial sun", "Partial shade", "Full shade", "Not sure"].index(care.get("sunlight", "Not sure")) if care.get("sunlight", "Not sure") in ["Full sun", "Partial sun", "Partial shade", "Full shade", "Not sure"] else 4,
                                key=f"sunlight_{plant_id}"
                            )
                            last_watered_default = date.fromisoformat(care["last_watered"]) if care.get("last_watered") else today
                            last_watered = st.date_input("Last watered", value=last_watered_default, key=f"last_watered_{plant_id}")
                        with c2:
                            soil = st.selectbox(
                                "Soil type", ["Well-draining", "Moisture-retaining", "Sandy", "Loamy", "Clay", "Not sure"],
                                index=["Well-draining", "Moisture-retaining", "Sandy", "Loamy", "Clay", "Not sure"].index(care.get("soil_type", "Not sure")) if care.get("soil_type", "Not sure") in ["Well-draining", "Moisture-retaining", "Sandy", "Loamy", "Clay", "Not sure"] else 5,
                                key=f"soil_{plant_id}"
                            )
                            fertilizer_interval = st.number_input(
                                "Fertilize every (days; 0 = no schedule)", min_value=0, max_value=365,
                                value=int(care.get("fertilizer_interval_days", 30)), step=1,
                                key=f"fertilizer_interval_{plant_id}"
                            )
                            last_fertilized_default = date.fromisoformat(care["last_fertilized"]) if care.get("last_fertilized") else today
                            last_fertilized = st.date_input("Last fertilized", value=last_fertilized_default, key=f"last_fertilized_{plant_id}")
                        care_notes = st.text_area("Care notes", value=care.get("care_notes", ""), key=f"care_notes_{plant_id}", placeholder="For example: keep soil slightly moist...")
                        submitted = st.form_submit_button("SAVE CARE SCHEDULE", use_container_width=True)
                    if submitted:
                        save_plant_care(
                            current_user_id, plant_id,
                            watering_interval_days=int(watering_interval),
                            last_watered=last_watered.isoformat(),
                            sunlight=sunlight, soil_type=soil,
                            fertilizer_interval_days=int(fertilizer_interval),
                            last_fertilized=last_fertilized.isoformat(),
                            care_notes=care_notes,
                        )
                        st.success("Care schedule saved.")
                        st.rerun()
                    if st.button("🌱 MARK AS FERTILIZED TODAY", key=f"fertilize_{plant_id}"):
                        mark_plant_fertilized(current_user_id, plant_id)
                        st.success("Fertilizing activity recorded.")
                        st.rerun()

                if st.button("REMOVE FROM MY GARDEN", key=f"remove_plant_{plant_id}"):
                    image_path = delete_plant(current_user_id, plant_id)
                    if image_path:
                        image_file = Path(image_path)
                        if image_file.is_file():
                            image_file.unlink()
                    st.success("Flower removed from your garden.")
                    st.rerun()

elif st.session_state.nav == "About":
    st.title("About Flower Guide")
    st.write("Discover the intelligence behind Flower Guide.")
