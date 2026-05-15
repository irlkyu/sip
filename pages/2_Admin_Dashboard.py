import streamlit as st
import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from sklearn.cluster import KMeans
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
import numpy as np

st.set_page_config(
    page_title="Sip n Chat - Admin Dashboard",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700&family=Raleway:wght@300;400;500;600&display=swap');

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

.metric-card {
    background: white;
    border-radius: 16px;
    padding: 1.5rem;
    margin: 0.5rem;
    border: 2px solid #4B3535;
    box-shadow: 0 4px 8px rgba(75, 53, 53, 0.15);
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #4B3535;
    margin: 0.5rem 0;
    font-family: 'Montserrat', sans-serif;
}

.metric-label {
    font-size: 0.9rem;
    color: #4B3535;
    opacity: 0.8;
    font-weight: 500;
}

.secondary-btn {
    background-color: #a05252 !important;
}

.secondary-btn:hover {
    background-color: #8B4513 !important;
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
</style>
""", unsafe_allow_html=True)

try:
    if not firebase_admin._apps:
        if "firebase" in st.secrets:
            cred = credentials.Certificate({
                "type": st.secrets["firebase"]["type"],
                "project_id": st.secrets["firebase"]["project_id"],
                "private_key_id": st.secrets["firebase"]["private_key_id"],
                "private_key": st.secrets["firebase"]["private_key"].replace('\\n', '\n'),
                "client_email": st.secrets["firebase"]["client_email"],
                "client_id": st.secrets["firebase"]["client_id"],
                "auth_uri": st.secrets["firebase"]["auth_uri"],
                "token_uri": st.secrets["firebase"]["token_uri"],
                "auth_provider_x509_cert_url": st.secrets["firebase"]["auth_provider_x509_cert_url"],
                "client_x509_cert_url": st.secrets["firebase"]["client_x509_cert_url"]
            })
        else:
            cred = credentials.Certificate("serviceAccountKey.json")
        firebase_admin.initialize_app(cred)
    
    db = firestore.client()
    
except Exception as e:
    st.error(f"Firebase initialization error: {str(e)}")
    st.stop()

if 'user' not in st.session_state:
    st.session_state.user = None
if 'selected_tab' not in st.session_state:
    st.session_state.selected_tab = "Dashboard"

def login():
    st.title("🔐 Sip n Chat Admin Login")
    st.caption("Sign in with an admin account registered in Firestore (`users` collection, role `admin`).")
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="admin@example.com")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Login"):
            try:
                users_ref = db.collection('users').where('email', '==', email).where('role', '==', 'admin')
                docs = list(users_ref.stream())
                if docs and email == "admin@sipnchat.com" and password == "admin123":
                    st.session_state.user = {"email": email, "role": "admin"}
                    st.success("Login successful!")
                    st.rerun()
                elif not docs:
                    st.error("Invalid admin credentials or user not found.")
                else:
                    st.error("Invalid password for this admin account.")
            except Exception as e:
                st.error(f"Login failed: {str(e)}")

def get_recent_orders(limit=10):
    try:
        orders_ref = db.collection('orders').order_by('timestamp', direction=firestore.Query.DESCENDING).limit(limit)
        orders = []
        for doc in orders_ref.stream():
            order_data = doc.to_dict()
            orders.append({
                'id': doc.id,
                'customer_name': order_data.get('customer_name', 'Anonymous'),
                'total': float(order_data.get('total', 0)),
                'status': order_data.get('status', 'pending'),
                'timestamp': order_data.get('timestamp', None)
            })
        return orders
    except Exception as e:
        st.error(f"Error fetching orders: {str(e)}")
        return []

def get_all_orders():
    try:
        orders_ref = db.collection('orders').order_by('timestamp', direction=firestore.Query.ASCENDING)
        orders = []
        for doc in orders_ref.stream():
            order_data = doc.to_dict()
            orders.append({
                'id': doc.id,
                'customer_name': order_data.get('customer_name', 'Anonymous'),
                'customer_phone': order_data.get('customer_phone', 'N/A'),
                'total': float(order_data.get('total', 0)),
                'status': order_data.get('status', 'pending'),
                'timestamp': order_data.get('timestamp', None),
                'items': order_data.get('items', [])
            })
        return orders
    except Exception as e:
        st.error(f"Error fetching all orders: {str(e)}")
        return []

def get_sales_data(days=30):
    try:
        start_date = datetime.now() - timedelta(days=days)
        orders_ref = db.collection('orders').where('timestamp', '>=', start_date)
        
        daily_sales = {}
        for doc in orders_ref.stream():
            order_data = doc.to_dict()
            timestamp = order_data.get('timestamp')
            if isinstance(timestamp, firestore.SERVER_TIMESTAMP):
                timestamp = datetime.now()
            elif hasattr(timestamp, 'to_datetime'):
                timestamp = timestamp.to_datetime()
            
            if timestamp:
                date_str = timestamp.strftime('%Y-%m-%d')
                total = float(order_data.get('total', 0))
                
                if date_str in daily_sales:
                    daily_sales[date_str] += total
                else:
                    daily_sales[date_str] = total
        
        all_dates = [start_date + timedelta(days=i) for i in range(days + 1)]
        full_sales_data = {d.strftime('%Y-%m-%d'): daily_sales.get(d.strftime('%Y-%m-%d'), 0) for d in all_dates}

        return full_sales_data
    except Exception as e:
        st.error(f"Error fetching sales data: {str(e)}")
        return {}

def get_customer_stats():
    try:
        customers_ref = db.collection('customers')
        customers = []
        for doc in customers_ref.stream():
            customer_data = doc.to_dict()
            customers.append({
                'total_orders': customer_data.get('total_orders', 0),
                'total_spending': float(customer_data.get('total_spending', 0)),
                'name': customer_data.get('name', 'Anonymous'),
                'phone': customer_data.get('phone', 'N/A')
            })
        
        total_customers = len(customers)
        total_spending_all = sum(c['total_spending'] for c in customers)
        total_orders_all = sum(c['total_orders'] for c in customers)
        avg_order_value = total_spending_all / total_orders_all if total_orders_all > 0 else 0
        
        return {
            'total_customers': total_customers,
            'avg_order_value': avg_order_value,
            'customers': customers
        }
    except Exception as e:
        st.error(f"Error fetching customer data: {str(e)}")
        return {'total_customers': 0, 'avg_order_value': 0, 'customers': []}

def get_products():
    try:
        products_ref = db.collection('products')
        products = []
        for doc in products_ref.stream():
            product_data = doc.to_dict()
            products.append({
                'id': doc.id,
                'name': product_data.get('name', 'Unknown'),
                'price': float(product_data.get('price', 0)),
                'category': product_data.get('category', 'Other'),
                'description': product_data.get('description', ''),
                'base': product_data.get('base', ''),
                'temperature': product_data.get('temperature', ''),
                'sweetness_level': product_data.get('sweetness_level', ''),
                'size_options': product_data.get('size_options', {}),
                'add_ons': product_data.get('add_ons', [])
            })
        return products
    except Exception as e:
        st.error(f"Error fetching product data: {str(e)}")
        return []

def calculate_ml_insights():
    st.info("Calculating ML insights... This might take a moment.")
    all_orders = get_all_orders()
    all_products = get_products()

    if not all_orders or not all_products:
        st.warning("Insufficient data for ML insights. Please ensure there are orders and products.")
        return simulate_ml_insights()

    product_demand = {}
    product_revenue = {}
    product_cost = {}

    for prod in all_products:
        product_demand[prod['name']] = 0
        product_revenue[prod['name']] = 0
        product_cost[prod['name']] = prod['price'] * 0.5

    transactions = []
    for order in all_orders:
        current_transaction = []
        for item in order.get('items', []):
            product_name = item.get('name')
            quantity = item.get('quantity', 1)
            final_price = item.get('final_price', 0)

            if product_name:
                product_demand[product_name] = product_demand.get(product_name, 0) + quantity
                product_revenue[product_name] = product_revenue.get(product_name, 0) + (final_price * quantity)
                current_transaction.extend([product_name] * quantity)

        if current_transaction:
            transactions.append(list(set(current_transaction)))

    kmeans_data = []
    product_names_for_kmeans = []
    for prod_name in product_demand:
        demand = product_demand[prod_name]
        revenue = product_revenue[prod_name]
        cost = product_cost.get(prod_name, 0) * demand
        profit = revenue - cost

        if demand > 0:
            kmeans_data.append([demand, profit])
            product_names_for_kmeans.append(prod_name)

    product_classifications = {}
    if len(kmeans_data) >= 4:
        kmeans_df = pd.DataFrame(kmeans_data, columns=['Demand', 'Profit'])
        kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
        kmeans_df['Cluster'] = kmeans.fit_predict(kmeans_df[['Demand', 'Profit']])

        centroids = kmeans.cluster_centers_
        star_cluster_idx = int(np.argmax(centroids[:, 0] + centroids[:, 1]))
        plow_horse_cluster_idx = int(np.argmax(centroids[:, 0] - centroids[:, 1]))
        puzzle_cluster_idx = int(np.argmax(centroids[:, 1] - centroids[:, 0]))
        all_indices = {0, 1, 2, 3}
        dog_cluster_idx = list(all_indices - {star_cluster_idx, plow_horse_cluster_idx, puzzle_cluster_idx})[0]

        cluster_labels = {
            star_cluster_idx: "Star (High Demand, High Profit)",
            plow_horse_cluster_idx: "Plow Horse (High Demand, Low Profit)",
            puzzle_cluster_idx: "Puzzle (Low Demand, High Profit)",
            dog_cluster_idx: "Dog (Low Demand, Low Profit)"
        }

        for i, prod_name in enumerate(product_names_for_kmeans):
            cluster_id = kmeans_df.loc[i, 'Cluster']
            product_classifications[prod_name] = cluster_labels.get(cluster_id, "Unclassified")
    else:
        st.warning("Not enough product data points for K-Means. Simulating classifications.")
        for prod_name in product_demand:
            demand = product_demand[prod_name]
            revenue = product_revenue[prod_name]
            if demand > 5 and revenue > 500:
                product_classifications[prod_name] = "Star (Simulated)"
            elif demand > 5:
                product_classifications[prod_name] = "Plow Horse (Simulated)"
            elif revenue > 500:
                product_classifications[prod_name] = "Puzzle (Simulated)"
            else:
                product_classifications[prod_name] = "Dog (Simulated)"

    association_rules_output = []
    if transactions:
        te = TransactionEncoder()
        te_ary = te.fit(transactions).transform(transactions)
        df_apriori = pd.DataFrame(te_ary, columns=te.columns_)

        if not df_apriori.empty:
            frequent_itemsets = apriori(df_apriori, min_support=0.01, use_colnames=True)
            if not frequent_itemsets.empty:
                rules = association_rules(frequent_itemsets, metric="lift", min_lift=1.1)
                rules_sorted = rules.sort_values(['lift'], ascending=False)

                for _, row in rules_sorted.head(10).iterrows():
                    antecedents = ', '.join(list(row['antecedents']))
                    consequents = ', '.join(list(row['consequents']))
                    association_rules_output.append({
                        "rule": f"If a customer buys {antecedents}, they also tend to buy {consequents}",
                        "support": f"{row['support']:.2f}",
                        "confidence": f"{row['confidence']:.2f}",
                        "lift": f"{row['lift']:.2f}"
                    })
            else:
                association_rules_output.append({"message": "No frequent itemsets found for Apriori."})
        else:
            association_rules_output.append({"message": "No valid transactions for Apriori analysis."})
    else:
        association_rules_output.append({"message": "No transactions available for Apriori analysis."})

    try:
        db.collection('ml_insights').document('latest').set({
            'product_classifications': product_classifications,
            'association_rules': association_rules_output,
            'last_updated': firestore.SERVER_TIMESTAMP
        })
        st.success("ML insights calculated and saved to Firestore!")
    except Exception as e:
        st.error(f"Error saving ML insights to Firestore: {str(e)}")

    return {
        'product_classifications': product_classifications,
        'association_rules': association_rules_output
    }

def simulate_ml_insights():
    st.warning("Simulating ML insights due to insufficient data or for demonstration.")
    simulated_classifications = {
        "Spanish Latte": "Star (Simulated)",
        "Matcha Latte": "Plow Horse (Simulated)",
        "Wintermelon Milk Tea": "Star (Simulated)",
        "Americano": "Plow Horse (Simulated)",
        "Strawberry Smoothie": "Puzzle (Simulated)",
        "Cappuccino": "Plow Horse (Simulated)",
        "Thai Milk Tea": "Star (Simulated)",
        "Mango Graham": "Puzzle (Simulated)"
    }
    simulated_rules = [
        {"rule": "If a customer buys Spanish Latte, they also tend to buy Americano", "support": "0.30", "confidence": "0.60", "lift": "1.50"},
        {"rule": "If a customer buys Wintermelon Milk Tea, they also tend to buy Pearl", "support": "0.45", "confidence": "0.75", "lift": "1.20"},
        {"rule": "If a customer buys Mango Graham, they also tend to buy Extra Graham", "support": "0.25", "confidence": "0.80", "lift": "1.80"}
    ]
    return {
        'product_classifications': simulated_classifications,
        'association_rules': simulated_rules
    }

def get_ml_insights():
    try:
        doc_ref = db.collection('ml_insights').document('latest').get()
        if doc_ref.exists:
            return doc_ref.to_dict()
        else:
            return calculate_ml_insights()
    except Exception as e:
        st.error(f"Error fetching ML insights: {str(e)}")
        return simulate_ml_insights()

def dashboard_tab():
    st.title("📊 Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    orders_for_metrics = get_recent_orders(100)
    total_revenue = sum(order['total'] for order in orders_for_metrics)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Revenue</div>
            <div class="metric-value">₱{total_revenue:,.0f}</div>
            <div class="metric-label">Last {len(orders_for_metrics)} orders</div>
        </div>
        """, unsafe_allow_html=True)
    
    customer_stats = get_customer_stats()
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Active Customers</div>
            <div class="metric-value">{customer_stats['total_customers']}</div>
            <div class="metric-label">Registered</div>
        </div>
        """, unsafe_allow_html=True)
    
    product_stats = get_products()
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Products</div>
            <div class="metric-value">{len(product_stats)}</div>
            <div class="metric-label">Available</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_value = customer_stats['avg_order_value']
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Order Value</div>
            <div class="metric-value">₱{avg_value:,.0f}</div>
            <div class="metric-label">Per customer</div>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("📈 Sales Trend (Last 60 Days)")
    sales_data = get_sales_data(60)
    
    if sales_data:
        sales_df = pd.DataFrame(list(sales_data.items()), columns=['Date', 'Sales'])
        sales_df['Date'] = pd.to_datetime(sales_df['Date'])
        sales_df = sales_df.sort_values('Date')

        sales_df['7D_MA'] = sales_df['Sales'].rolling(window=7).mean()

        fig = make_subplots(specs=[[{"secondary_y": False}]])
        fig.add_trace(go.Scatter(x=sales_df['Date'], y=sales_df['Sales'], 
                               name='Daily Sales', line=dict(color='#4B3535')))
        fig.add_trace(go.Scatter(x=sales_df['Date'], y=sales_df['7D_MA'], 
                               name='7-Day Moving Avg', line=dict(color='#a05252', dash='dash')))
        
        fig.update_layout(title='Sales Trend with Moving Average',
                         plot_bgcolor='white', paper_bgcolor='#F7E6D4',
                         yaxis_title='Revenue (₱)')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No sales data available for the last 60 days")
    
    st.subheader("📋 Recent Orders")
    recent_orders = get_recent_orders(10)
    
    if recent_orders:
        orders_df = pd.DataFrame(recent_orders)
        orders_df['timestamp'] = orders_df['timestamp'].apply(lambda x: x.strftime('%Y-%m-%d %H:%M') if x else 'N/A')
        st.dataframe(orders_df[['customer_name', 'total', 'status', 'timestamp']], 
                    hide_index=True, use_container_width=True)
    else:
        st.info("No recent orders found")

def products_tab():
    st.title("📦 Product Management")
    
    products = get_products()

    st.subheader("Add New Product")
    with st.form("add_product_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Product Name", key="add_name")
            price = st.number_input("Price (₱)", min_value=0.0, step=5.0, key="add_price")
            category = st.selectbox("Category", ["Milk Tea", "Iced Coffee Espresso", "Non-Coffee", "Fruit Soda", "Hot Drinks", "Other"], key="add_category")
            base = st.text_input("Base (e.g., Coffee, Tea, Fruit)", key="add_base")
        with col2:
            temperature = st.selectbox("Temperature", ["Hot", "Cold", "Hot/Cold"], key="add_temp")
            sweetness_level = st.selectbox("Sweetness Level", ["Low", "Medium", "High"], key="add_sweetness")
            description = st.text_area("Description", key="add_description")

            st.markdown("**Size Options (e.g., Regular:120, Large:140)**")
            size_options_str = st.text_input("Enter as comma-separated key:value pairs", help="Example: Regular:120, Large:140", key="add_size_options_str")

            st.markdown("**Add-ons (e.g., Pearl, Pudding, Extra Shot)**")
            add_ons_str = st.text_input("Enter as comma-separated values", help="Example: Pearl, Pudding", key="add_add_ons_str")

        submitted = st.form_submit_button("Add Product")
        if submitted:
            if name and price > 0 and category and description:
                try:
                    size_options = {}
                    if size_options_str:
                        for pair in size_options_str.split(','):
                            k, v = pair.split(':')
                            size_options[k.strip()] = float(v.strip())
                    
                    add_ons = [ao.strip() for ao in add_ons_str.split(',')] if add_ons_str else []

                    db.collection('products').add({
                        'name': name,
                        'price': price,
                        'category': category,
                        'description': description,
                        'base': base,
                        'temperature': temperature,
                        'sweetness_level': sweetness_level,
                        'size_options': size_options,
                        'add_ons': add_ons,
                        'created_at': firestore.SERVER_TIMESTAMP
                    })
                    st.success(f"Product '{name}' added successfully!")
                    st.rerun()
                except ValueError:
                    st.error("Invalid format for size options or add-ons. Please use 'Key:Value' for sizes and comma-separated for add-ons.")
                except Exception as e:
                    st.error(f"Error adding product: {str(e)}")
            else:
                st.error("Please fill in all required product fields (Name, Price, Category, Description).")

    st.markdown("---")
    st.subheader("Existing Products")
    if products:
        for product in products:
            with st.expander(f"**{product['name']}** - ₱{product['price']:.0f} ({product['category']})"):
                with st.form(f"edit_product_{product['id']}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_name = st.text_input("Product Name", value=product['name'], key=f"edit_name_{product['id']}")
                        edit_price = st.number_input("Price (₱)", min_value=0.0, step=5.0, value=product['price'], key=f"edit_price_{product['id']}")
                        edit_category = st.selectbox("Category", ["Milk Tea", "Iced Coffee Espresso", "Non-Coffee", "Fruit Soda", "Hot Drinks", "Other"], index=["Milk Tea", "Iced Coffee Espresso", "Non-Coffee", "Fruit Soda", "Hot Drinks", "Other"].index(product['category']) if product['category'] in ["Milk Tea", "Iced Coffee Espresso", "Non-Coffee", "Fruit Soda", "Hot Drinks", "Other"] else 0, key=f"edit_category_{product['id']}")
                        edit_base = st.text_input("Base", value=product['base'], key=f"edit_base_{product['id']}")
                    with col2:
                        edit_temperature = st.selectbox("Temperature", ["Hot", "Cold", "Hot/Cold"], index=["Hot", "Cold", "Hot/Cold"].index(product['temperature']) if product['temperature'] in ["Hot", "Cold", "Hot/Cold"] else 0, key=f"edit_temp_{product['id']}")
                        edit_sweetness_level = st.selectbox("Sweetness Level", ["Low", "Medium", "High"], index=["Low", "Medium", "High"].index(product['sweetness_level']) if product['sweetness_level'] in ["Low", "Medium", "High"] else 0, key=f"edit_sweetness_{product['id']}")
                        edit_description = st.text_area("Description", value=product['description'], key=f"edit_description_{product['id']}")
                        
                        edit_size_options_str = st.text_input("Size Options (Key:Value, ...)", value=", ".join([f"{k}:{v}" for k,v in product['size_options'].items()]), key=f"edit_size_options_str_{product['id']}")
                        edit_add_ons_str = st.text_input("Add-ons (Value, ...)", value=", ".join(product['add_ons']), key=f"edit_add_ons_str_{product['id']}")

                    col_btns = st.columns(2)
                    with col_btns[0]:
                        if st.form_submit_button("Update Product", key=f"update_{product['id']}"):
                            try:
                                updated_size_options = {}
                                if edit_size_options_str:
                                    for pair in edit_size_options_str.split(','):
                                        k, v = pair.split(':')
                                        updated_size_options[k.strip()] = float(v.strip())
                                
                                updated_add_ons = [ao.strip() for ao in edit_add_ons_str.split(',')] if edit_add_ons_str else []

                                db.collection('products').document(product['id']).update({
                                    'name': edit_name,
                                    'price': edit_price,
                                    'category': edit_category,
                                    'description': edit_description,
                                    'base': edit_base,
                                    'temperature': edit_temperature,
                                    'sweetness_level': edit_sweetness_level,
                                    'size_options': updated_size_options,
                                    'add_ons': updated_add_ons,
                                    'last_updated': firestore.SERVER_TIMESTAMP
                                })
                                st.success(f"Product '{edit_name}' updated successfully!")
                                st.rerun()
                            except ValueError:
                                st.error("Invalid format for size options or add-ons. Please use 'Key:Value' for sizes and comma-separated for add-ons.")
                            except Exception as e:
                                st.error(f"Error updating product: {str(e)}")
                    with col_btns[1]:
                        if st.form_submit_button("Delete Product", key=f"delete_{product['id']}"):
                            try:
                                db.collection('products').document(product['id']).delete()
                                st.success(f"Product '{product['name']}' deleted successfully!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error deleting product: {str(e)}")
    else:
        st.info("No products found. Add your first product using the form above.")

def customers_tab():
    st.title("👥 Customer Management")
    
    customer_stats = get_customer_stats()
    customers = customer_stats['customers']
    
    if customers:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Customers", len(customers))
        with col2:
            st.metric("Average Order Value", f"₱{customer_stats['avg_order_value']:,.0f}")

        customer_data_display = []
        for i, customer in enumerate(customers):
            customer_data_display.append({
                'Name': customer['name'],
                'Phone': customer['phone'],
                'Total Orders': customer['total_orders'],
                'Total Spending': f"₱{customer['total_spending']:,.0f}"
            })
        
        st.dataframe(pd.DataFrame(customer_data_display), use_container_width=True)
        
        st.subheader("Customer Spending Distribution")
        spending_data = [c['total_spending'] for c in customers]
        
        if spending_data:
            fig = px.histogram(x=spending_data, nbins=10, 
                             title="Customer Spending Distribution",
                             labels={'x': 'Total Spending (₱)', 'y': 'Number of Customers'},
                             color_discrete_sequence=['#4B3535'])
            fig.update_layout(plot_bgcolor='white', paper_bgcolor='#F7E6D4')
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No customer data available")

def orders_tab():
    st.title("📋 Order Management")
    
    orders = get_all_orders()

    if orders:
        status_counts = {}
        for order in orders:
            status = order['status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        col1, col2, col3, col4 = st.columns(4)
        statuses = ['pending', 'preparing', 'ready', 'completed']
        colors = ['#FF6B6B', '#FFD93D', '#6BCB77', '#4D96FF']
        
        for i, status in enumerate(statuses):
            with [col1, col2, col3, col4][i]:
                count = status_counts.get(status, 0)
                st.markdown(f"""
                <div style="background: white; padding: 1rem; border-radius: 12px; border: 2px solid {colors[i]}; text-align: center;">
                    <h3 style="color: {colors[i]}; margin: 0;">{count}</h3>
                    <p style="color: #4B3535; margin: 0;">{status.title()}</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("All Orders")

        def update_status(order_id, new_status):
            try:
                db.collection('orders').document(order_id).update({
                    'status': new_status,
                    'last_updated': firestore.SERVER_TIMESTAMP
                })
                st.success(f"Order {order_id[:8]} status updated to '{new_status}'!")
                st.rerun()
            except Exception as e:
                st.error(f"Error updating status for order {order_id[:8]}: {str(e)}")

        for order in orders:
            timestamp_dt = order['timestamp'].to_datetime() if hasattr(order['timestamp'], 'to_datetime') else order['timestamp']
            
            with st.expander(f"Order {order['id'][:8]} - {order['customer_name']} - ₱{order['total']:,.0f} ({order['status'].title()})"):
                col_info, col_actions = st.columns([2, 1])
                
                with col_info:
                    st.write(f"**Customer:** {order['customer_name']} ({order['customer_phone']})")
                    st.write(f"**Total:** ₱{order['total']:,.0f}")
                    st.write(f"**Current Status:** {order['status'].title()}")
                    st.write(f"**Order Time:** {timestamp_dt.strftime('%Y-%m-%d %H:%M:%S')}")
                    st.write("**Items:**")
                    for item in order['items']:
                        item_details = f"- {item['quantity']}x {item['name']}"
                        if item.get('size'):
                            item_details += f" ({item['size']})"
                        if item.get('add_ons'):
                            item_details += f" with {', '.join(item['add_ons'])}"
                        item_details += f" - ₱{item['final_price'] * item['quantity']:.0f}"
                        st.markdown(item_details)
                
                with col_actions:
                    st.markdown("---")
                    st.write("**Update Status:**")
                    if order['status'] == 'pending':
                        st.button("Mark as Preparing", key=f"prep_{order['id']}", on_click=update_status, args=(order['id'], 'preparing'), use_container_width=True)
                    if order['status'] in ['pending', 'preparing']:
                        st.button("Mark as Ready", key=f"ready_{order['id']}", on_click=update_status, args=(order['id'], 'ready'), use_container_width=True)
                    if order['status'] in ['pending', 'preparing', 'ready']:
                        st.button("Mark as Completed", key=f"comp_{order['id']}", on_click=update_status, args=(order['id'], 'completed'), use_container_width=True)
    else:
        st.info("No orders found.")

def analytics_tab():
    st.title("📊 Advanced Analytics")
    
    st.subheader("Machine Learning Insights")
    
    if st.button("Recalculate ML Insights", help="Recalculate product classifications and association rules based on latest data."):
        ml_insights = calculate_ml_insights()
    else:
        ml_insights = get_ml_insights()

    st.markdown("#### Product Classifications (Star, Plow Horse, Puzzle, Dog)")
    if ml_insights and 'product_classifications' in ml_insights:
        classifications_df = pd.DataFrame(list(ml_insights['product_classifications'].items()), columns=['Product', 'Classification'])
        st.dataframe(classifications_df, use_container_width=True)

        all_orders = get_all_orders()
        all_products = get_products()
        if all_orders and all_products and len(all_orders) > 5:
            product_demand = {}
            product_revenue = {}
            product_cost = {}
            for prod in all_products:
                product_demand[prod['name']] = 0
                product_revenue[prod['name']] = 0
                product_cost[prod['name']] = prod['price'] * 0.5 
            for order in all_orders:
                for item in order.get('items', []):
                    product_name = item.get('name')
                    quantity = item.get('quantity', 1)
                    final_price = item.get('final_price', 0)
                    if product_name:
                        product_demand[product_name] = product_demand.get(product_name, 0) + quantity
                        product_revenue[product_name] = product_revenue.get(product_name, 0) + (final_price * quantity)
            
            kmeans_plot_data = []
            for prod_name in product_demand:
                demand = product_demand[prod_name]
                revenue = product_revenue[prod_name]
                cost = product_cost.get(prod_name, 0) * demand
                profit = revenue - cost
                if demand > 0:
                    kmeans_plot_data.append({'Product': prod_name, 'Demand': demand, 'Profit': profit, 'Classification': ml_insights['product_classifications'].get(prod_name, 'Unclassified')})
            
            if kmeans_plot_data:
                kmeans_plot_df = pd.DataFrame(kmeans_plot_data)
                fig_kmeans = px.scatter(kmeans_plot_df, x='Demand', y='Profit', color='Classification',
                                        hover_name='Product', title='Product Classification (Demand vs. Profit)',
                                        color_discrete_map={
                                            "Star (High Demand, High Profit)": "#6BCB77",
                                            "Plow Horse (High Demand, Low Profit)": "#4D96FF",
                                            "Puzzle (Low Demand, High Profit)": "#FFD93D",
                                            "Dog (Low Demand, Low Profit)": "#FF6B6B",
                                            "Star (Simulated)": "#6BCB77",
                                            "Plow Horse (Simulated)": "#4D96FF",
                                            "Puzzle (Simulated)": "#FFD93D",
                                            "Dog (Simulated)": "#FF6B6B",
                                            "Unclassified": "#CCCCCC"
                                        })
                fig_kmeans.update_layout(plot_bgcolor='white', paper_bgcolor='#F7E6D4')
                st.plotly_chart(fig_kmeans, use_container_width=True)
            else:
                st.info("Not enough data to visualize K-Means classifications.")
        else:
            st.info("Not enough order data to generate a meaningful K-Means visualization. Showing simulated data if available.")

    else:
        st.info("No product classifications available. Click 'Recalculate ML Insights' to generate.")

    st.markdown("#### Top Association Rules (Apriori)")
    if ml_insights and 'association_rules' in ml_insights:
        rules_df = pd.DataFrame(ml_insights['association_rules'])
        if not rules_df.empty:
            st.dataframe(rules_df, use_container_width=True)
            st.markdown("##### Bundle Suggestions:")
            if "antecedents" in rules_df.columns and "consequents" in rules_df.columns:
                for _, row in rules_df.head(3).iterrows():
                    st.write(
                        f"- Consider bundling **{row['antecedents']}** with **{row['consequents']}** "
                        f"(Confidence: {row['confidence']})"
                    )
        else:
            st.info("No association rules found. This might be due to insufficient data or low support/confidence thresholds.")
    else:
        st.info("No association rules available. Click 'Recalculate ML Insights' to generate.")

def main():
    if st.session_state.user is None:
        login()
    else:
        with st.sidebar:
            st.title("☕ Sip n Chat Admin")
            st.markdown(f"**Welcome, {st.session_state.user['email']}**")
            st.markdown("---")

            tabs = ["Dashboard", "Products", "Customers", "Orders", "Analytics"]
            for tab in tabs:
                if st.button(
                    tab,
                    key=tab,
                    use_container_width=True,
                    type="primary" if st.session_state.selected_tab == tab else "secondary",
                ):
                    st.session_state.selected_tab = tab

            st.markdown("---")
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.user = None
                st.session_state.selected_tab = "Dashboard"
                st.rerun()

            st.markdown("---")
            if st.button("🏠 Back to Main Page", use_container_width=True):
                st.switch_page("app.py")

        if st.session_state.selected_tab == "Dashboard":
            dashboard_tab()
        elif st.session_state.selected_tab == "Products":
            products_tab()
        elif st.session_state.selected_tab == "Customers":
            customers_tab()
        elif st.session_state.selected_tab == "Orders":
            orders_tab()
        elif st.session_state.selected_tab == "Analytics":
            analytics_tab()


if __name__ == "__main__":
    main()