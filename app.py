import random
import re
from datetime import datetime

# Install Flask: pip install flask
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=".", static_url_path="")

# ==========================================
# MOCK DATABASE SETUP
# (Perfect for college demos: zero-setup, super fast, and easy to reset)
# ==========================================
menu_database = [
    {
        "id": 1,
        "name": "Classic Cheeseburger",
        "category": "burgers",
        "price": 8.99,
        "rating": 4.8,
        "prep_time": "15 mins",
        "is_veg": False,
        "description": "Premium beef patty with cheddar cheese, lettuce, tomato, and our secret chef sauce on a brioche bun.",
        "image": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 2,
        "name": "Margherita Pizza",
        "category": "pizzas",
        "price": 12.49,
        "rating": 4.7,
        "prep_time": "20 mins",
        "is_veg": True,
        "description": "Authentic Italian wood-fired pizza topped with fresh mozzarella, cherry tomatoes, and aromatic basil leaves.",
        "image": "https://images.unsplash.com/photo-1604382355076-af4b0eb60143?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 3,
        "name": "Spicy Pepperoni Feast",
        "category": "pizzas",
        "price": 14.99,
        "rating": 4.9,
        "prep_time": "18 mins",
        "is_veg": False,
        "description": "Loaded with double pepperoni, spicy jalapenos, mozzarella, and our homemade zesty marinara sauce.",
        "image": "https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 4,
        "name": "Crunchy Veggie Wrap",
        "category": "sides",
        "price": 7.49,
        "rating": 4.5,
        "prep_time": "10 mins",
        "is_veg": True,
        "description": "Fresh whole wheat tortilla packed with crisp garden vegetables, hummus, and a light herb vinaigrette.",
        "image": "https://images.unsplash.com/photo-1626700051175-6518c4793f4f?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 5,
        "name": "Fries Basket with Herbs",
        "category": "sides",
        "price": 4.99,
        "rating": 4.6,
        "prep_time": "8 mins",
        "is_veg": True,
        "description": "Golden, hand-cut russet potatoes dusted with fresh rosemary, thyme, garlic powder, and sea salt.",
        "image": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 6,
        "name": "Warm Chocolate Brownie",
        "category": "desserts",
        "price": 5.99,
        "rating": 4.9,
        "prep_time": "5 mins",
        "is_veg": True,
        "description": "Decadent fudge brownie served warm, with a molten center and a drizzle of rich dark chocolate syrup.",
        "image": "https://images.unsplash.com/photo-1564355808539-22fda35bed7e?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 7,
        "name": "Iced Caramel Macchiato",
        "category": "drinks",
        "price": 3.99,
        "rating": 4.4,
        "prep_time": "5 mins",
        "is_veg": True,
        "description": "Chilled espresso combined with creamy milk, vanilla syrup, and finished with a buttery caramel drizzle.",
        "image": "https://images.unsplash.com/photo-1517701604599-bb29b565090c?auto=format&fit=crop&w=600&q=80"
    },
    {
        "id": 8,
        "name": "Fresh Lime Mint Cooler",
        "category": "drinks",
        "price": 3.49,
        "rating": 4.6,
        "prep_time": "4 mins",
        "is_veg": True,
        "description": "Zesty lime juice, crushed fresh mint leaves, and sparkling soda served over plenty of crushed ice.",
        "image": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=600&q=80"
    }
]

# Track user orders in memory
orders_database = {}

# Custom promo codes database
promo_codes = {
    "WELCOME10": 0.10,  # 10% Off
    "FOODIE20": 0.20,   # 20% Off
    "FREE5": 5.00       # Flat $5 Off
}

# ==========================================
# BACKEND API ROUTINGS
# ==========================================

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')


@app.route('/api/menu', methods=['GET'])
def get_menu():
    return jsonify({"success": True, "data": menu_database})


