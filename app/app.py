"""PawMatch login page. Run this file with: streamlit run app.py"""

import streamlit as st

from pawmatch_auth import authenticate_user, initialise_database, validate_login
from pawmatch_style import apply_pawmatch_style

st.set_page_config(
    page_title="PawMatch | Login",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

initialise_database()
apply_pawmatch_style()

# Initialize login status for visitors who do not yet have a session.
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


# Redirect authenticated users based on their account role.
if st.session_state.logged_in:
    if st.session_state.get("role") == "admin":
        st.switch_page("pages/7_Admin_Dashboard.py")
    st.switch_page("pages/1_Home.py")
else:

    with st.container(key="auth_card"):
        # Separate PawMatch information from the login form for a clearer layout.
        left, right = st.columns([1.05, 0.95], gap="large")

        with left:
            with st.container(key="login_pink_panel"):
                st.markdown(
                    """
                    <div class="paw-logo">🐾</div>
                    <p class="eyebrow">PawMatch</p>
                    <h1 class="brand-title">Find a companion who fits your life.</h1>
                    <p class="brand-copy">
                        PawMatch compares an animal's needs with your home and lifestyle
                        so that suitability comes before appearance.
                    </p>
                    <p class="benefit"><span class="tick">✓</span>Personalised compatibility scores</p>
                    <p class="benefit"><span class="tick">✓</span>Clear reasons behind every match</p>
                    <p class="benefit"><span class="tick">✓</span>Animal welfare placed first</p>
                    """,
                    unsafe_allow_html=True,
                )

        with right:
            with st.container(key="login_form_panel"):
                st.markdown(
                    """
                    <p class="eyebrow" style="color:#dc548e;">Welcome back</p>
                    <h2 class="form-title">Login to continue</h2>
                    <p class="form-copy">
                        Enter your email address or administrator username and password.
                    </p>
                    """,
                    unsafe_allow_html=True,
                )

                # Keep validation messages visible after Streamlit reruns the page.
                previous_errors = st.session_state.get("login_errors", {})

                # Submit the identifier and password together rather than on every edit.
                with st.form("login_form", clear_on_submit=False, border=False):
                    with st.container(
                        key=(
                            "login_identifier_error"
                            if "identifier" in previous_errors
                            else "login_identifier_field"
                        )
                    ):
                        identifier = st.text_input(
                            "Email address or username",
                            placeholder="name@example.com or admin123",
                            key="login_identifier",
                            autocomplete="username",
                        )
                        if "identifier" in previous_errors:
                            st.markdown(
                                f'<p class="field-error">{previous_errors["identifier"]}</p>',
                                unsafe_allow_html=True,
                            )

                    with st.container(
                        key=(
                            "login_password_error"
                            if "password" in previous_errors
                            else "login_password_field"
                        )
                    ):
                        # Mask the password characters on screen while the user types.
                        password = st.text_input(
                            "Password",
                            type="password",
                            placeholder="Enter your password",
                            key="login_password",
                            autocomplete="current-password",
                        )
                        if "password" in previous_errors:
                            st.markdown(
                                f'<p class="field-error">{previous_errors["password"]}</p>',
                                unsafe_allow_html=True,
                            )

                    submitted = st.form_submit_button(
                        "Log in",
                        type="primary",
                        icon=":material/login:",
                        width="stretch",
                    )

                if submitted:
                    # Check input presence and format before checking stored credentials.
                    errors, cleaned_identifier = validate_login(identifier, password)
                    if errors:
                        # Show field-specific errors and stop the login attempt.
                        st.session_state.login_errors = errors
                        st.rerun()

                    # Verify the credentials against the registered account details.
                    user = authenticate_user(cleaned_identifier, password)
                    if user is None:
                        st.session_state.login_errors = {
                            "password": "The email address or password is incorrect."
                        }
                        st.rerun()

                    # Save the authenticated user in session state for page access.
                    st.session_state.login_errors = {}
                    # Do not carry a previous user's questionnaire completion screen into login.
                    st.session_state.pop("questionnaire_just_completed", None)
                    st.session_state.logged_in = True
                    st.session_state.user_id = user["user_id"]
                    st.session_state.user_name = user["name"]
                    st.session_state.user_email = user["email"]
                    st.session_state.role = user["role"]
                    st.rerun()

                st.markdown(
                    '<div class="divider"><span>New to PawMatch?</span></div>',
                    unsafe_allow_html=True,
                )

                # Let new visitors navigate to the registration page.
                if st.button("Create an account", key="secondary_button", width="stretch"):
                    st.switch_page("pages/2_Registration.py")
