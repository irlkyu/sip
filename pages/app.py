# main.py
import streamlit as st

st.set_page_config(
    page_title="Sip n Chat Cafe",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Raleway:ital,wght@0,100..900;1,100..900&display=swap');

* {
    font-family: 'Montserrat', sans-serif;
}

.main {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); /* Original gradient */
    background-color: #F7E6D4; /* Fallback to cafe theme background */
    color: #4B3535; /* Dark brown text for contrast */
    min-height: 100vh;
}

.hero {
    text-align: center;
    padding: 4rem 2rem;
    background-color: #F7E6D4; /* Cafe theme background */
    border-radius: 20px;
    margin: 2rem auto;
    max-width: 1000px;
    box-shadow: 0 10px 30px rgba(75, 53, 53, 0.1);
}

.hero h1 {
    font-size: 4rem;
    font-weight: 700;
    margin-bottom: 1rem;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    color: #4B3535; /* Dark brown for headings */
}

.hero p {
    font-size: 1.5rem;
    font-weight: 300;
    margin-bottom: 2rem;
    opacity: 0.9;
    color: #4B3535;
}

.btn-container {
    display: flex;
    gap: 1rem;
    justify-content: center;
    margin: 2rem 0;
}

.stButton > button {
    background-color: #4B3535 !important; /* Cafe primary button color */
    color: white !important;
    border: none !important;
    padding: 15px 30px !important;
    border-radius: 50px !important;
    font-size: 1.1rem !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.2);
}

.stButton > button:hover {
    background-color: #3A2929 !important; /* Darker shade on hover */
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(75, 53, 53, 0.3);
}

.features {
    background-color: #ffffff; /* White background for features */
    border-radius: 20px;
    padding: 3rem;
    margin: 2rem auto;
    max-width: 1000px;
    box-shadow: 0 10px 30px rgba(75, 53, 53, 0.1);
}

.features h2 {
    color: #4B3535;
}

.feature-card {
    background-color: #F7E6D4; /* Light cream background for cards */
    border-radius: 15px;
    padding: 2rem;
    margin: 1rem;
    text-align: center;
    border: 1px solid #4B3535;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.1);
}

.feature-card h3 {
    font-size: 1.5rem;
    margin: 1rem 0;
    color: #4B3535;
}

.feature-card p {
    opacity: 0.8;
    color: #4B3535;
}

.footer {
    text-align: center;
    padding: 2rem;
    margin-top: 3rem;
    background-color: #4B3535; /* Dark brown footer */
    color: white;
    border-radius: 15px;
    max-width: 1000px;
    margin-left: auto;
    margin-right: auto;
}
</style>
""", unsafe_allow_html=True)

def main():
    st.markdown("""
    <div class="hero">
        <h1>☕ Sip n Chat</h1>
        <p>Welcome to your favorite neighborhood cafe</p>
        <div class="btn-container">
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎯 Customer Kiosk", use_container_width=True):
            st.switch_page("pages/3_Customer_Kiosk.py")
    
    with col2:
        if st.button("🔧 Admin Dashboard", use_container_width=True):
            st.switch_page("pages/2_Admin_Dashboard.py")

    with col3:
        if st.button("📋 Load Menu Data", use_container_width=True):
            st.switch_page("pages/load_menu.py")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div class="features">
        <h2 style="text-align: center; margin-bottom: 2rem;">What We Offer</h2>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 1rem;">
            <div class="feature-card">
                <h3>🧋 Specialty Drinks</h3>
                <p>Handcrafted coffee, milk tea, and refreshing beverages made with love</p>
            </div>
            <div class="feature-card">
                <h3>🤖 AI Recommendations</h3>
                <p>Get personalized drink suggestions from our AI barista</p>
            </div>
            <div class="feature-card">
                <h3>📱 Easy Ordering</h3>
                <p>Simple, intuitive ordering system with instant updates</p>
            </div>
            <div class="feature-card">
                <h3>🎯 Quick Service</h3>
                <p>Fast preparation and delivery for your convenience</p>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <p>© 2024 Sip n Chat Cafe. All rights reserved.</p>
        <p>Experience the future of cafe ordering today!</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()