
"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user, reset_password

st.set_page_config(page_title="CovidPedia🦠", layout="wide")

with st.sidebar:
    st.image(
        "/Users/user/Desktop/CST1510/CST1510_CW2/Covid-19 or Coronavirus with copy space 3D Render.jpg",
        use_container_width=True
    )
    st.markdown("### 🦠 CovidPedia")
    st.caption("COVID-19 Data Explorer")
    
init_session()

left,center,right = st.columns([1, 2, 1])
with center:
    with st.spinner("🦠 CovidPedia is waking up 🥱 ... Please wait!"):
               import time
               time.sleep(2)  # Simulate a delay for loading data

    conn = connect_database()
    create_user_table(conn)


st.title("Welcome to CovidPedia 🦠")
st.subheader("A basic space for exploring COVID-19 data and statistics 📊.")

st.markdown("""
Explore various aspects of the COVID-19 pandemic, including detailed data-analysis, visualizations and management of records.
Please log in or register to access the full features of the application.
Whether you want to browse the records, explore various trends across multiplle countries or manage the database by adding your own rows, everything is available and prepared for yopur easy navigation. Enjoy your stay! 😄
""")
st.divider()

st.subheader("✨ Explore CovidPedia")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("### 🗃️ Data")
    st.write("""Browse the COVID-19 records, search and sort them to find the information you need.""")

    st.image("https://cdn-icons-png.flaticon.com/512/2813/2813483.png", width=70)

with col2:
    st.markdown("### 📊 Dashboard")
    st.write("""Explore COVID-19 data through various statistics and visualizations, including charts and
graphs.""")
    st.image("https://cdn-icons-png.flaticon.com/512/3091/3091130.png", width=70)

with col3:
    st.markdown("### 📝 Manage")
    st.write("""Add, edit and delete database records to keep the data up-to-date.""")
    st.image("https://img.icons8.com/fluency/96/edit-property.png", width=70)

st.divider()
 
if st.session_state["logged_in"]:
    st.success(f"You are successfully logged in as {st.session_state['username']}😄.")
    st.write("Use the menu on the left ⬅ to navigate to the other pages.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            remember_me = st.checkbox("Remember me 🙌")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])
                st.rerun()
            else:
                st.error(message)

        if st.button("Show password hint 🕵️", type="tertiary"):
            user = get_user(conn, username.strip())
            if user is None:
                st.warning("Type your username first to see the password hint.")
            elif user[4]:
                st.markdown(f"<u>Password hint</u>: {user[4]}", unsafe_allow_html=True)
            else:
                st.markdown("<u>Password hint</u>: No passwordhint was set for this user.", unsafe_allow_html=True)

        if st.button("Forgot password?", type="tertiary"):
            if not username.strip():
                st.warning("Type your username first to reset the password.")
            else:
                st.session_state["show_reset"] = True

        if st.session_state.get("show_reset", False):
            new_password = st.text_input("New password (8+ characters)", type="password")
            confirm_password = st.text_input("Confirm new password", type="password")

            if st.button("Reset password"):
                if new_password != confirm_password:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = reset_password(conn, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password", key="reset_password")
            confirm = st.text_input("Confirm password", type="password", key="reset_confirm_pasword")
            password_hint = st.text_input("Password hint (optional)")
            registered = st.form_submit_button("Register")

        if registered:
            if not new_name or not new_password:
                st.error("Username and password cannot be empty.")
            elif new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password, password_hint)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
