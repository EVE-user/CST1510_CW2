
import streamlit as st
import base64
import pyotp
import qrcode
from io import BytesIO

from app_model.db import connect_database
from app_model.session import require_login
from pathlib import Path
from app_model.users import (
    get_user,
    save_two_factor_secret,
    enable_two_factor,
    disable_two_factor
)

st.set_page_config(
    page_title="👤 My Profile",
    page_icon="👤",
    layout="wide"
)

# BACKGROUND IMAGE
image_path = str(Path(__file__).resolve().parent.parent / "Tympany AI Driven Nurse Scheduling Revolution in Healthcare.jpg")

try:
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
except FileNotFoundError:
    st.warning("Profile background image not found.")

# LOGIN CHECK
require_login()

st.title("👤 My Profile")
st.caption("Customise your CovidPedia profile.")

username = st.session_state["username"]

conn = connect_database()
user = get_user(conn, username)

if user is None:
    conn.close()
    st.error("Your account could not be found.")
    st.stop()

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

# TWO-FACTOR AUTHENTICATION
st.subheader("🔐 Two-Factor Authentication")

two_factor_enabled = bool(user[6])

if two_factor_enabled:
    st.success("Two-factor authentication is enabled.")

    with st.form("disable_2fa_form"):
        disable_code = st.text_input(
            "Enter your Google Authenticator code to disable 2FA",
            max_chars=6
        )
        disable_submitted = st.form_submit_button("Disable 2FA")

    if disable_submitted:
        if pyotp.TOTP(user[5]).verify(disable_code.strip(), valid_window=1):
            disable_two_factor(conn, username)
            st.session_state.pop("setup_2fa_secret", None)
            st.success("Two-factor authentication has been disabled.")
            st.rerun()
        else:
            st.error("Incorrect verification code.")

else:
    st.info("Two-factor authentication is currently disabled.")

    if st.button("Set up two-factor authentication"):
        st.session_state["setup_2fa_secret"] = pyotp.random_base32()

    if st.session_state.get("setup_2fa_secret"):
        secret = st.session_state["setup_2fa_secret"]

        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=username,
            issuer_name="CovidPedia"
        )

        qr = qrcode.make(provisioning_uri)
        qr_image = BytesIO()
        qr.save(qr_image, format="PNG")
        qr_image.seek(0)

        st.write("1. Open Google Authenticator on your phone.")
        st.write("2. Scan the QR code below.")

        st.image(qr_image, width=220)

        st.write("If you cannot scan the QR code, enter this secret manually:")
        st.code(secret)

        with st.form("verify_2fa_form"):
            verification_code = st.text_input(
                "Enter the six-digit code from your app",
                max_chars=6
            )
            verify_submitted = st.form_submit_button("Verify and enable 2FA")

        if verify_submitted:
            if totp.verify(verification_code.strip(), valid_window=1):
                save_two_factor_secret(conn, username, secret)
                enable_two_factor(conn, username)

                st.session_state.pop("setup_2fa_secret", None)

                st.success("Two-factor authentication is now enabled!")
                st.rerun()
            else:
                st.error("Incorrect code. Please try again.")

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

conn.close()

