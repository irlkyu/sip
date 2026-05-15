import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(
    page_title="Customer Kiosk - Sip n Chat",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,100..900;1,100..900&family=Raleway:ital,wght@0,100..900;1,100..900&display=swap');
    
* {
    font-family: 'Raleway', 'Montserrat', sans-serif;
}

.main {
    background-color: #F7E6D4;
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
    width: 100% !important;
}

.stButton > button:hover {
    background-color: #3A2929 !important;
    transform: translateY(-1px);
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.3);
}

h1, h2, h3, h4, h5, h6 {
    color: #4B3535;
    font-weight: 600;
    font-family: 'Montserrat', sans-serif;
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

.stSelectbox > div > div {
    border-radius: 8px !important;
    border: 2px solid #4B3535 !important;
}

.product-card {
    background: #ffffff;
    border-radius: 16px;
    padding: 1.5rem;
    margin: 1rem 0;
    border: 2px solid #4B3535;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.15);
    transition: transform 0.2s ease;
}

.product-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 12px rgba(75, 53, 53, 0.25);
}

.product-title {
    color: #4B3535;
    font-size: 1.25rem;
    font-weight: 600;
    margin-bottom: 0.5rem;
    font-family: 'Montserrat', sans-serif;
}

.product-price {
    color: #4B3535;
    font-size: 1.5rem;
    font-weight: 700;
    margin: 0.5rem 0;
    font-family: 'Montserrat', sans-serif;
}

.product-description {
    color: #4B3535;
    opacity: 0.8;
    margin: 0.5rem 0;
    font-family: 'Raleway', sans-serif;
}

.cart-item {
    background: #ffffff;
    border-radius: 12px;
    padding: 1rem;
    margin: 0.5rem 0;
    border: 2px solid #4B3535;
    box-shadow: 0 2px 6px rgba(75, 53, 53, 0.1);
}

.checkout-form {
    background: #ffffff;
    border-radius: 16px;
    padding: 2rem;
    border: 2px solid #4B3535;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.15);
}

.secondary-btn {
    background-color: #a05252 !important;
}

.secondary-btn:hover {
    background-color: #8B4513 !important;
}

.tab-container {
    background: #ffffff;
    border-radius: 16px;
    padding: 1.5rem;
    border: 2px solid #4B3535;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.15);
    margin: 1rem 0;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background-color: #F7E6D4;
    padding: 8px;
    border-radius: 12px;
    border: 2px solid #4B3535;
}

.stTabs [data-baseweb="tab"] {
    background-color: #F7E6D4;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 500;
    color: #4B3535;
    transition: all 0.3s ease;
    font-family: 'Montserrat', sans-serif;
}

.stTabs [aria-selected="true"] {
    background-color: #4B3535 !important;
    color: white !important;
}

.stNumberInput > div > div > input {
    border-radius: 8px !important;
    border: 2px solid #4B3535 !important;
    padding: 8px 12px !important;
}

.ai-recommendation-button {
    background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%) !important;
    color: white !important;
    border: none !important;
    padding: 15px 30px !important;
    border-radius: 12px !important;
    font-size: 16px !important;
    font-weight: 600 !important;
    margin: 1rem 0 !important;
    transition: all 0.3s ease !important;
    font-family: 'Montserrat', sans-serif;
}