@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    if not data or 'items' not in data:
        return jsonify({"success": False, "message": "Invalid Order Details Provided"}), 400

    order_id = f"ORD-{random.randint(100000, 999999)}"
    
    # Store order in our session database
    orders_database[order_id] = {
        "id": order_id,
        "items": data['items'],
        "customer": {
            "name": data.get('name', 'Guest User'),
            "phone": data.get('phone', 'N/A'),
            "address": data.get('address', 'Counter Pickup')
        },
        "payment_method": data.get('payment_method', 'Cash on Delivery'),
        "subtotal": float(data.get('subtotal', 0)),
        "discount": float(data.get('discount', 0)),
        "delivery_charge": float(data.get('delivery_charge', 4.00)),
        "total": float(data.get('total', 0)),
        "status": "Order Placed", # Sequence: Order Placed -> Preparing -> Out for Delivery -> Delivered
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    return jsonify({
        "success": True, 
        "message": "Order created successfully!", 
        "order_id": order_id,
        "order": orders_database[order_id]
    })


@app.route('/api/orders/<order_id>', methods=['GET'])
def get_order_status(order_id):
    """Fetches the state and progress of an active order."""
    order = orders_database.get(order_id)
    if not order:
        return jsonify({"success": False, "message": "Order not found"}), 404
    return jsonify({"success": True, "data": order})


@app.route('/api/orders/<order_id>/status', methods=['POST'])
def update_order_status(order_id):
    """
    Demo/Admin Utility: Allows simulating order processing steps manually 
    from the developer options console.
    """
    data = request.json
    new_status = data.get('status')
    
    valid_statuses = ["Order Placed", "Preparing", "Out for Delivery", "Delivered"]
    if new_status not in valid_statuses:
        return jsonify({"success": False, "message": "Invalid Status value"}), 400

    if order_id in orders_database:
        orders_database[order_id]['status'] = new_status
        return jsonify({"success": True, "message": f"Order status updated to '{new_status}'"})
    
    return jsonify({"success": False, "message": "Order ID not found"}), 404


@app.route('/api/promo', methods=['POST'])
def validate_promo():
    """Simple promo code validator returning calculations for discount values."""
    data = request.json or {}
    code = data.get('code', '').upper()
    subtotal = float(data.get('subtotal', 0))

    if code in promo_codes:
        discount_rate = promo_codes[code]
        # Check if discount is fixed rate or percentage
        discount_value = subtotal * discount_rate if discount_rate < 1 else discount_rate
        discount_value = min(discount_value, subtotal) # Discount shouldn't exceed subtotal
        return jsonify({
            "success": True, 
            "discount": round(discount_value, 2),
            "message": f"Promo code applied! Saved ${discount_value:.2f}"
        })
    
    return jsonify({"success": False, "message": "Invalid Promo Code Specified"}), 400


# ==========================================
# CONNECTED SMART CHATBOT ENGINE
# (Keyword parsing + dynamic order tracking)
# ==========================================
@app.route('/api/chat', methods=['POST'])
def chatbot_engine():
    """
    Serves responses based on user queries.
    Parses requests to extract potential order numbers and query dynamic stats.
    """
    data = request.json or {}
    message = data.get('message', '').strip().lower()
    
    if not message:
        return jsonify({"response": "I didn't quite catch that. Could you please say something?"})

    # Response Logic Block
    # 1. Check for specific order status queries
    order_match = re.search(r'ord-\d{6}', message)
    if order_match:
        target_order = order_match.group(0).upper()
        if target_order in orders_database:
            status = orders_database[target_order]['status']
            cust_name = orders_database[target_order]['customer']['name']
            total = orders_database[target_order]['total']
            
            status_explanations = {
                "Order Placed": "The kitchen has received your order and will begin cooking soon.",
                "Preparing": "Our head chef is working on cooking your meal with fresh ingredients.",
                "Out for Delivery": "The delivery executive has picked up your meal and is speeding toward you!",
                "Delivered": "The tracker states this order has been dropped off. Enjoy your meal!"
            }
            
            return jsonify({
                "response": f"Hello {cust_name}! I found your order **{target_order}** (Total: ${total:.2f}). **Current Status: [{status}]**. {status_explanations[status]}"
            })
        else:
            return jsonify({
                "response": f"I see you mentioned order ID **{target_order}**, but I couldn't find that in our active system database. Please double-check your receipt code."
            })

    # 2. General FAQs and dynamic menu suggestion routines
    if "hello" in message or "hi" in message or "hey" in message:
        return jsonify({
            "response": "Hello there! Welcome to the Smart Food Bot. 🍔 You can ask me to: \n- **Recommend** items\n- Check on **discounts**\n- Search for **veggie** options\n- **Track your order** (just type 'track ORD-XXXXXX')"
        })
        
    elif "recommend" in message or "suggest" in message or "popular" in message or "special" in message:
        highly_rated = [item for item in menu_database if item['rating'] >= 4.8]
        selected = random.choice(highly_rated)
        return jsonify({
            "response": f"I highly recommend trying our **{selected['name']}** (${selected['price']})! It has a rating of ⭐ {selected['rating']}/5. Customers love it because: *'{selected['description']}'*"
        })
        
    elif "veg" in message or "vegetarian" in message:
        veg_items = [item['name'] for item in menu_database if item['is_veg']]
        list_str = ", ".join(veg_items)
        return jsonify({
            "response": f"We have some amazing 100% vegetarian options! Try these: \n🌱 **{list_str}**."
        })

    elif "discount" in message or "coupon" in message or "promo" in message:
        return jsonify({
            "response": "Hungry for discounts? Use code **WELCOME10** for 10% off, or **FOODIE20** to claim 20% off your entire meal! Enter them in the checkout form."
        })

    elif "help" in message or "support" in message or "contact" in message:
        return jsonify({
            "response": "Need a human touch? You can dial our support line at **1-800-DELISH-FOOD** or email support@foodieexpress.mock. We're here 24/7!"
        })

    elif "track" in message or "status" in message:
        # Prompting user how to ask about orders
        return jsonify({
            "response": "To track your current order, please type your active order ID directly into the chat (Example: 'Where is ORD-123456?')."
        })

    # 3. Fallback default response
    return jsonify({
        "response": "I'm not fully trained on that topic yet, but I'm learning! Try asking me about **veggie options**, **discounts**, **menu recommendations**, or ask to track an order!"
    })


# Start Server Hook
if __name__ == '__main__':
    print("====================================================")
    print(" FOODIE EXPRESS - 4TH YEAR PROJECT BACKEND RUNNING ")
    print(" Access App At: http://127.0.0.1:5000 ")
    print("====================================================")
    app.run(debug=True, port=5000)