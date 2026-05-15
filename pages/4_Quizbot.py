import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import google.generativeai as genai
import re

st.set_page_config(
    page_title="AI Barista - Sip n Chat",
    page_icon="🤖",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Raleway:ital,wght@0,100..900;1,100..900&display=swap');

* {
    font-family: 'Raleway', 'Montserrat', sans-serif;
}

.main {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
}

.stButton > button {
    background-color: #4B3535 !important;
    color: white !important;
    border: none !important;
    padding: 12px 24px !important;
    border-radius: 8px !important;
    font-size: 14px !important;
    font-weight: 500 !important;
    margin: 8px 0 !important;
    transition: all 0.3s ease !important;
}

.stButton > button:hover {
    background-color: #3A2929 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.3);
}

.chat-container {
    background: white;
    border-radius: 20px;
    padding: 2rem;
    margin: 2rem auto;
    max-width: 800px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
}

.chat-header {
    text-align: center;
    margin-bottom: 2rem;
}

.chat-messages {
    max-height: 400px;
    overflow-y: auto;
    margin-bottom: 1rem;
    padding: 1rem;
    background: #f8f9fa;
    border-radius: 15px;
}

.message {
    margin: 1rem 0;
    padding: 1rem;
    border-radius: 15px;
    max-width: 80%;
}

.user-message {
    background: #667eea;
    color: white;
    margin-left: auto;
    text-align: right;
}

.assistant-message {
    background: #e9ecef;
    color: #333;
    margin-right: auto;
}

.recommendation-card {
    background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
    color: white;
    border-radius: 15px;
    padding: 1.5rem;
    margin: 1rem 0;
    text-align: center;
}

.action-buttons {
    display: flex;
    gap: 1rem;
    margin-top: 1rem;
}

.primary-btn {
    background: linear-gradient(135deg, #4B3535 0%, #6D4C4C 100%) !important;
}

.secondary-btn {
    background: linear-gradient(135deg, #a05252 0%, #8B4513 100%) !important;
}
</style>
""", unsafe_allow_html=True)

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'recommended_product' not in st.session_state:
    st.session_state.recommended_product = None
if 'products' not in st.session_state:
    st.session_state.products = []
if 'gemini_api_key_set' not in st.session_state:
    st.session_state.gemini_api_key_set = False

def _firebase_credentials():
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
        firebase_admin.initialize_app(_firebase_credentials())
    db = firestore.client()
except Exception as e:
    st.error(f"Database connection error: {e}")
    st.stop()

def get_products():
    try:
        products_ref = db.collection("products")
        products = products_ref.stream()
        
        product_list = []
        for product in products:
            prod_data = product.to_dict()
            product_list.append({
                "id": product.id,
                "name": prod_data.get('name', ''),
                "price": float(prod_data.get('price', 0)),
                "description": prod_data.get('description', ''),
                "category": prod_data.get('category', ''),
                "base": prod_data.get('base', ''),
                "temperature": prod_data.get('temperature', ''),
                "sweetness_level": prod_data.get('sweetness_level', ''),
                "size_options": prod_data.get('size_options', {}),
                "add_ons": prod_data.get('add_ons', [])
            })
        
        return product_list
    except Exception as e:
        st.error(f"Error fetching products: {str(e)}")
        return []

def generate_system_prompt(products):
    """Generate system prompt with current menu information."""
    menu_text = "Available Menu Items:\n\n"
    for product in products:
        menu_text += f"- {product['name']} (₱{product['price']:.0f}): {product['description']} "
        menu_text += f"[Category: {product['category']}, Base: {product['base']}, "
        menu_text += f"Temperature: {product['temperature']}, Sweetness: {product['sweetness_level']}"
        if product.get('size_options'):
            menu_text += f", Sizes: {', '.join([f'{s}:{p:.0f}' for s,p in product['size_options'].items()])}"
        if product.get('add_ons'):
            menu_text += f", Add-ons: {', '.join(product['add_ons'])} (+₱10 each)"
        menu_text += "]\n"
    
    system_prompt = f"""You are an AI barista for Sip n Chat cafe. Your role is to help customers find the perfect drink based on their preferences.

{menu_text}

IMPORTANT RULES:
1. Only recommend drinks that are ACTUALLY on the menu above. If a customer asks for something not on the menu, politely state it's not available and suggest alternatives from the menu.
2. After a brief conversation (2-4 exchanges), recommend exactly ONE product.
3. Wrap the recommended product name in triple angle brackets like this: <<<Product Name>>>
4. Be friendly, conversational, and helpful.
5. Ask about preferences like temperature, sweetness, flavor profiles, base (coffee, tea, fruit), etc.
6. If unsure, recommend based on popularity (e.g., Spanish Latte, Wintermelon Milk Tea are popular).
7. Do not mention prices in your recommendation, just the product name.

Example response with recommendation:
"Based on your preference for sweet, cold drinks, I'd recommend our <<<Spanish Latte>>>! It's a sweet Spanish-style latte that's perfect for a refreshing treat."

Start by greeting the customer and asking about their preferences."""
    
    return system_prompt

def initialize_gemini():
    """Initialize Gemini AI with API key from st.secrets."""
    try:
        API_KEY = st.secrets["gemini"]["api_key"]
        if not API_KEY:
            st.warning("⚠️ Gemini API key not found in `st.secrets['gemini']['api_key']`. AI recommendations will be simulated.")
            st.session_state.gemini_api_key_set = False
            return None
        
        genai.configure(api_key=API_KEY)
        st.session_state.gemini_api_key_set = True
        return genai.GenerativeModel('gemini-1.5-flash')
    except KeyError:
        st.warning("⚠️ Gemini API key not found in `st.secrets['gemini']['api_key']`. AI recommendations will be simulated.")
        st.session_state.gemini_api_key_set = False
        return None
    except Exception as e:
        st.error(f"Error initializing Gemini AI: {str(e)}. AI recommendations will be simulated.")
        st.session_state.gemini_api_key_set = False
        return None

def get_ai_response(user_input, chat_history, products):
    """Get response from Gemini AI or a deterministic fallback."""
    model = initialize_gemini()
    
    if not st.session_state.gemini_api_key_set or model is None:
        return get_fallback_ai_response(user_input, chat_history, products)

    try:
        conversation_for_gemini = []
        system_prompt = generate_system_prompt(products)
        conversation_for_gemini.append({"role": "user", "parts": [system_prompt]})
        conversation_for_gemini.append({"role": "model", "parts": ["Hello! I'm your AI barista at Sip n Chat. I'd love to help you find the perfect drink! Could you tell me what kind of flavors you're in the mood for today?"]})
        for msg in chat_history:
            conversation_for_gemini.append({"role": msg["role"], "parts": [msg["content"]]})
        conversation_for_gemini.append({"role": "user", "parts": [user_input]})
        response = model.generate_content(conversation_for_gemini)
        return response.text
        
    except Exception as e:
        st.error(f"Gemini AI encountered an error: {str(e)}. Falling back to simulated response.")
        return get_fallback_ai_response(user_input, chat_history, products)

def get_fallback_ai_response(user_input, chat_history, products):
    st.info("Using simulated AI response (Gemini API not configured or failed).")

    if len(chat_history) < 2:
        return "Hello! I'm your AI barista at Sip n Chat. I'd love to help you find the perfect drink! Could you tell me what kind of flavors you're in the mood for today? ☕"
    elif len(chat_history) == 2:
        if "sweet" in user_input.lower() and "cold" in user_input.lower():
            return "Sounds delicious! How about something with coffee or tea as a base? Or perhaps a fruity option? I'm thinking of a <<<Spanish Latte>>> for you!"
        elif "hot" in user_input.lower():
            return "A warm drink, perfect! Do you prefer coffee or tea? I could recommend a comforting <<<Cappuccino>>>."
        else:
            return "Interesting! To help me narrow it down, do you prefer something hot or cold, and any specific flavors like fruity, creamy, or strong coffee? I might suggest a refreshing <<<Wintermelon Milk Tea>>>."
    else:
        popular_items = ["Spanish Latte", "Wintermelon Milk Tea", "Matcha Latte"]
        for item_name in popular_items:
            if any(p['name'] == item_name for p in products):
                return f"Based on our chat, I think you'd really enjoy our popular <<<{item_name}>>>!"
        return "I'm having a bit of trouble understanding your preferences right now, but a classic <<<Spanish Latte>>> is always a great choice!"


def extract_recommendation(text):
    match = re.search(r'<<<([^>]+)>>>', text)
    if match:
        return match.group(1).strip()
    return None


def add_to_cart(product, size=None, add_ons=None, quantity=1):
    st.session_state.setdefault("cart", [])
    base_price = product["price"]
    if size and size in product.get("size_options", {}):
        base_price = product["size_options"][size]
    selected_add_ons = add_ons or []
    final_price = base_price + len(selected_add_ons) * 10
    cart_item_id = f"{product['id']}_{size or 'NoSize'}_{'_'.join(sorted(selected_add_ons))}"
    cart_item = {
        "id": cart_item_id,
        "product_id": product["id"],
        "name": product["name"],
        "base_price": base_price,
        "final_price": final_price,
        "description": product["description"],
        "size": size,
        "add_ons": selected_add_ons,
        "quantity": quantity,
        "category": product["category"],
    }
    for item in st.session_state.cart:
        if (
            item["product_id"] == cart_item["product_id"]
            and item["size"] == cart_item["size"]
            and set(item["add_ons"]) == set(cart_item["add_ons"])
        ):
            item["quantity"] += quantity
            st.success(f"➕ Added another {product['name']} to cart!")
            return
    st.session_state.cart.append(cart_item)
    st.success(f"✅ Added {product['name']} to cart!")


def add_to_cart_from_recommendation(product_name, products):
    st.session_state.setdefault("cart", [])
    product = next((p for p in products if p["name"].lower() == product_name.lower()), None)
    if not product:
        st.error(f"Could not find '{product_name}' in the menu. Please select from the menu manually.")
        return
    default_size = None
    if product.get("size_options"):
        default_size = list(product["size_options"].keys())[0]
    add_to_cart(product, size=default_size, add_ons=[], quantity=1)


def save_ai_chat(chat_history, recommended_item=None):
    try:
        db.collection("ai_chats").add({
            "chat_history": chat_history,
            "recommended_item": recommended_item,
            "timestamp": firestore.SERVER_TIMESTAMP,
        })
    except Exception as e:
        st.error(f"Error saving AI chat: {e}")


def main():
    st.markdown("""
    <div class="chat-container">
        <div class="chat-header">
            <h1>🤖 AI Barista</h1>
            <p>Chat with our AI assistant to get personalized drink recommendations!</p>
        </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.products:
        st.session_state.products = get_products()
    
    st.markdown('<div class="chat-messages">', unsafe_allow_html=True)

    if not st.session_state.chat_history:
        st.markdown("""
        <div class="message assistant-message">
            <strong>AI Barista:</strong><br>
            Hello! I'm your AI barista at Sip n Chat. I'd love to help you find the perfect drink! 
            Could you tell me what kind of flavors you're in the mood for today? ☕
        </div>
        """, unsafe_allow_html=True)
    else:
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="message user-message">
                    <strong>You:</strong><br>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="message assistant-message">
                    <strong>AI Barista:</strong><br>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.session_state.recommended_product:
        st.markdown(f"""
        <div class="recommendation-card">
            <h3>🎉 Recommended for you!</h3>
            <h2>{st.session_state.recommended_product}</h2>
            <p>Based on our conversation, this seems like your perfect match!</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="action-buttons">', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Add to Cart", type="primary", use_container_width=True, 
                        key="add_recommendation"):
                add_to_cart_from_recommendation(st.session_state.recommended_product, st.session_state.products)
                save_ai_chat(st.session_state.chat_history, st.session_state.recommended_product)
                st.session_state.recommended_product = None
                st.session_state.chat_history = []
                st.switch_page("pages/3_Customer_Kiosk.py")

        with col2:
            if st.button("Go to Kiosk", type="secondary", use_container_width=True,
                        key="go_to_kiosk"):
                save_ai_chat(st.session_state.chat_history, st.session_state.recommended_product)
                st.session_state.recommended_product = None
                st.session_state.chat_history = []
                st.switch_page("pages/3_Customer_Kiosk.py")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    if not st.session_state.recommended_product:
        user_input = st.text_input("Type your message here...", key="user_input")
        if st.button("Send", key="send_message") and user_input.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            ai_response = get_ai_response(user_input, st.session_state.chat_history, st.session_state.products)
            st.session_state.chat_history.append({"role": "assistant", "content": ai_response})
            recommended_product = extract_recommendation(ai_response)
            if recommended_product:
                if any(p['name'].lower() == recommended_product.lower() for p in st.session_state.products):
                    st.session_state.recommended_product = recommended_product
                else:
                    st.session_state.chat_history.append({"role": "assistant", "content": f"I apologize, it seems I recommended something not currently on our menu. How about our popular <<<Spanish Latte>>> instead?"})
                    st.session_state.recommended_product = "Spanish Latte"
            
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Start New Conversation", use_container_width=True, type="secondary"):
            if st.session_state.recommended_product:
                save_ai_chat(st.session_state.chat_history, st.session_state.recommended_product)
            st.session_state.chat_history = []
            st.session_state.recommended_product = None
            st.rerun()
    
    with col2:
        if st.button("← Back to Kiosk", use_container_width=True, type="secondary"):
            if st.session_state.recommended_product:
                save_ai_chat(st.session_state.chat_history, st.session_state.recommended_product)
            st.session_state.recommended_product = None
            st.session_state.chat_history = []
            st.switch_page("pages/3_Customer_Kiosk.py")

main()