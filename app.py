import streamlit as st
import firebase_admin
import pyrebase
from firebase_admin import credentials, firestore

_APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Poppins:ital,wght@0,100;0,200;0,300;0,400;0,500;0,600;0,700;0,800;0,900;1,100;1,200;1,300;1,400;1,500;1,600;1,700;1,800;1,900&family=Raleway:ital,wght@0,100..900;1,100..900&display=swap');

* {
    font-family: 'Poppins', 'Montserrat', 'Raleway', sans-serif;
}

.main {
    background-color: #F7E6D4;
}

.stButton > button {
    background-color: #4B3535;
    color: white;
    border: none;
    padding: 12px 24px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 500;
    margin: 8px 0;
    transition: all 0.3s ease;
}

.stButton > button:hover {
    background-color: #3A2929;
    color: white;
    transform: translateY(-2px);
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.2);
}

h1, h2, h3, h4, h5, h6 {
    color: #4B3535;
    font-family: 'Montserrat', sans-serif;
    font-weight: 600;
}

.css-1d391kg, .css-1v3fvcr {
    background-color: #F7E6D4;
}

.streamlit-expanderHeader {
    background-color: #4B3535;
    color: white;
    border-radius: 8px;
    padding: 10px;
}

.streamlit-expanderContent {
    background-color: white;
    border-radius: 0 0 8px 8px;
    padding: 15px;
}

.stTextInput > div > div > input {
    border-radius: 8px;
    border: 2px solid #4B3535;
    padding: 10px;
}

.stSelectbox > div > div {
    border-radius: 8px;
    border: 2px solid #4B3535;
}

.stDataFrame {
    border-radius: 8px;
    overflow: hidden;
}

.stAlert {
    border-radius: 8px;
}

.card {
    background: white;
    border-radius: 12px;
    padding: 20px;
    margin: 10px 0;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    border: 1px solid #e0e0e0;
}

.card-title {
    color: #4B3535;
    font-size: 18px;
    font-weight: 600;
    margin-bottom: 10px;
}

.card-content {
    color: #666;
    font-size: 14px;
}
</style>
"""


def _init_session_state() -> None:
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("cart", [])
    st.session_state.setdefault("page", "main")


def _init_firebase() -> None:
    try:
        firebase_config = {
            "apiKey": st.secrets["firebase"]["apiKey"],
            "authDomain": st.secrets["firebase"]["authDomain"],
            "projectId": st.secrets["firebase"]["projectId"],
            "storageBucket": st.secrets["firebase"]["storageBucket"],
            "messagingSenderId": st.secrets["firebase"]["messagingSenderId"],
            "appId": st.secrets["firebase"]["appId"],
            "databaseURL": st.secrets["firebase"]["databaseURL"],
        }
        firebase = pyrebase.initialize_app(firebase_config)
        auth = firebase.auth()
        if not firebase_admin._apps:
            admin = st.secrets["admin"]
            firebase_admin.initialize_app(
                credentials.Certificate(
                    {
                        "type": admin["type"],
                        "project_id": admin["project_id"],
                        "private_key_id": admin["private_key_id"],
                        "private_key": admin["private_key"].replace("\\n", "\n"),
                        "client_email": admin["client_email"],
                        "client_id": admin["client_id"],
                        "auth_uri": admin["auth_uri"],
                        "token_uri": admin["token_uri"],
                        "auth_provider_x509_cert_url": admin["auth_provider_x509_cert_url"],
                        "client_x509_cert_url": admin["client_x509_cert_url"],
                    }
                )
            )
        db = firestore.client()
    except Exception as e:
        st.error(f"Firebase initialization error: {e}")


def main_page() -> None:
    st.markdown(
        """
    <div style='text-align: center; padding: 40px 0;'>
        <h1 style='font-size: 3rem; margin-bottom: 20px; color: #4B3535;'>☕ Sip n Chat</h1>
        <p style='font-size: 1.2rem; color: #666; margin-bottom: 40px;'>Cafe Management System</p>
    </div>
    """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            """
        <div class='card'>
            <h3 class='card-title'>Admin Portal</h3>
            <p class='card-content'>Access analytics and management tools for your cafe operations.</p>
        </div>
        """,
            unsafe_allow_html=True,
        )
        if st.button("Admin Login", key="admin_login", use_container_width=True):
            st.session_state.page = "admin_login"
            st.rerun()
    with col2:
        st.markdown(
            """
        <div class='card'>
            <h3 class='card-title'>Customer Portal</h3>
            <p class='card-content'>Browse our menu and place orders through our digital kiosk.</p>
        </div>
        """,
            unsafe_allow_html=True,
        )
        if st.button("Customer Kiosk", key="customer_kiosk", use_container_width=True):
            st.session_state.page = "customer_kiosk"
            st.rerun()


st.set_page_config(
    page_title="Sip n Chat - Cafe Management",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(_APP_CSS, unsafe_allow_html=True)
_init_session_state()
_init_firebase()

_page = st.session_state.page
if _page == "main":
    main_page()
elif _page == "admin_login":
    st.switch_page("pages/1_Admin_Login.py")
elif _page == "admin_dashboard":
    st.switch_page("pages/2_Admin_Dashboard.py")
elif _page == "customer_kiosk":
    st.switch_page("pages/3_Customer_Kiosk.py")
elif _page == "quizbot":
    st.switch_page("pages/4_Quizbot.py")
