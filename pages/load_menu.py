import streamlit as st
import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore

def load_menu_data():
    """Load menu data into Firestore"""
    
    # Sample menu data with all required attributes
    menu_data = [
        {
            "name": "Spanish Latte",
            "price": 120.0,
            "description": "Sweet Spanish-style latte with condensed milk",
            "category": "Iced Coffee Espresso",
            "base": "Coffee",
            "temperature": "Cold",
            "sweetness_level": "High",
            "size_options": {"Regular": 120.0, "Large": 140.0},
            "add_ons": ["Extra Shot", "Caramel"]
        },
        {
            "name": "Matcha Latte",
            "price": 110.0,
            "description": "Fresh matcha green tea with steamed milk",
            "category": "Non-Coffee",
            "base": "Tea",
            "temperature": "Hot/Cold",
            "sweetness_level": "Medium",
            "size_options": {"Regular": 110.0, "Large": 130.0},
            "add_ons": ["Honey", "Oat Milk"]
        },
        {
            "name": "Wintermelon Milk Tea",
            "price": 95.0,
            "description": "Signature wintermelon with creamy milk tea",
            "category": "Milk Tea",
            "base": "Tea",
            "temperature": "Cold",
            "sweetness_level": "Medium",
            "size_options": {"Regular": 95.0, "Large": 115.0},
            "add_ons": ["Pearl", "Pudding", "Milk Foam"]
        },
        {
            "name": "Americano",
            "price": 80.0,
            "description": "Classic black coffee",
            "category": "Iced Coffee Espresso",
            "base": "Coffee",
            "temperature": "Hot/Cold",
            "sweetness_level": "Low",
            "size_options": {"Regular": 80.0, "Large": 100.0},
            "add_ons": ["Extra Shot", "Hazelnut"]
        },
        {
            "name": "Strawberry Smoothie",
            "price": 130.0,
            "description": "Fresh strawberry blended with ice and yogurt",
            "category": "Fruit Soda",
            "base": "Fruit",
            "temperature": "Cold",
            "sweetness_level": "High",
            "size_options": {"Regular": 130.0, "Large": 150.0},
            "add_ons": ["Cream Cheese", "Yakult"]
        },
        {
            "name": "Cappuccino",
            "price": 100.0,
            "description": "Espresso with steamed milk and foam",
            "category": "Hot Drinks",
            "base": "Coffee",
            "temperature": "Hot",
            "sweetness_level": "Medium",
            "size_options": {"Regular": 100.0, "Large": 120.0},
            "add_ons": ["Cinnamon", "Caramel"]
        },
        {
            "name": "Thai Milk Tea",
            "price": 105.0,
            "description": "Authentic Thai-style spiced milk tea",
            "category": "Milk Tea",
            "base": "Tea",
            "temperature": "Cold",
            "sweetness_level": "High",
            "size_options": {"Regular": 105.0, "Large": 125.0},
            "add_ons": ["Pearl", "Grass Jelly"]
        },
        {
            "name": "Mango Graham",
            "price": 140.0,
            "description": "Mango blend with graham crumbs and cream",
            "category": "Fruit Soda",
            "base": "Fruit",
            "temperature": "Cold",
            "sweetness_level": "High",
            "size_options": {"Regular": 140.0, "Large": 160.0},
            "add_ons": ["Extra Graham", "Ice Cream"]
        }
    ]
    
    return menu_data

def upload_to_firestore():
    """Upload menu data to Firestore"""
    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate("serviceAccountKey.json")
            firebase_admin.initialize_app(cred)
        
        db = firestore.client()
        
        # Clear existing products
        products_ref = db.collection("products")
        docs = products_ref.stream()
        for doc in docs:
            doc.reference.delete()
        
        # Upload new products
        menu_data = load_menu_data()
        for product in menu_data:
            products_ref.add(product)
        
        return True, f"Successfully uploaded {len(menu_data)} products to Firestore!"
        
    except Exception as e:
        return False, f"Error uploading to Firestore: {str(e)}"

def main():
    st.title("📋 Menu Data Loader")
    st.write("This script loads sample menu data into Firestore for the Sip n Chat cafe.")
    
    if st.button("🚀 Load Menu Data", type="primary"):
        success, message = upload_to_firestore()
        if success:
            st.success(message)
            st.write("### Loaded Products:")
            menu_data = load_menu_data()
            for product in menu_data:
                st.write(f"**{product['name']}** - ₱{product['price']}")
                st.write(f"*{product['description']}*")
                st.write(f"Category: {product['category']} | Base: {product['base']}")
                st.write(f"Temperature: {product['temperature']} | Sweetness: {product['sweetness_level']}")
                st.write("---")
        else:
            st.error(message)
    
    st.info("💡 Make sure you have a valid serviceAccountKey.json file in the same directory.")

if __name__ == "__main__":
    main()