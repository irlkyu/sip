
import pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore

def load_menu_to_firestore():
    print("Starting menu upload...")
    
    try:
      
        if not firebase_admin._apps:
 
            cred = credentials.Certificate("sip-key.json")
            firebase_admin.initialize_app(cred)
        
        db = firestore.client()
        

        print("Clearing existing products...")
        products_ref = db.collection("products")
        for product in products_ref.stream():
            products_ref.document(product.id).delete()

        menu_items = [
            # Milk Tea
            {"name": "Taro", "price": 49, "description": "Creamy taro milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Okinawa", "price": 49, "description": "Brown sugar milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Wintermelon", "price": 49, "description": "Refreshing wintermelon milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Brown Sugar", "price": 49, "description": "Classic brown sugar milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Salted Caramel", "price": 49, "description": "Sweet and salty caramel milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Moffee", "price": 49, "description": "Coffee-infused milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            {"name": "Cookies n Cream", "price": 49, "description": "Cookie crumble milk tea", "category": "Milk Tea", "base": "Milk Tea", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Milk", "Pearl"]},
            
            # Iced Coffee Espresso
            {"name": "Spanish Latte", "price": 59, "description": "Sweet Spanish-style latte", "category": "Iced Coffee Espresso", "base": "Coffee", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 49, "Medium": 59, "Large": 69}, "add_ons": []},
            {"name": "Caramel Macchiato", "price": 59, "description": "Caramel drizzle macchiato", "category": "Iced Coffee Espresso", "base": "Coffee", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 49, "Medium": 59, "Large": 69}, "add_ons": []},
            {"name": "Dark Mocha", "price": 59, "description": "Rich dark chocolate mocha", "category": "Iced Coffee Espresso", "base": "Coffee", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 49, "Medium": 59, "Large": 69}, "add_ons": []},
            {"name": "Matcha Espresso", "price": 59, "description": "Matcha green tea espresso", "category": "Iced Coffee Espresso", "base": "Coffee", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 49, "Medium": 59, "Large": 69}, "add_ons": []},
            {"name": "Cafe Latte", "price": 59, "description": "Classic cafe latte", "category": "Iced Coffee Espresso", "base": "Coffee", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 49, "Medium": 59, "Large": 69}, "add_ons": []},
            
            # Non-Coffee
            {"name": "Red Velvet", "price": 49, "description": "Creamy red velvet drink", "category": "Non-Coffee", "base": "Milk", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": []},
            {"name": "Dark Choco", "price": 49, "description": "Rich dark chocolate drink", "category": "Non-Coffee", "base": "Chocolate", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": []},
            {"name": "Iced Matcha", "price": 49, "description": "Refreshing iced matcha", "category": "Non-Coffee", "base": "Matcha", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": []},
            {"name": "Milk Caramel", "price": 49, "description": "Caramel milk drink", "category": "Non-Coffee", "base": "Milk", "temperature": "Cold", "sweetness_level": "Medium", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": []},
            
            # Fruit Soda
            {"name": "Blue Lemonade", "price": 49, "description": "Blue citrus soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            {"name": "Green Apple", "price": 49, "description": "Crisp green apple soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            {"name": "Strawberry", "price": 49, "description": "Sweet strawberry soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            {"name": "Blueberry", "price": 49, "description": "Berry blue soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            {"name": "Lemon", "price": 49, "description": "Zesty lemon soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            {"name": "Lychee", "price": 49, "description": "Exotic lychee soda", "category": "Fruit Soda", "base": "Soda", "temperature": "Cold", "sweetness_level": "High", "size_options": {"Small": 39, "Medium": 49, "Large": 59}, "add_ons": ["Fruit Jelly", "Yakult"]},
            
            # Hot Drinks
            {"name": "Matcha", "price": 49, "description": "Hot matcha green tea", "category": "Hot Drinks", "base": "Matcha", "temperature": "Hot", "sweetness_level": "Medium", "size_options": {"Regular": 49}, "add_ons": []},
            {"name": "Chocolate", "price": 49, "description": "Hot chocolate drink", "category": "Hot Drinks", "base": "Chocolate", "temperature": "Hot", "sweetness_level": "Medium", "size_options": {"Regular": 49}, "add_ons": []},
            {"name": "Red Velvet Hot", "price": 49, "description": "Warm red velvet drink", "category": "Hot Drinks", "base": "Milk", "temperature": "Hot", "sweetness_level": "Medium", "size_options": {"Regular": 49}, "add_ons": []},
            {"name": "Arabica Coffee", "price": 49, "description": "Premium arabica coffee", "category": "Hot Drinks", "base": "Coffee", "temperature": "Hot", "sweetness_level": "Low", "size_options": {"Regular": 49}, "add_ons": []},
            
            # Snacks
            {"name": "Fish Ball", "price": 20, "description": "Deep fried fish balls", "category": "Snacks", "base": "Snack", "temperature": "Hot", "sweetness_level": "None", "size_options": {}, "add_ons": []},
            {"name": "Mini Hotdogs", "price": 20, "description": "Mini sausage snacks", "category": "Snacks", "base": "Snack", "temperature": "Hot", "sweetness_level": "None", "size_options": {}, "add_ons": []},
            {"name": "Kikiam", "price": 20, "description": "Fried kikiam rolls", "category": "Snacks", "base": "Snack", "temperature": "Hot", "sweetness_level": "None", "size_options": {}, "add_ons": []},
            {"name": "Chicken Skin", "price": 45, "description": "Crispy chicken skin", "category": "Snacks", "base": "Snack", "temperature": "Hot", "sweetness_level": "None", "size_options": {}, "add_ons": []},
            {"name": "French Fries", "price": 45, "description": "Golden french fries", "category": "Snacks", "base": "Snack", "temperature": "Hot", "sweetness_level": "None", "size_options": {}, "add_ons": []}
        ]
        
        # Upload each product to Firestore
        print("Uploading products...")
        for product_data in menu_items:
            db.collection("products").add(product_data)
            print(f"Uploaded: {product_data['name']} - ₱{product_data['price']}")
        
        print("Upload complete! All products added to Firestore.")
        
    except Exception as e:
        print(f"Error during upload: {str(e)}")

if __name__ == "__main__":
    load_menu_to_firestore()