

"""
main.py - Week 11: CovidPedia home page and navigation.

Run it: streamlit run main.py
"""

import streamlit as st
import time
import base64
import pyotp
import qrcode

from io import BytesIO
from pathlib import Path

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.records import load_csv
from app_model.session import init_session, log_in, log_out
from app_model.users import (
    get_user,
    login_user,
    register_user,
    reset_password,
    save_two_factor_secret,
    enable_two_factor,
    disable_two_factor,
    is_two_factor_enabled,
    get_two_factor_secret
)


# PAGE SETTINGS
st.set_page_config(
    page_title="CovidPedia🦠",
    layout="wide"
)


# PROJECT IMAGE PATHS
PROJECT_FOLDER = Path(__file__).resolve().parent

HOME_IMAGE = PROJECT_FOLDER / "Futuristic COVID-19 Medical World Map.png"

SIDEBAR_IMAGE = (
    PROJECT_FOLDER /
    "Covid-19 or Coronavirus with copy space 3D Render.jpg"
)


# INITIALISE SESSION
init_session()

defaults = {
    "pending_2fa_username": "",
    "pending_2fa_role": "",
    "two_factor_verified": False,
    "setup_2fa_secret": None,
    "show_reset": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# CACHE SIDEBAR IMAGE
@st.cache_data
def load_sidebar_image(image_path):
    with open(image_path, "rb") as image_file:
        return image_file.read()


# GENERATE QR CODE
def generate_qr_code(secret, username):

    totp = pyotp.TOTP(secret)

    uri = totp.provisioning_uri(
        name=username,
        issuer_name="CovidPedia"
    )

    qr = qrcode.make(uri)

    image = BytesIO()
    qr.save(image, format="PNG")
    image.seek(0)

    return image


# HOME PAGE
def home_page():

    # BACKGROUND IMAGE
    if HOME_IMAGE.is_file():

        with open(HOME_IMAGE, "rb") as image_file:
            encoded_image = base64.b64encode(
                image_file.read()
            ).decode()

        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image:
                    linear-gradient(
                        rgba(0, 20, 50, 0.45),
                        rgba(0, 20, 50, 0.45)
                    ),
                    url("data:image/png;base64,{encoded_image}");

                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                background-repeat: no-repeat;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

    else:
        st.warning(
            "Home background image not found. "
            "Please check that the image is uploaded to GitHub."
        )

    # LOADING ANIMATION
    left, center, right = st.columns([1, 2, 1])

    with center:
        with st.spinner(
            "🦠 CovidPedia is waking up 🥱 ... Please wait !!!"
        ):
            time.sleep(2)

    # DATABASE
    conn = connect_database()
    create_user_table(conn)

    # CREATE RECORDS TABLE IF IT DOES NOT EXIST
    cur = conn.cursor()
    cur.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table' AND name = 'records'
    """)

    if cur.fetchone() is None:

        csv_path = PROJECT_FOLDER / "DATA" / "raw.csv"

        if csv_path.is_file():
            load_csv(conn, csv_path)

        else:
            st.error("COVID-19 dataset DATA/raw.csv not found.")
            conn.close()
            st.stop()

    # WELCOME SECTION
    st.title("Welcome to CovidPedia 🦠")

    st.subheader(
        "A basic space for exploring COVID-19 data and statistics 📊."
    )

    st.markdown("""
    Explore various aspects of the COVID-19 pandemic, including
    detailed data-analysis, visualizations and management of records.

    Please log in or register to access the full features of the application.

    Whether you want to browse the records, explore various trends across
    multiple countries or manage the database by adding your own rows,
    everything is available and prepared for your easy navigation.
    Enjoy your stay! 😄
    """)

    st.divider()

    # EXPLORE SECTION
    st.subheader("✨ Explore CovidPedia")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 🗃️ Data")

        st.write(
            "Browse the COVID-19 records, search and sort them "
            "to find the information you need."
        )

        st.image(
            "https://cdn-icons-png.flaticon.com/512/2813/2813483.png",
            width=70
        )

    with col2:
        st.markdown("### 📊 Dashboard")

        st.write(
            "Explore COVID-19 data through various statistics "
            "and visualizations, including charts and graphs."
        )

        st.image(
            "https://cdn-icons-png.flaticon.com/512/3091/3091130.png",
            width=70
        )

    with col3:
        st.markdown("### 📝 Manage")

        st.write(
            "Add, edit and delete database records "
            "to keep the data up-to-date."
        )

        st.image(
            "https://img.icons8.com/fluency/96/edit-property.png",
            width=70
        )

    st.divider()

    # LOGIN AND REGISTRATION

    if st.session_state["logged_in"]:

        username = st.session_state["username"]

        st.success(
            f"You are successfully logged in as {username} 😄."
        )

        st.write(
            "Use the menu on the left ⬅ to navigate to the other pages."
        )

        # TWO-FACTOR AUTHENTICATION SETTINGS
        st.divider()
        st.subheader("🔐 Account Security")

        if is_two_factor_enabled(conn, username):

            st.success(
                "Two-factor authentication is enabled for your account."
            )

            st.write(
                "Your account is protected by Google Authenticator."
            )

            with st.form("disable_2fa_form"):

                disable_code = st.text_input(
                    "Enter your current 6-digit authenticator code",
                    max_chars=6
                )

                disable_submitted = st.form_submit_button(
                    "Disable 2FA"
                )

            if disable_submitted:

                secret = get_two_factor_secret(conn, username)

                if secret and pyotp.TOTP(secret).verify(
                    disable_code.strip(),
                    valid_window=1
                ):

                    disable_two_factor(conn, username)

                    st.session_state["setup_2fa_secret"] = None

                    st.success(
                        "Two-factor authentication disabled successfully."
                    )

                    st.rerun()

                else:
                    st.error("Incorrect authentication code.")

        else:

            st.info(
                "Two-factor authentication is currently disabled."
            )

            if st.session_state["setup_2fa_secret"] is None:

                if st.button("Enable Two-Factor Authentication 🔐"):

                    st.session_state["setup_2fa_secret"] = (
                        pyotp.random_base32()
                    )

                    st.rerun()

            if st.session_state["setup_2fa_secret"]:

                secret = st.session_state["setup_2fa_secret"]

                st.markdown(
                    "### Step 1: Scan your QR code"
                )

                st.write(
                    "Open Google Authenticator on your phone "
                    "and scan this QR code."
                )

                qr_image = generate_qr_code(secret, username)

                st.image(qr_image, width=220)

                st.markdown(
                    "### Step 2: Verify your authenticator"
                )

                st.write(
                    "Enter the six-digit code displayed in "
                    "Google Authenticator."
                )

                with st.form("enable_2fa_form"):

                    setup_code = st.text_input(
                        "6-digit verification code",
                        max_chars=6
                    )

                    setup_submitted = st.form_submit_button(
                        "Verify and enable 2FA"
                    )

                if setup_submitted:

                    if pyotp.TOTP(secret).verify(
                        setup_code.strip(),
                        valid_window=1
                    ):

                        save_two_factor_secret(
                            conn,
                            username,
                            secret
                        )

                        enable_two_factor(
                            conn,
                            username
                        )

                        st.session_state["setup_2fa_secret"] = None

                        st.success(
                            "Two-factor authentication enabled successfully! 🎉"
                        )

                        st.rerun()

                    else:
                        st.error(
                            "Incorrect code. Please try again."
                        )

                if st.button("Cancel 2FA setup"):

                    st.session_state["setup_2fa_secret"] = None
                    st.rerun()

        # LOGOUT
        st.divider()

        if st.button("Log out"):

            log_out()

            st.session_state["setup_2fa_secret"] = None

            st.rerun()

    else:

        # PENDING TWO-FACTOR VERIFICATION
        if st.session_state["pending_2fa_username"]:

            st.subheader("🔐 Two-Factor Authentication")

            st.info(
                f"Welcome back, {st.session_state['pending_2fa_username']}! "
                "Enter your Google Authenticator code to continue."
            )

            with st.form("login_2fa_form"):

                verification_code = st.text_input(
                    "Enter your 6-digit code",
                    max_chars=6
                )

                verify_submitted = st.form_submit_button(
                    "Verify and log in"
                )

            if verify_submitted:

                pending_username = (
                    st.session_state["pending_2fa_username"]
                )

                user = get_user(conn, pending_username)

                if (
                    user is not None
                    and user[6]
                    and user[5]
                    and pyotp.TOTP(user[5]).verify(
                        verification_code.strip(),
                        valid_window=1
                    )
                ):

                    log_in(user[1], user[3])

                    st.success("Login successful! 😄")
                    st.rerun()

                else:
                    st.error(
                        "Incorrect verification code. Please try again."
                    )

            if st.button("Cancel login"):

                st.session_state["pending_2fa_username"] = ""
                st.session_state["pending_2fa_role"] = ""

                st.rerun()

        else:

            login_tab, register_tab = st.tabs(
                ["Log in", "Register"]
            )

            # LOGIN
            with login_tab:

                with st.form("login_form"):

                    username = st.text_input("Username")

                    password = st.text_input(
                        "Password",
                        type="password"
                    )

                    remember_me = st.checkbox("Remember me 🙌")

                    submitted = st.form_submit_button("Log in")

                if submitted:

                    ok, message = login_user(
                        conn,
                        username,
                        password
                    )

                    if ok:

                        user = get_user(conn, username.strip())

                        # CHECK WHETHER 2FA IS ENABLED
                        if user[6] and user[5]:

                            st.session_state[
                                "pending_2fa_username"
                            ] = user[1]

                            st.session_state[
                                "pending_2fa_role"
                            ] = user[3]

                            st.rerun()

                        else:

                            log_in(user[1], user[3])
                            st.rerun()

                    else:
                        st.error(message)

                # PASSWORD HINT
                if st.button(
                    "Show password hint 🕵️",
                    type="tertiary"
                ):

                    user = get_user(conn, username.strip())

                    if user is None:

                        st.warning(
                            "Type your username first to see the password hint."
                        )

                    elif user[4]:

                        st.markdown(
                            f"<u>Password hint</u>: {user[4]}",
                            unsafe_allow_html=True
                        )

                    else:

                        st.markdown(
                            "<u>Password hint</u>: No password hint was set for this user.",
                            unsafe_allow_html=True
                        )

                # FORGOT PASSWORD
                if st.button(
                    "Forgot password?",
                    type="tertiary"
                ):

                    if not username.strip():

                        st.warning(
                            "Type your username first to reset the password."
                        )

                    else:

                        st.session_state["show_reset"] = True
                        st.session_state["reset_username"] = username.strip()

                if st.session_state.get("show_reset", False):

                    st.subheader("Reset your password")

                    new_password = st.text_input(
                        "New password (8+ characters)",
                        type="password"
                    )

                    confirm_password = st.text_input(
                        "Confirm new password",
                        type="password"
                    )

                    if st.button("Reset password"):

                        if new_password != confirm_password:

                            st.error(
                                "The two passwords do not match."
                            )

                        else:

                            ok, message = reset_password(
                                conn,
                                st.session_state["reset_username"],
                                new_password
                            )

                            if ok:

                                st.success(message)

                                st.session_state["show_reset"] = False

                            else:
                                st.error(message)

            # REGISTRATION
            with register_tab:

                with st.form("register_form"):

                    new_name = st.text_input(
                        "Choose a username"
                    )

                    new_password = st.text_input(
                        "Choose a password (8+ characters)",
                        type="password",
                        key="register_password"
                    )

                    confirm = st.text_input(
                        "Confirm password",
                        type="password",
                        key="register_confirm_password"
                    )

                    password_hint = st.text_input(
                        "Password hint (optional)"
                    )

                    registered = st.form_submit_button(
                        "Register"
                    )

                if registered:

                    if not new_name or not new_password:

                        st.error(
                            "Username and password cannot be empty."
                        )

                    elif new_password != confirm:

                        st.error(
                            "The two passwords do not match."
                        )

                    else:

                        ok, message = register_user(
                            conn,
                            new_name,
                            new_password,
                            password_hint
                        )

                        if ok:
                            st.success(message)

                        else:
                            st.error(message)

    conn.close()


# NAVIGATION

home = st.Page(
    home_page,
    title="Home",
    icon="🏠",
    default=True
)

data = st.Page(
    "pages/1_Data.py",
    title="Data",
    icon="📑"
)

dashboard = st.Page(
    "pages/2_Dashboard.py",
    title="Dashboard",
    icon="📊"
)

manage = st.Page(
    "pages/3_Manage.py",
    title="Manage",
    icon="📝"
)

ask_ai = st.Page(
    "pages/4_Ask_AI.py",
    title="Ask AI",
    icon="🤖"
)

profile = st.Page(
    "pages/5_Profile.py",
    title="Profile",
    icon="👤"
)

pg = st.navigation([
    home,
    data,
    dashboard,
    manage,
    ask_ai,
    profile
])


# SIDEBAR

with st.sidebar:

    if SIDEBAR_IMAGE.is_file():

        image_bytes = load_sidebar_image(
            str(SIDEBAR_IMAGE)
        )

        st.image(
            image_bytes,
            width="stretch"
        )

    else:

        st.error(
            "Sidebar image not found. Check the image filename."
        )

    st.markdown("### 🦠 CovidPedia")
    st.caption("COVID-19 Data Explorer")

    st.divider()

    if st.session_state["logged_in"]:

        st.markdown("### 👤 My Profile")

        st.divider()

        st.markdown(
            f"**{st.session_state['username']}** is logged in."
        )

        st.caption("CovidPedia Member")
        st.success("🟢 Online")

        if st.button(
            "Log out",
            width="stretch"
        ):

            log_out()

            st.session_state["setup_2fa_secret"] = None

            st.rerun()

    else:

        st.markdown("### 👤 Guest Profile")

        st.caption(
            "You are currently browsing as a guest"
        )

        st.info(
            "Log in or register to access all features."
        )


# RUN SELECTED PAGE
pg.run()
