
import streamlit as st
import base64

st.set_page_config(
    page_title="👤 My Profile",
    page_icon="👤",
    layout="wide"
)

# BACKGROUND IMAGE
image_path = "/Users/user/Desktop/CST1510/CST1510_CW2/Tympany AI Driven Nurse Scheduling Revolution in Healthcare.jpg"

with open(image_path, "rb") as image_file:
    encoded_image = base64.b64encode(image_file.read()).decode()

st.markdown(
    f"""
    <style>
    .stApp {{
        background:
            linear-gradient(rgba(0, 0, 0, 0.65), rgba(0, 0, 0, 0.65)),
            url("data:image/jpeg;base64,{encoded_image}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    .profile-card {{
        background-color: rgba(255, 255, 255, 0.15);
        padding: 25px;
        border-radius: 15px;
        border: 1px solid rgba(255, 255, 255, 0.3);
        margin-bottom: 20px;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# LOGIN CHECK
st.title("👤 My Profile")
st.caption("Customise your CovidPedia profile.")

if not st.session_state.get("logged_in", False):
    st.warning("Please log in to customise your profile.")
    st.stop()

username = st.session_state["username"]

# PROFILE SETTINGS
st.subheader("Profile settings")

icons = ["👤", "🦠", "😷", "🧑‍💻", "👩‍⚕️", "🧬", "🔬", "📊"]

profile_icon = st.selectbox(
    "Choose your profile icon",
    icons,
    key="profile_icon"
)

# PROFILE CARD
st.markdown(
    f"""
    <div class="profile-card">
        <h1 style="text-align:center;">{profile_icon}</h1>
        <h2 style="text-align:center;">{username}</h2>
        <p style="text-align:center;">CovidPedia Member 🦠</p>
    </div>
    """,
    unsafe_allow_html=True
)

# ACCOUNT INFORMATION
st.subheader("📋 Account Information")

col1, col2 = st.columns(2)

with col1:
    st.metric("Account", "Active")

with col2:
    st.metric("Login status", "Logged in")

st.divider()

# STATUS
st.subheader("💬 Your Status")

status = st.text_input(
    "Set your status",
    placeholder="What are you up to?",
    max_chars=100,
    key="user_status"
)

st.caption(f"{len(status)}/100 characters")

if status:
    st.info(f"{profile_icon} {status}")
else:
    st.caption("No status set yet.")

if st.button("🔄 Reset Status"):
    st.session_state["user_status"] = ""
    st.rerun()

st.divider()

# PROFILE SUMMARY
st.subheader("✨ Profile Summary")

st.write(f"**Username:** {username}")
st.write(f"**Profile icon:** {profile_icon}")
st.write(f"**Current status:** {status if status else 'No status set'}")

st.success("Your profile is ready! 🎉")
