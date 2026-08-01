import streamlit as st
from auth.auth_service import login_user


def login():

    st.title("🔐 Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):

        user = login_user(username, password)

        if user:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.success("Login Successful!")
            st.rerun()

        else:
            st.error("Invalid Username or Password")