.ai-recommendation-button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 12px rgba(255, 107, 107, 0.3) !important;
}
</style>
""", unsafe_allow_html=True)

if 'cart' not in st.session_state:
    st.session_state.cart = []
if 'current_tab' not in st.session_state:
    st.session_state.current_tab = "Menu"
if 'customer_info' not in st.session_state:
    st.session_state.customer_info = {"name": "", "phone": "", "wants_feedback": False}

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
    st.error(f"Firebase initialization failed: {e}")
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

def add_to_cart(product, size=None, add_ons=None, quantity=1):
    if 'cart' not in st.session_state:
        st.session_state.cart = []
    
    base_price = product['price']
    if size and size in product.get('size_options', {}):
        base_price = product['size_options'][size]

    add_on_price_per_item = 0
    selected_add_ons = []
    if add_ons:
        add_on_price_per_item = len(add_ons) * 10
        selected_add_ons = add_ons

    final_price_per_unit = base_price + add_on_price_per_item

    cart_item_id = f"{product['id']}_{size or 'NoSize'}_{'_'.join(sorted(selected_add_ons))}"
    
    cart_item = {
        'id': cart_item_id,
        'product_id': product['id'],
        'name': product['name'],
        'base_price': base_price,
        'final_price': final_price_per_unit,
        'description': product['description'],
        'size': size,
        'add_ons': selected_add_ons,
        'quantity': quantity,
        'category': product['category']
    }

    for item in st.session_state.cart:
        if (item['product_id'] == cart_item['product_id'] and 
            item['size'] == cart_item['size'] and 
            set(item['add_ons']) == set(cart_item['add_ons'])):
            item['quantity'] += quantity
            st.success(f"➕ Added another {product['name']} to cart!")
            return
    
    st.session_state.cart.append(cart_item)
    st.success(f"✅ Added {product['name']} to cart!")

def remove_from_cart(item_id):
    st.session_state.cart = [item for item in st.session_state.cart if item['id'] != item_id]
    st.rerun()

def update_quantity(item_id, new_quantity):
    if new_quantity <= 0:
        remove_from_cart(item_id)
        return
    
    for item in st.session_state.cart:
        if item['id'] == item_id:
            item['quantity'] = new_quantity
            break
    st.rerun()

def display_menu():
    st.markdown('<div class="tab-container">', unsafe_allow_html=True)
    st.subheader("📋 Our Menu")

    st.markdown(
        """
    <div style="text-align: center; margin: 2rem 0;">
        <h3 style="color: #4B3535; margin-bottom: 1rem;">Not sure what to order?</h3>
    </div>
    """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(
            "🤖 Get AI Recommendation",
            key="ai_recommendation_main",
            use_container_width=True,
            type="primary",
            help="Chat with our AI barista for personalized recommendations",
        ):
            st.switch_page("pages/4_Quizbot.py")
    
    products = get_products()
    
    if not products:
        st.info("No products available at the moment. Please check back later!")
        st.markdown('</div>', unsafe_allow_html=True)
        return

    categories = {}
    for product in products:
        category = product.get('category', 'Other')
        if category not in categories:
            categories[category] = []
        categories[category].append(product)

    for category, category_products in categories.items():
        st.markdown(f"### {category}")
        st.markdown("---")
        
        cols = st.columns(3)
        
        for i, product in enumerate(category_products):
            with cols[i % 3]:
                st.markdown(f"""
                <div class="product-card">
                    <div class="product-title">{product['name']}</div>
                    <div class="product-price">₱{product['price']:.0f}</div>
                    <div class="product-description">{product['description']}</div>
                </div>
                """, unsafe_allow_html=True)
                
                selected_size = None
                if product.get('size_options'):
                    size_options_keys = list(product['size_options'].keys())
                    selected_size = st.radio(
                        "Size",
                        options=size_options_keys,
                        key=f"size_{product['id']}",
                        horizontal=True
                    )
                
                selected_add_ons = []
                if product.get('add_ons'):
                    selected_add_ons = st.multiselect(
                        "Add-ons (+₱10 each)",
                        options=product['add_ons'],
                        key=f"addons_{product['id']}"
                    )
                
                quantity = st.number_input(
                    "Quantity",
                    min_value=1,
                    max_value=10,
                    value=1,
                    key=f"qty_{product['id']}"
                )
                
                if st.button("Add to Cart", key=f"add_{product['id']}", use_container_width=True):
                    add_to_cart(product, selected_size, selected_add_ons, quantity)
        
        st.markdown("<br>", unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_cart():
    st.markdown('<div class="tab-container">', unsafe_allow_html=True)
    st.subheader("🛒 Your Cart")
    
    if not st.session_state.cart:
        st.info("Your cart is empty. Add some items from the menu!")
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    total = 0
    
    for i, item in enumerate(st.session_state.cart):
        col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
        
        with col1:
            st.write(f"**{item['name']}**")
            if item['size']:
                st.write(f"Size: {item['size']}")
            if item['add_ons']:
                st.write(f"Add-ons: {', '.join(item['add_ons'])}")
            st.caption(item['description'])
        
        with col2:
            st.write(f"₱{item['final_price']:.0f}")

        with col3:
            new_quantity = st.number_input(
                "Qty",
                min_value=0,
                max_value=10,
                value=item['quantity'],
                key=f"qty_{item['id']}",
                on_change=update_quantity,
                args=(item['id'], st.session_state[f"qty_{item['id']}"])
            )
        
        with col4:
            item_total = item['final_price'] * item['quantity']
            st.write(f"₱{item_total:.0f}")
            if st.button("❌", key=f"remove_{item['id']}"):
                remove_from_cart(item['id'])
        
        total += item_total
    
    st.markdown("---")
 
    col1, col2 = st.columns(2)
    with col1:
        st.subheader(f"Subtotal: ₱{total:.0f}")
    
    with col2:
        if st.button("Proceed to Checkout", type="primary", use_container_width=True):
            st.session_state.current_tab = "Checkout"
            st.rerun()
        
        if st.button("Continue Shopping", use_container_width=True, type="secondary"):
            st.session_state.current_tab = "Menu"
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def checkout():
    st.markdown('<div class="checkout-form">', unsafe_allow_html=True)
    st.subheader("💳 Checkout")
    
    if not st.session_state.cart:
        st.warning("Your cart is empty! Redirecting to menu.")
        st.session_state.current_tab = "Menu"
        st.rerun()
        return
    
    st.write("### Order Summary")
    total = 0
    for item in st.session_state.cart:
        item_total = item['final_price'] * item['quantity']
        total += item_total
        st.write(f"{item['quantity']}x {item['name']}"
                 f"{' (' + item['size'] + ')' if item['size'] else ''}"
                 f"{' + ' + ', '.join(item['add_ons']) if item['add_ons'] else ''}"
                 f" - ₱{item_total:.0f}")
    
    tax_rate = 0.12
    tax_amount = total * tax_rate
    grand_total = total + tax_amount

    st.markdown("---")
    st.write(f"Subtotal: ₱{total:.0f}")
    st.write(f"Tax (12%): ₱{tax_amount:.0f}")
    st.write(f"**Total Amount: ₱{grand_total:.0f}**")
 
    st.write("### Optional Information")
    st.info("Providing your information helps us serve you better and allows us to follow up for feedback!")
    
    with st.form("checkout_form"):
        wants_info = st.checkbox("I'd like to provide contact information for order updates and feedback", 
                               value=st.session_state.customer_info["wants_feedback"])
        
        name = st.text_input("Full Name", 
                           value=st.session_state.customer_info["name"],
                           placeholder="Enter your full name (optional)")
        phone = st.text_input("Phone Number", 
                            value=st.session_state.customer_info["phone"],
                            placeholder="Enter your phone number (optional)")
        
        notes = st.text_area("Special Instructions", placeholder="Any special requests or notes for our staff?")
        
        submitted = st.form_submit_button("Place Order", use_container_width=True)
        
        if submitted:
            try:
                order_data = {
                    "customer_name": name if name else "Anonymous Customer",
                    "customer_phone": phone if phone else "Not Provided",
                    "customer_notes": notes,
                    "items": st.session_state.cart,
                    "subtotal": total,
                    "tax": tax_amount,
                    "total": grand_total,
                    "timestamp": firestore.SERVER_TIMESTAMP,
                    "status": "pending",
                    "wants_feedback": wants_info
                }

                db.collection("orders").add(order_data)

                if phone:
                    customer_ref = db.collection("customers").document(phone)
                    customer_doc = customer_ref.get()
                    
                    if customer_doc.exists:
                        customer_data = customer_doc.to_dict()
                        customer_ref.update({
                            "total_orders": customer_data.get('total_orders', 0) + 1,
                            "total_spending": customer_data.get('total_spending', 0) + grand_total,
                            "last_order": firestore.SERVER_TIMESTAMP,
                            "name": name,
                        })
                    else:
                        customer_ref.set({
                            "phone": phone,
                            "name": name,
                            "total_orders": 1,
                            "total_spending": grand_total,
                            "first_order": firestore.SERVER_TIMESTAMP,
                            "last_order": firestore.SERVER_TIMESTAMP
                        })
                
                st.success("🎉 Order placed successfully! Thank you for your purchase.")
                
                if wants_info:
                    st.info("📞 We'll be in touch for feedback about your experience!")
                
                st.session_state.cart = []
                st.session_state.customer_info = {"name": "", "phone": "", "wants_feedback": False}
                st.session_state.current_tab = "Menu"
                st.rerun()
                
            except Exception as e:
                st.error(f"Error processing order: {str(e)}")
    
    if st.button("← Back to Cart", use_container_width=True, type="secondary"):
        st.session_state.current_tab = "Cart"
        st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

def main():
    st.title("☕ Sip n Chat - Customer Kiosk")
    st.markdown("---")

    tab_menu, tab_cart, tab_checkout = st.tabs(["Menu", "Cart", "Checkout"])

    if st.session_state.current_tab == "Menu":
        with tab_menu:
            display_menu()
    elif st.session_state.current_tab == "Cart":
        with tab_cart:
            display_cart()
    elif st.session_state.current_tab == "Checkout":
        with tab_checkout:
            checkout()
    
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh Menu", use_container_width=True):
            st.rerun()
    
    with col2:
        if st.button("🏠 Back to Main", use_container_width=True):
            st.switch_page("app.py")

    with col3:
        if st.button("📋 View Order History", use_container_width=True):
            st.info("Order history feature coming soon!")


main()

