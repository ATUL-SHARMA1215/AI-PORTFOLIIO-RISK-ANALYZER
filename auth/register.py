import streamlit as st
from auth.auth_service import register_user


def register():

    st.title("📝 Register")

    username = st.text_input("Create Username")
    password = st.text_input("Create Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")

    if st.button("Register"):

        if username == "" or password == "":
            st.warning("Please fill all fields.")

        elif password != confirm_password:
            st.error("Passwords do not match.")

        else:
            success = register_user(username, password)

            if success:
                st.success("Registration Successful! You can now log in.")

            else:
                st.error("Username already exists.")