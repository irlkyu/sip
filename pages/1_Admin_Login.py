import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(
    page_title="Admin Login - Sip n Chat",
    page_icon="🔒",
    layout="centered",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Raleway:ital,wght@0,100..900;1,100..900&display=swap');

* {
    font-family: 'Montserrat', sans-serif;
}

.main {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
}

.login-container {
    background: white;
    border-radius: 20px;
    padding: 3rem;
    box-shadow: 0 15px 35px rgba(0,0,0,0.1);
    width: 100%;
    max-width: 400px;
}

.login-header {
    text-align: center;
    margin-bottom: 2rem;
}

.login-header h1 {
    color: #4B3535;
    font-size: 2.5rem;
    margin-bottom: 0.5rem;
}

.login-header p {
    color: #718096;
    font-size: 1rem;
}

.stButton > button {
    background: linear-gradient(135deg, #4B3535 0%, #6D4C4C 100%) !important;
    color: white !important;
    border: none !important;
    padding: 12px 24px !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    margin: 8px 0 !important;
    transition: all 0.3s ease !important;
    width: 100% !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #3A2929 0%, #5A3C3C 100%) !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.3);
}

.stTextInput > div > div > input {
    border-radius: 8px !important;
    border: 2px solid #4B3535 !important;
    padding: 12px 16px !important;
    font-size: 14px !important;
    color: #4B3535 !important;
    transition: all 0.3s ease !important;
}

.stTextInput > div > div > input:focus {
    border-color: #4B3535 !important;
    box-shadow: 0 0 0 3px rgba(75, 53, 53, 0.2) !important;
}
</style>
""",
    unsafe_allow_html=True,
)


def _firebase_cred():
    if "firebase" in st.secrets:
        fb = st.secrets["firebase"]
        return credentials.Certificate(
            {
                "type": fb["type"],
                "project_id": fb["project_id"],
                "private_key_id": fb["private_key_id"],
                "private_key": fb["private_key"].replace("\\n", "\n"),
                "client_email": fb["client_email"],
                "client_id": fb["client_id"],
                "auth_uri": fb["auth_uri"],
                "token_uri": fb["token_uri"],
                "auth_provider_x509_cert_url": fb["auth_provider_x509_cert_url"],
                "client_x509_cert_url": fb["client_x509_cert_url"],
            }
        )
    return credentials.Certificate("serviceAccountKey.json")


try:
    if not firebase_admin._apps:
        firebase_admin.initialize_app(_firebase_cred())
    db = firestore.client()
except Exception as e:
    st.error(f"Firebase initialization failed: {e}")
    st.stop()


def main():
    st.markdown(
        """
    <div class="login-container">
        <div class="login-header">
            <h1>🔒 Admin Login</h1>
            <p>Welcome to Sip n Chat Administration</p>
        </div>
    """,
        unsafe_allow_html=True,
    )
    email = st.text_input("Email Address", placeholder="admin@example.com")
    password = st.text_input("Password", type="password", placeholder="Enter your password")
    if st.button("Login", type="primary"):
        if email == "admin@sipnchat.com" and password == "admin123":
            st.session_state.user = {"email": email, "role": "admin"}
            st.success("Login successful!")
            st.switch_page("pages/2_Admin_Dashboard.py")
        else:
            st.error("Invalid credentials. Please try again.")
    st.markdown(
        """
    <div style="text-align: center; margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #e2e8f0;">
        <p style="color: #718096; font-size: 0.9rem;">
            For demo purposes: admin@sipnchat.com / admin123
        </p>
    </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


main()
