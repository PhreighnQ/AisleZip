# Store Integration Agent for GroceryOptima

The Store Integration Agent is a comprehensive e-commerce integration service that provides seamless cart management, order placement, payment processing, and order tracking across multiple retail platforms. It acts as a unified interface between customers and various store APIs, enabling a consistent shopping experience regardless of the underlying retail platform.

## 🚀 Features

- **Multi-Store API Integration**: Unified interface for Walmart, Target, Safeway, Whole Foods, and other retailers
- **Advanced Cart Management**: Add, update, remove items with real-time synchronization
- **Secure Authentication**: OAuth2, JWT, and session-based authentication with automatic token refresh
- **Payment Processing**: Multiple payment methods with PCI compliance and fraud detection
- **Order Lifecycle Management**: Complete order tracking from placement to delivery
- **Real-Time Notifications**: Order status updates and delivery notifications
- **Loyalty Program Integration**: Points earning, redemption, and program management
- **Receipt Management**: Digital receipts with itemized details and tax information
- **Multi-Channel Support**: Web, mobile, voice, and API integration channels

## 📋 Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [Store API Integration](#store-api-integration)
- [Cart Management](#cart-management)
- [Payment Processing](#payment-processing)
- [Order Management](#order-management)
- [API Reference](#api-reference)
- [Configuration](#configuration)
- [Examples](#examples)
- [Best Practices](#best-practices)

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- aiohttp (for async HTTP requests)
- MCP Framework (already installed)
- Optional: cryptography (for enhanced security)

### Installation

```bash
# Navigate to the Store Integration Agent directory
cd agents/store-integration-agent

# Install dependencies
pip install aiohttp cryptography

# For production deployment
pip install gunicorn uvicorn
```

## 🚀 Quick Start

### Basic Store Integration

```python
from agents.store_integration_agent import StoreIntegrationAgent

# Create the agent
agent = StoreIntegrationAgent()
await agent.initialize()

# Authenticate with a store
auth_result = await agent.authenticate_user_handler({
    "method": "authenticate_user",
    "params": {
        "user_id": "user123",
        "store_id": "walmart",
        "username": "user@example.com",
        "password": "secure_password"
    }
})

if auth_result["result"]["authenticated"]:
    # Add items to cart
    await agent.add_to_cart_handler({
        "method": "add_to_cart",
        "params": {
            "user_id": "user123",
            "store_id": "walmart",
            "product_id": "milk_001",
            "product_name": "Whole Milk",
            "quantity": 2.0,
            "unit_price": 3.99
        }
    })

    # Checkout
    order_result = await agent.checkout_handler({
        "method": "checkout",
        "params": {
            "user_id": "user123",
            "store_id": "walmart",
            "payment_method": "credit_card",
            "delivery_method": "delivery",
            "delivery_address": {
                "street": "123 Main St",
                "city": "Anytown",
                "zip": "12345"
            }
        }
    })

    print(f"Order placed: {order_result['result']['order']['order_id']}")
```

### Multi-Store Shopping

```python
# Manage carts across multiple stores
stores = ["walmart", "target", "safeway"]

for store_id in stores:
    # Authenticate with each store
    await agent.authenticate_user_handler({
        "method": "authenticate_user",
        "params": {
            "user_id": "user123",
            "store_id": store_id,
            "username": f"user_{store_id}",
            "password": "password"
        }
    })

    # Add store-specific items
    await agent.add_to_cart_handler({
        "method": "add_to_cart",
        "params": {
            "user_id": "user123",
            "store_id": store_id,
            "product_id": f"{store_id}_special",
            "product_name": f"{store_id.title()} Special Item",
            "quantity": 1.0,
            "unit_price": 5.99
        }
    })

# Get cart summary for each store
for store_id in stores:
    cart_result = await agent.get_cart_handler({
        "method": "get_cart",
        "params": {
            "user_id": "user123",
            "store_id": store_id
        }
    })

    cart_data = cart_result["result"]["cart"]
    print(f"{store_id.title()}: {cart_data['item_count']} items, ${cart_data['total']:.2f}")
```

## 🏗️ Architecture

### Core Components

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Request  │ -> │  Authentication  │ -> │   Store API     │
│                 │    │   & Session      │    │   Integration   │
│ • Login         │    │   Management     │    │                 │
│ • Cart Ops      │    │                  │    │ • Walmart       │
│ • Checkout      │    │ • OAuth2         │    │ • Target        │
│ • Order Status  │    │ • JWT Tokens     │    │ • Safeway       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         v                       v                       v
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Cart         │    │   Payment        │    │   Order          │
│   Management   │    │   Processing     │    │   Management     │
│                 │    │                  │    │                 │
│ • Add/Remove   │    │ • Credit Cards   │    │ • Tracking       │
│ • Update Qty    │    │ • Digital Wallet │    │ • Status Updates │
│ • Multi-Store   │    │ • Store Credit   │    │ • History        │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌────────────────────┐
                    │   Notification     │
                    │   & Receipt        │
                    │   Management       │
                    │                    │
                    │ • Real-time        │
                    │   Updates          │
                    │ • Digital          │
                    │   Receipts         │
                    │ • SMS/Email        │
                    │   Notifications    │
                    └────────────────────┘
```

### Authentication Flow

```python
# Complete authentication and session management flow
async def authenticate_and_shop():
    # 1. User initiates authentication
    auth_request = {
        "user_id": "user123",
        "store_id": "walmart",
        "username": "user@example.com",
        "password": "password"
    }

    # 2. Agent validates credentials with store API
    session = await store_api.authenticate(auth_request)

    # 3. Session is created and stored
    agent.sessions[user_id][store_id] = session

    # 4. Subsequent requests use session for authentication
    cart_request = {
        "user_id": "user123",
        "store_id": "walmart",
        "session_token": session.access_token
    }

    # 5. Agent validates session before processing
    if agent.validate_session(user_id, store_id):
        return await process_cart_request(cart_request)
    else:
        return refresh_session_and_retry()
```

### Data Flow Architecture

```python
# Request -> Agent -> Store API -> Response flow
{
  "user_request": {
    "method": "add_to_cart",
    "user_id": "user123",
    "store_id": "walmart",
    "product": {"id": "milk", "quantity": 2}
  },
  "agent_processing": {
    "validate_session": true,
    "transform_request": true,
    "call_store_api": true,
    "process_response": true,
    "update_local_state": true
  },
  "store_api_call": {
    "endpoint": "/api/v1/cart/items",
    "method": "POST",
    "headers": {"Authorization": "Bearer token"},
    "body": {"product_id": "milk", "quantity": 2}
  },
  "response_processing": {
    "success": true,
    "cart_updated": true,
    "new_total": 8.99,
    "item_count": 3
  }
}
```

## 🔌 Store API Integration

### Supported Store APIs

#### Walmart API
```python
walmart_config = StoreConfig(
    store_id="walmart",
    store_name="Walmart",
    api_base_url="https://api.walmart.com",
    authentication_method=AuthenticationMethod.OAUTH2,
    client_id="your_client_id",
    client_secret="your_client_secret",
    endpoints={
        "auth_token": "/v1/oauth2/token",
        "cart": "/v1/carts/{cart_id}",
        "checkout": "/v1/checkouts",
        "orders": "/v1/orders"
    },
    supported_delivery_methods=["pickup", "delivery", "shipping"]
)
```

#### Target API
```python
target_config = StoreConfig(
    store_id="target",
    store_name="Target",
    api_base_url="https://api.target.com",
    authentication_method=AuthenticationMethod.JWT,
    api_key="your_api_key",
    endpoints={
        "auth_token": "/auth/jwt/token",
        "cart": "/v1/cart",
        "products": "/v1/products/{product_id}",
        "orders": "/v1/orders/{order_id}"
    },
    loyalty_program="Target Circle"
)
```

### Custom Store Integration

```python
class CustomStoreAPIClient(StoreAPIClient):
    """Custom store API implementation"""

    def __init__(self, store_id: str, api_key: str):
        super().__init__(store_id, f"https://api.{store_id}.com", api_key)

    async def authenticate(self, username: str, password: str) -> Optional[UserSession]:
        """Custom authentication logic"""
        # Implement store-specific authentication
        auth_data = {
            "username": username,
            "password": password,
            "api_key": self.api_key
        }

        async with self.session.post(f"{self.base_url}/auth", json=auth_data) as response:
            if response.status == 200:
                data = await response.json()
                return UserSession(
                    session_id=str(uuid.uuid4()),
                    user_id=username,
                    store_id=self.store_id,
                    access_token=data["token"],
                    expires_at=datetime.utcnow() + timedelta(hours=2)
                )
        return None

    async def add_to_cart(self, session: UserSession, product_id: str, quantity: float) -> bool:
        """Custom add to cart logic"""
        cart_data = {
            "product_id": product_id,
            "quantity": quantity,
            "session_id": session.session_id
        }

        headers = self._get_default_headers()
        headers["Authorization"] = f"Bearer {session.access_token}"

        async with self.session.post(f"{self.base_url}/cart/add", headers=headers, json=cart_data) as response:
            return response.status == 200

# Register custom store
agent.store_clients["custom_store"] = CustomStoreAPIClient("custom_store", "api_key")
```

## 🛒 Cart Management

### Cart Operations

#### Add to Cart
```python
# Add single item
await agent.add_to_cart_handler({
    "method": "add_to_cart",
    "params": {
        "user_id": "user123",
        "store_id": "walmart",
        "product_id": "milk_001",
        "product_name": "Whole Milk",
        "quantity": 2.0,
        "unit_price": 3.99,
        "special_instructions": "Lactose free if available"
    }
})

# Add multiple items (batch)
for item in shopping_list:
    await agent.add_to_cart_handler({
        "method": "add_to_cart",
        "params": {
            "user_id": "user123",
            "store_id": item["store_id"],
            "product_id": item["product_id"],
            "product_name": item["name"],
            "quantity": item["quantity"],
            "unit_price": item["price"]
        }
    })
```

#### Update Cart Items
```python
# Update item quantity
await agent.update_cart_item_handler({
    "method": "update_cart_item",
    "params": {
        "user_id": "user123",
        "store_id": "walmart",
        "cart_item_id": "cart_item_123",
        "quantity": 3.0
    }
})

# Update with special instructions
await agent.update_cart_item_handler({
    "method": "update_cart_item",
    "params": {
        "user_id": "user123",
        "store_id": "walmart",
        "cart_item_id": "cart_item_123",
        "quantity": 2.0,
        "special_instructions": "Extra ripe bananas preferred"
    }
})
```

#### Remove from Cart
```python
# Remove specific item
await agent.remove_from_cart_handler({
    "method": "remove_from_cart",
    "params": {
        "user_id": "user123",
        "store_id": "walmart",
        "cart_item_id": "cart_item_123"
    }
})

# Clear entire cart
await agent.clear_cart_handler({
    "method": "clear_cart",
    "params": {
        "user_id": "user123",
        "store_id": "walmart"
    }
})
```

### Multi-Store Cart Coordination

```python
# Coordinate carts across multiple stores
class MultiStoreCartCoordinator:
    def __init__(self, agent):
        self.agent = agent

    async def add_item_smart(self, user_id, product_name, quantity):
        """Add item to best available store"""
        # Search for product across all stores
        best_option = await self.find_best_product_option(product_name)

        if best_option:
            return await self.agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": best_option["store_id"],
                    "product_id": best_option["product_id"],
                    "product_name": product_name,
                    "quantity": quantity,
                    "unit_price": best_option["price"]
                }
            })

    async def find_best_product_option(self, product_name):
        """Find best product option across stores"""
        # This would integrate with Catalog Matching Agent
        # For now, return mock best option
        return {
            "store_id": "walmart",
            "product_id": f"walmart_{product_name.lower()}",
            "price": 4.99,
            "availability": "in_stock",
            "rating": 4.5
        }

    async def get_combined_cart_summary(self, user_id):
        """Get summary of all carts"""
        stores = ["walmart", "target", "safeway"]
        total_items = 0
        total_cost = 0.0

        for store_id in stores:
            try:
                cart_result = await self.agent.get_cart_handler({
                    "method": "get_cart",
                    "params": {"user_id": user_id, "store_id": store_id}
                })

                cart_data = cart_result["result"]["cart"]
                total_items += cart_data["item_count"]
                total_cost += cart_data["total"]
            except:
                continue  # Skip stores where user is not authenticated

        return {
            "total_stores": len(stores),
            "total_items": total_items,
            "total_cost": total_cost,
            "average_cost_per_store": total_cost / len(stores) if total_cost > 0 else 0
        }

# Usage
coordinator = MultiStoreCartCoordinator(agent)
await coordinator.add_item_smart("user123", "organic milk", 1.0)
summary = await coordinator.get_combined_cart_summary("user123")
```

## 💳 Payment Processing

### Payment Methods

#### Credit/Debit Cards
```python
payment_info = {
    "payment_method": "credit_card",
    "card_number": "4111111111111111",  # Tokenized in production
    "expiry_month": 12,
    "expiry_year": 2025,
    "cvv": "123",
    "cardholder_name": "John Doe",
    "billing_address": {
        "street": "123 Main St",
        "city": "Anytown",
        "state": "NY",
        "zip": "12345"
    },
    "save_for_future": True
}
```

#### Digital Wallets
```python
payment_info = {
    "payment_method": "digital_wallet",
    "wallet_type": "apple_pay",
    "wallet_token": "apple_pay_token_123",
    "device_id": "device_456"
}
```

#### Store Credit and Loyalty
```python
payment_info = {
    "payment_method": "store_credit",
    "loyalty_points_used": 500,
    "store_credit_used": 10.00,
    "remaining_balance": 25.50
}
```

### Secure Payment Processing

```python
class PaymentProcessor:
    def __init__(self, agent):
        self.agent = agent

    async def process_payment(self, payment_info, order_total):
        """Process payment securely"""
        # 1. Validate payment method
        if not self.validate_payment_method(payment_info):
            raise ValueError("Invalid payment method")

        # 2. Tokenize sensitive data
        tokenized_payment = await self.tokenize_payment_data(payment_info)

        # 3. Process payment with store
        payment_result = await self.process_with_store(tokenized_payment, order_total)

        # 4. Handle 3D Secure if required
        if payment_result.get("requires_3ds"):
            return await self.handle_3d_secure(payment_result)

        # 5. Confirm payment
        return await self.confirm_payment(payment_result)

    async def tokenize_payment_data(self, payment_info):
        """Tokenize sensitive payment data"""
        # In production, use PCI-compliant tokenization service
        tokenizer = PaymentTokenizer()
        return await tokenizer.tokenize(payment_info)

    async def process_with_store(self, payment_info, amount):
        """Process payment through store API"""
        # Implementation depends on store's payment API
        payment_request = {
            "amount": amount,
            "currency": "USD",
            "payment_method": payment_info["payment_method"],
            "token": payment_info.get("token")
        }

        # Call store's payment endpoint
        return await self.store_api.process_payment(payment_request)

    async def handle_3d_secure(self, payment_result):
        """Handle 3D Secure authentication"""
        # Redirect user to 3D Secure page or handle app-based authentication
        return {
            "status": "pending_3ds",
            "redirect_url": payment_result["3ds_url"],
            "transaction_id": payment_result["transaction_id"]
        }
```

### Loyalty Program Integration

```python
class LoyaltyManager:
    def __init__(self, agent):
        self.agent = agent

    async def apply_loyalty_points(self, user_id, store_id, order_total):
        """Apply available loyalty points to order"""
        # Get user's loyalty balance
        loyalty_balance = await self.get_loyalty_balance(user_id, store_id)

        # Calculate maximum points that can be applied
        max_points = min(loyalty_balance, int(order_total * 100))  # 1 point per $0.01

        # Apply points to order
        points_value = max_points / 100  # Convert points to dollars

        return {
            "points_available": loyalty_balance,
            "points_to_apply": max_points,
            "points_value": points_value,
            "new_total": order_total - points_value
        }

    async def earn_loyalty_points(self, user_id, store_id, order_total):
        """Calculate loyalty points earned from purchase"""
        # Different stores have different earning rates
        earning_rates = {
            "walmart": 1,      # 1 point per $1
            "target": 1,       # 1 point per $1
            "safeway": 2,      # 2 points per $1
            "whole_foods": 1   # 1 point per $1
        }

        rate = earning_rates.get(store_id, 1)
        points_earned = int(order_total * rate)

        return {
            "points_earned": points_earned,
            "earning_rate": rate,
            "points_per_dollar": rate
        }

    async def get_loyalty_balance(self, user_id, store_id):
        """Get current loyalty points balance"""
        # In production, this would call the store's loyalty API
        # Mock implementation
        return 2500  # 25.00 in points
```

## 📦 Order Management

### Order Lifecycle

```python
# Complete order lifecycle management
class OrderManager:
    def __init__(self, agent):
        self.agent = agent
        self.order_states = {
            "pending": "Order received, awaiting confirmation",
            "confirmed": "Order confirmed, preparing for fulfillment",
            "processing": "Order is being prepared",
            "ready_for_pickup": "Order ready for pickup",
            "out_for_delivery": "Order is out for delivery",
            "delivered": "Order has been delivered",
            "cancelled": "Order has been cancelled",
            "refunded": "Order has been refunded"
        }

    async def track_order(self, user_id, store_id, order_id):
        """Track order through its lifecycle"""
        while True:
            status_result = await self.agent.get_order_status_handler({
                "method": "get_order_status",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                }
            })

            current_status = status_result["result"]["status"]
            print(f"Order {order_id}: {current_status}")

            if current_status in ["delivered", "cancelled", "refunded"]:
                break

            # Wait before checking again
            await asyncio.sleep(30)  # Check every 30 seconds

    async def modify_order(self, user_id, store_id, order_id, modifications):
        """Modify existing order"""
        return await self.agent.modify_order_handler({
            "method": "modify_order",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id,
                "modifications": modifications
            }
        })

    async def cancel_order(self, user_id, store_id, order_id):
        """Cancel existing order"""
        return await self.agent.cancel_order_handler({
            "method": "cancel_order",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id
            }
        })

# Usage
order_manager = OrderManager(agent)
await order_manager.track_order("user123", "walmart", "order_123")

# Modify delivery time
await order_manager.modify_order("user123", "walmart", "order_123", {
    "delivery_time": "2024-01-15T16:00:00Z",
    "special_instructions": "Please call upon arrival"
})
```

### Order History and Analytics

```python
class OrderHistoryManager:
    def __init__(self, agent):
        self.agent = agent

    async def get_order_history(self, user_id, store_id=None, limit=50):
        """Get user's order history"""
        return await self.agent.get_order_history_handler({
            "method": "get_order_history",
            "params": {
                "user_id": user_id,
                "store_id": store_id,  # Optional: filter by store
                "limit": limit
            }
        })

    async def analyze_spending_patterns(self, user_id):
        """Analyze user's spending patterns"""
        history_result = await self.get_order_history(user_id, limit=100)
        orders = history_result["result"]["orders"]

        total_spent = sum(order["order_total"] for order in orders)
        total_orders = len(orders)
        average_order = total_spent / total_orders if total_orders > 0 else 0

        # Analyze by store
        store_spending = {}
        for order in orders:
            store_id = order["store_id"]
            if store_id not in store_spending:
                store_spending[store_id] = {"total": 0, "count": 0}
            store_spending[store_id]["total"] += order["order_total"]
            store_spending[store_id]["count"] += 1

        # Analyze by category (simplified)
        category_spending = {
            "groceries": total_spent * 0.7,
            "household": total_spent * 0.2,
            "personal": total_spent * 0.1
        }

        return {
            "total_spent": total_spent,
            "total_orders": total_orders,
            "average_order": average_order,
            "store_breakdown": store_spending,
            "category_breakdown": category_spending,
            "most_frequent_store": max(store_spending, key=lambda x: store_spending[x]["count"]),
            "highest_spending_store": max(store_spending, key=lambda x: store_spending[x]["total"])
        }

    async def get_receipt(self, user_id, store_id, order_id):
        """Get detailed receipt for order"""
        return await self.agent.get_receipt_handler({
            "method": "get_receipt",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id
            }
        })

# Usage
history_manager = OrderHistoryManager(agent)
analytics = await history_manager.analyze_spending_patterns("user123")
receipt = await history_manager.get_receipt("user123", "walmart", "order_123")
```

## 🔧 API Reference

### Authentication Methods

#### `authenticate_user`
Authenticate user with store and establish session.

```json
{
  "method": "authenticate_user",
  "params": {
    "user_id": "user123",
    "store_id": "walmart",
    "username": "user@example.com",
    "password": "secure_password"
  }
}
```

**Response:**
```json
{
  "result": {
    "authenticated": true,
    "session_id": "session_123",
    "user_id": "user123",
    "store_id": "walmart",
    "expires_at": "2024-01-15T12:00:00Z"
  }
}
```

### Cart Management Methods

#### `get_cart`
Get user's shopping cart for a store.

```json
{
  "method": "get_cart",
  "params": {
    "user_id": "user123",
    "store_id": "walmart"
  }
}
```

**Response:**
```json
{
  "result": {
    "cart": {
      "cart_id": "cart_123",
      "store_id": "walmart",
      "user_id": "user123",
      "items": [
        {
          "cart_item_id": "item_123",
          "product_id": "milk_001",
          "product_name": "Whole Milk",
          "quantity": 2.0,
          "unit_price": 3.99,
          "subtotal": 7.98
        }
      ],
      "subtotal": 7.98,
      "tax_amount": 0.64,
      "delivery_fee": 4.99,
      "total": 13.61,
      "item_count": 1
    }
  }
}
```

#### `add_to_cart`
Add item to shopping cart.

```json
{
  "method": "add_to_cart",
  "params": {
    "user_id": "user123",
    "store_id": "walmart",
    "product_id": "milk_001",
    "product_name": "Whole Milk",
    "quantity": 2.0,
    "unit_price": 3.99,
    "special_instructions": "Lactose free preferred"
  }
}
```

#### `checkout`
Process checkout and place order.

```json
{
  "method": "checkout",
  "params": {
    "user_id": "user123",
    "store_id": "walmart",
    "payment_method": "credit_card",
    "delivery_method": "delivery",
    "delivery_address": {
      "street": "123 Main St",
      "city": "Anytown",
      "state": "NY",
      "zip": "12345"
    },
    "contact_name": "John Doe",
    "contact_phone": "555-0123",
    "special_instructions": "Ring doorbell twice"
  }
}
```

**Response:**
```json
{
  "result": {
    "success": true,
    "order": {
      "order_id": "order_123",
      "user_id": "user123",
      "store_id": "walmart",
      "order_total": 13.61,
      "order_status": "confirmed",
      "estimated_delivery_time": "2024-01-15T15:30:00Z",
      "cart": {...},
      "payment_info": {...},
      "delivery_info": {...}
    }
  }
}
```

### Order Management Methods

#### `get_order_status`
Get current status of an order.

```json
{
  "method": "get_order_status",
  "params": {
    "user_id": "user123",
    "store_id": "walmart",
    "order_id": "order_123"
  }
}
```

**Response:**
```json
{
  "result": {
    "order_id": "order_123",
    "status": "out_for_delivery",
    "user_id": "user123",
    "store_id": "walmart"
  }
}
```

#### `modify_order`
Modify an existing order.

```json
{
  "method": "modify_order",
  "params": {
    "user_id": "user123",
    "store_id": "walmart",
    "order_id": "order_123",
    "modifications": {
      "delivery_time": "2024-01-15T16:00:00Z",
      "special_instructions": "Please call upon arrival"
    }
  }
}
```

## ⚙️ Configuration

### Environment Variables

```bash
# Store API Configuration
export STORE_INTEGRATION_WALMART_API_URL="https://api.walmart.com"
export STORE_INTEGRATION_WALMART_CLIENT_ID="your_client_id"
export STORE_INTEGRATION_WALMART_CLIENT_SECRET="your_client_secret"

export STORE_INTEGRATION_TARGET_API_URL="https://api.target.com"
export STORE_INTEGRATION_TARGET_API_KEY="your_api_key"

# Authentication
export STORE_INTEGRATION_SESSION_TIMEOUT=480
export STORE_INTEGRATION_ENCRYPT_SESSIONS="true"

# Cart Management
export STORE_INTEGRATION_MAX_CART_ITEMS=100
export STORE_INTEGRATION_MAX_CONCURRENT_USERS=1000

# Payment Processing
export STORE_INTEGRATION_PAYMENT_TIMEOUT=300
export STORE_INTEGRATION_MAX_PAYMENT_ATTEMPTS=3

# Order Management
export STORE_INTEGRATION_MAX_ORDERS_PER_DAY=10
export STORE_INTEGRATION_ORDER_TIMEOUT=30

# Monitoring
export STORE_INTEGRATION_ENABLE_AUDIT_LOGGING="true"
export STORE_INTEGRATION_METRICS_ENABLED="true"
```

### Configuration File

```python
from agents.store_integration_agent.config import StoreIntegrationConfig

config = StoreIntegrationConfig(
    # Store configurations
    store_configs={
        "walmart": StoreConfig(
            store_id="walmart",
            store_name="Walmart",
            api_base_url="https://api.walmart.com",
            authentication_method=AuthenticationMethod.OAUTH2,
            client_id="your_client_id",
            client_secret="your_client_secret",
            supported_delivery_methods=["pickup", "delivery", "shipping"]
        ),
        "target": StoreConfig(
            store_id="target",
            store_name="Target",
            api_base_url="https://api.target.com",
            authentication_method=AuthenticationMethod.API_KEY,
            api_key="your_api_key"
        )
    },

    # Authentication settings
    authentication=AuthenticationConfig(
        session_timeout_minutes=480,
        max_sessions_per_user=5,
        encrypt_session_data=True,
        validate_session_ip=True
    ),

    # Cart management
    cart=CartConfig(
        max_items_per_cart=100,
        cart_timeout_minutes=1440,
        enable_cart_sharing=False,
        persist_cart_data=True
    ),

    # Payment processing
    payment=PaymentConfig(
        supported_payment_methods=["credit_card", "digital_wallet", "store_credit"],
        payment_timeout_seconds=300,
        enable_payment_retry=True,
        tokenize_card_data=True
    ),

    # Order management
    order=OrderConfig(
        max_orders_per_user_per_day=10,
        order_timeout_minutes=30,
        enable_order_tracking=True,
        enable_order_notifications=True
    )
)
```

## 💡 Examples

### Complete Shopping Workflow

```python
async def complete_shopping_workflow():
    """Complete end-to-end shopping workflow"""

    agent = StoreIntegrationAgent()
    await agent.initialize()

    user_id = "demo_user"

    try:
        # Step 1: Authenticate with multiple stores
        stores = ["walmart", "target", "safeway"]

        for store_id in stores:
            auth_result = await agent.authenticate_user_handler({
                "method": "authenticate_user",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "username": f"{user_id}_{store_id}",
                    "password": "demo_password"
                }
            })

            if not auth_result["result"]["authenticated"]:
                print(f"Failed to authenticate with {store_id}")
                continue

            print(f"Authenticated with {store_id}")

        # Step 2: Add items to carts
        shopping_items = [
            {"store": "walmart", "product": "milk", "name": "Whole Milk", "price": 3.99, "qty": 2},
            {"store": "target", "product": "bread", "name": "White Bread", "price": 2.49, "qty": 1},
            {"store": "safeway", "product": "eggs", "name": "Dozen Eggs", "price": 4.99, "qty": 1},
            {"store": "walmart", "product": "cheese", "name": "Cheddar Cheese", "price": 5.99, "qty": 1}
        ]

        for item in shopping_items:
            result = await agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": item["store"],
                    "product_id": item["product"],
                    "product_name": item["name"],
                    "quantity": item["qty"],
                    "unit_price": item["price"]
                }
            })

            if result["result"]["success"]:
                cart_summary = result["result"]["cart_summary"]
                print(f"Added {item['name']} to {item['store']}: ${item['price']:.2f} x {item['qty']}")
                print(f"  Cart: {cart_summary['item_count']} items, ${cart_summary['total']:.2f}")

        # Step 3: Review all carts
        print("\n=== Cart Summary ===")
        for store_id in stores:
            cart_result = await agent.get_cart_handler({
                "method": "get_cart",
                "params": {"user_id": user_id, "store_id": store_id}
            })

            cart_data = cart_result["result"]["cart"]
            if cart_data["item_count"] > 0:
                print(f"\n{store_id.title()} Cart:")
                print(f"  Items: {cart_data['item_count']}")
                print(f"  Subtotal: ${cart_data['subtotal']:.2f}")
                print(f"  Total: ${cart_data['total']:.2f}")

                for item in cart_data["items"]:
                    print(f"    • {item['product_name']}: {item['quantity']} x ${item['unit_price']:.2f}")

        # Step 4: Checkout from each store
        print("\n=== Checkout Process ===")
        order_ids = []

        for store_id in stores:
            # Get cart to check if there are items
            cart_result = await agent.get_cart_handler({
                "method": "get_cart",
                "params": {"user_id": user_id, "store_id": store_id}
            })

            cart_data = cart_result["result"]["cart"]
            if cart_data["item_count"] == 0:
                continue

            # Checkout
            checkout_result = await agent.checkout_handler({
                "method": "checkout",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "payment_method": "credit_card",
                    "delivery_method": "pickup" if store_id == "walmart" else "delivery",
                    "pickup_location": "Store Counter" if store_id == "walmart" else None,
                    "delivery_address": {
                        "street": "123 Demo St",
                        "city": "Demo City",
                        "state": "DC",
                        "zip": "12345"
                    } if store_id != "walmart" else None,
                    "contact_name": "Demo User",
                    "contact_phone": "555-0199"
                }
            })

            if checkout_result["result"]["success"]:
                order_data = checkout_result["result"]["order"]
                order_ids.append(order_data["order_id"])
                print(f"✓ {store_id.title()} order placed: {order_data['order_id']}")
                print(f"  Total: ${order_data['order_total']:.2f}")
                print(f"  Status: {order_data['order_status']}")
            else:
                print(f"✗ {store_id.title()} checkout failed")

        # Step 5: Track orders
        print("\n=== Order Tracking ===")
        for order_id in order_ids:
            # Extract store_id from order_id (in real implementation, you'd track this)
            store_id = order_id.split('_')[0] if '_' in order_id else "walmart"

            status_result = await agent.get_order_status_handler({
                "method": "get_order_status",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                }
            })

            print(f"Order {order_id}: {status_result['result']['status']}")

        # Step 6: Get receipts
        print("\n=== Order Receipts ===")
        for order_id in order_ids:
            store_id = order_id.split('_')[0] if '_' in order_id else "walmart"

            receipt_result = await agent.get_receipt_handler({
                "method": "get_receipt",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                }
            })

            if "receipt" in receipt_result.get("result", {}):
                receipt = receipt_result["result"]["receipt"]
                print(f"\nReceipt for {order_id}:")
                print(f"  Store: {receipt['store_id']}")
                print(f"  Total: ${receipt['order_total']:.2f}")
                print(f"  Status: {receipt['order_status']}")

    finally:
        await agent.shutdown()

# Run the complete workflow
await complete_shopping_workflow()
```

### Multi-Store Price Comparison

```python
async def compare_prices_across_stores():
    """Compare product prices across multiple stores"""

    agent = StoreIntegrationAgent()
    await agent.initialize()

    user_id = "price_comparison_user"
    product_name = "organic milk"
    quantity = 1.0

    # Authenticate with stores
    stores = ["walmart", "target", "safeway", "whole_foods"]

    price_comparison = {}

    for store_id in stores:
        try:
            # Authenticate
            await agent.authenticate_user_handler({
                "method": "authenticate_user",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "username": f"{user_id}_{store_id}",
                    "password": "password"
                }
            })

            # Mock product prices (in real implementation, this would come from catalog matching)
            mock_prices = {
                "walmart": 3.99,
                "target": 4.49,
                "safeway": 4.99,
                "whole_foods": 5.99
            }

            price = mock_prices.get(store_id, 4.99)

            # Add to cart to test integration
            await agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "product_id": f"{store_id}_{product_name.replace(' ', '_')}",
                    "product_name": product_name,
                    "quantity": quantity,
                    "unit_price": price
                }
            })

            price_comparison[store_id] = {
                "price": price,
                "availability": "in_stock",
                "rating": 4.0
            }

            print(f"{store_id.title()}: ${price:.2f}")

        except Exception as e:
            print(f"Error with {store_id}: {e}")
            continue

    # Find best price
    if price_comparison:
        best_store = min(price_comparison, key=lambda x: price_comparison[x]["price"])
        best_price = price_comparison[best_store]["price"]

        print(f"\n🏆 Best price: {best_store.title()} - ${best_price:.2f}")

        # Calculate savings
        max_price = max(p["price"] for p in price_comparison.values())
        savings = max_price - best_price
        print(f"💰 Potential savings: ${savings:.2f}")

    await agent.shutdown()

# Run price comparison
await compare_prices_across_stores()
```

### Loyalty Program Integration

```python
async def loyalty_program_demo():
    """Demonstrate loyalty program integration"""

    agent = StoreIntegrationAgent()
    await agent.initialize()

    user_id = "loyalty_user"

    # Authenticate with stores that have loyalty programs
    loyalty_stores = ["walmart", "target", "safeway"]

    for store_id in loyalty_stores:
        await agent.authenticate_user_handler({
            "method": "authenticate_user",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "username": f"{user_id}_{store_id}",
                "password": "password"
            }
        })

        # Mock loyalty balance (in real implementation, this would come from store API)
        loyalty_balances = {
            "walmart": {"points": 1500, "dollars": 15.00},
            "target": {"points": 2500, "dollars": 25.00},
            "safeway": {"points": 3200, "dollars": 32.00}
        }

        balance = loyalty_balances.get(store_id, {"points": 0, "dollars": 0.00})

        print(f"{store_id.title()} Loyalty:")
        print(f"  Points: {balance['points']}")
        print(f"  Value: ${balance['dollars']:.2f}")

        # Make a purchase to earn points
        order_total = 25.99

        # Calculate points earned
        earning_rates = {"walmart": 1, "target": 1, "safeway": 2}
        points_earned = int(order_total * earning_rates.get(store_id, 1))

        print(f"  Points to be earned: {points_earned} (from ${order_total:.2f} purchase)")
        print(f"  New balance: {balance['points'] + points_earned}")

    await agent.shutdown()

# Run loyalty demo
await loyalty_program_demo()
```

## 🎯 Best Practices

### Security Best Practices

```python
# Secure session management
class SecureSessionManager:
    def __init__(self):
        self.encryption_key = os.getenv("SESSION_ENCRYPTION_KEY")
        self.validator = SessionValidator()

    async def create_secure_session(self, user_id, store_id):
        """Create encrypted session"""
        session_data = {
            "user_id": user_id,
            "store_id": store_id,
            "created_at": datetime.utcnow(),
            "ip_address": self.get_client_ip(),
            "user_agent": self.get_user_agent()
        }

        # Encrypt sensitive session data
        encrypted_data = self.encrypt_session_data(session_data)

        session = UserSession(
            session_id=self.generate_secure_id(),
            user_id=user_id,
            store_id=store_id,
            access_token=self.generate_access_token(),
            session_data=encrypted_data
        )

        return session

    def validate_session_security(self, session, request):
        """Validate session security parameters"""
        # Check IP address consistency
        if session.ip_address != request.ip_address:
            raise SecurityException("IP address mismatch")

        # Check user agent consistency
        if session.user_agent != request.user_agent:
            raise SecurityException("User agent mismatch")

        # Check session expiration
        if session.is_expired():
            raise SecurityException("Session expired")

        return True
```

### Error Handling and Recovery

```python
# Comprehensive error handling
class ErrorHandler:
    def __init__(self, agent):
        self.agent = agent
        self.retry_strategies = {
            "network_error": RetryStrategy(max_attempts=3, backoff=2.0),
            "auth_error": RetryStrategy(max_attempts=2, backoff=5.0),
            "rate_limit": RetryStrategy(max_attempts=5, backoff=10.0)
        }

    async def handle_error(self, error, operation, context):
        """Handle different types of errors"""

        if isinstance(error, NetworkError):
            return await self.handle_network_error(error, operation, context)

        elif isinstance(error, AuthenticationError):
            return await self.handle_auth_error(error, operation, context)

        elif isinstance(error, RateLimitError):
            return await self.handle_rate_limit(error, operation, context)

        elif isinstance(error, PaymentError):
            return await self.handle_payment_error(error, operation, context)

        else:
            return await self.handle_generic_error(error, operation, context)

    async def handle_network_error(self, error, operation, context):
        """Handle network connectivity issues"""
        retry_strategy = self.retry_strategies["network_error"]

        for attempt in range(retry_strategy.max_attempts):
            try:
                # Retry the operation
                return await self.retry_operation(operation, context)
            except NetworkError:
                if attempt < retry_strategy.max_attempts - 1:
                    await asyncio.sleep(retry_strategy.backoff * (2 ** attempt))
                else:
                    raise

    async def handle_auth_error(self, error, operation, context):
        """Handle authentication failures"""
        # Try to refresh authentication
        if await self.refresh_authentication(context):
            return await self.retry_operation(operation, context)
        else:
            # Authentication failed, user needs to re-authenticate
            raise AuthenticationExpiredException()

    async def handle_rate_limit(self, error, operation, context):
        """Handle rate limiting"""
        retry_strategy = self.retry_strategies["rate_limit"]

        # Wait for rate limit to reset
        wait_time = error.retry_after if hasattr(error, 'retry_after') else 60
        await asyncio.sleep(wait_time)

        # Retry with backoff
        return await self.retry_operation(operation, context)
```

### Performance Optimization

```python
# Performance optimization techniques
class PerformanceOptimizer:
    def __init__(self, agent):
        self.agent = agent
        self.cache = PerformanceCache()
        self.connection_pool = ConnectionPool()

    async def optimize_cart_operations(self):
        """Optimize cart operations"""
        # Batch cart updates
        # Prefetch frequently accessed data
        # Use connection pooling
        # Implement request deduplication
        pass

    async def optimize_checkout_process(self):
        """Optimize checkout process"""
        # Pre-validate payment information
        # Cache user preferences
        # Parallelize API calls
        # Implement early validation
        pass

    async def optimize_order_tracking(self):
        """Optimize order tracking"""
        # Use websockets for real-time updates
        # Implement smart polling intervals
        # Cache order status
        # Batch status updates
        pass

# Usage
optimizer = PerformanceOptimizer(agent)
await optimizer.optimize_cart_operations()
```

### Monitoring and Analytics

```python
# Comprehensive monitoring
class MonitoringService:
    def __init__(self, agent):
        self.agent = agent
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()

    async def monitor_cart_performance(self):
        """Monitor cart operation performance"""
        while True:
            metrics = await self.metrics_collector.get_cart_metrics()

            # Check performance thresholds
            if metrics.average_response_time > 2.0:
                await self.alert_manager.send_alert(
                    "Cart operations slow",
                    f"Average response time: {metrics.average_response_time:.2f}s"
                )

            if metrics.error_rate > 0.05:
                await self.alert_manager.send_alert(
                    "High cart error rate",
                    f"Error rate: {metrics.error_rate:.2%}"
                )

            await asyncio.sleep(60)  # Check every minute

    async def monitor_checkout_success_rate(self):
        """Monitor checkout success rates"""
        while True:
            success_rate = await self.get_checkout_success_rate()

            if success_rate < 0.95:
                await self.alert_manager.send_alert(
                    "Low checkout success rate",
                    f"Success rate: {success_rate:.2%}"
                )

            await asyncio.sleep(300)  # Check every 5 minutes

    async def generate_performance_report(self):
        """Generate comprehensive performance report"""
        report = {
            "cart_operations": await self.metrics_collector.get_cart_metrics(),
            "checkout_performance": await self.get_checkout_metrics(),
            "order_fulfillment": await self.get_order_metrics(),
            "user_satisfaction": await self.get_satisfaction_metrics(),
            "system_health": await self.get_health_metrics()
        }

        return report
```

## 🔍 Troubleshooting

### Common Issues

**Authentication Problems**
```python
# Diagnose authentication issues
async def diagnose_auth_issues(user_id, store_id):
    """Diagnose authentication problems"""

    # Check if store is supported
    if store_id not in agent.store_clients:
        print(f"Store '{store_id}' is not supported")
        return False

    # Check if user session exists
    session = agent._get_user_session(user_id, store_id)
    if not session:
        print("No session found - user needs to authenticate")
        return False

    # Check if session is expired
    if session.is_expired():
        print("Session is expired - needs refresh")
        return False

    # Test API connectivity
    try:
        client = agent.store_clients[store_id]
        # Attempt a simple API call
        test_result = await client.test_connection(session)
        if test_result:
            print("API connectivity OK")
            return True
        else:
            print("API connectivity failed")
            return False
    except Exception as e:
        print(f"API connection error: {e}")
        return False
```

**Cart Synchronization Issues**
```python
# Fix cart synchronization problems
async def fix_cart_sync_issues(user_id, store_id):
    """Fix cart synchronization issues"""

    # Clear local cart cache
    if store_id in agent.user_carts[user_id]:
        del agent.user_carts[user_id][store_id]

    # Re-fetch cart from store API
    session = agent._validate_session(user_id, store_id)
    if session:
        client = agent.store_clients[store_id]
        store_cart = await client.get_cart(session)

        if store_cart:
            agent.user_carts[user_id][store_id] = store_cart
            print("Cart synchronized successfully")
            return True

    print("Failed to synchronize cart")
    return False
```

**Payment Processing Issues**
```python
# Handle payment processing problems
async def handle_payment_issues(order_id, payment_info):
    """Handle payment processing issues"""

    # Check payment method validity
    if payment_info.payment_method not in agent.payment_config.supported_payment_methods:
        print(f"Unsupported payment method: {payment_info.payment_method}")
        return False

    # Validate payment amount
    if payment_info.amount <= 0:
        print("Invalid payment amount")
        return False

    # Check for sufficient funds (if applicable)
    if payment_info.payment_method == "store_credit":
        balance = await agent.check_store_credit_balance(payment_info)
        if balance < payment_info.amount:
            print("Insufficient store credit")
            return False

    # Retry payment with exponential backoff
    for attempt in range(agent.payment_config.max_payment_attempts):
        try:
            result = await agent.process_payment(payment_info, order_id)
            if result.success:
                print(f"Payment successful on attempt {attempt + 1}")
                return True
        except Exception as e:
            print(f"Payment attempt {attempt + 1} failed: {e}")
            if attempt < agent.payment_config.max_payment_attempts - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                await asyncio.sleep(wait_time)

    print("All payment attempts failed")
    return False
```

**Order Tracking Problems**
```python
# Fix order tracking issues
async def fix_order_tracking_issues(order_id, user_id, store_id):
    """Fix order tracking problems"""

    # Check if order exists locally
    if order_id not in agent.active_orders:
        print("Order not found in local cache")
        # Try to fetch from store API
        session = agent._validate_session(user_id, store_id)
        if session:
            client = agent.store_clients[store_id]
            order_data = await client.get_order_details(session, order_id)
            if order_data:
                agent.active_orders[order_id] = order_data
                print("Order data retrieved from store")
            else:
                print("Order not found at store")
                return False

    # Check tracking status
    order = agent.active_orders[order_id]
    status = await agent.get_order_status_handler({
        "method": "get_order_status",
        "params": {"user_id": user_id, "store_id": store_id, "order_id": order_id}
    })

    if status["result"]["status"] != order.order_status:
        print(f"Status mismatch - updating from {order.order_status} to {status['result']['status']}")
        order.order_status = status["result"]["status"]

    return True
```

### Logging and Debugging

```python
# Enable detailed logging for debugging
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('store_integration_debug.log'),
        logging.StreamHandler()
    ]
)

# Enable MCP message logging
agent.logger.setLevel(logging.DEBUG)
agent.log_all_messages = True

# Enable performance timing
agent.enable_performance_logging = True

# Log all API calls
for store_id, client in agent.store_clients.items():
    client.logger.setLevel(logging.DEBUG)
```

### Health Checks

```python
# Comprehensive health check
async def run_health_check():
    """Run comprehensive health check"""

    health_status = {
        "overall_status": "healthy",
        "components": {},
        "issues": []
    }

    # Check database connectivity
    try:
        await agent.check_database_connection()
        health_status["components"]["database"] = "healthy"
    except Exception as e:
        health_status["components"]["database"] = "unhealthy"
        health_status["issues"].append(f"Database: {e}")

    # Check store API connectivity
    for store_id, client in agent.store_clients.items():
        try:
            await client.health_check()
            health_status["components"][f"store_{store_id}"] = "healthy"
        except Exception as e:
            health_status["components"][f"store_{store_id}"] = "unhealthy"
            health_status["issues"].append(f"Store {store_id}: {e}")

    # Check authentication service
    try:
        await agent.check_auth_service()
        health_status["components"]["authentication"] = "healthy"
    except Exception as e:
        health_status["components"]["authentication"] = "unhealthy"
        health_status["issues"].append(f"Authentication: {e}")

    # Check payment processing
    try:
        await agent.check_payment_service()
        health_status["components"]["payment"] = "healthy"
    except Exception as e:
        health_status["components"]["payment"] = "unhealthy"
        health_status["issues"].append(f"Payment: {e}")

    # Overall status
    unhealthy_components = [comp for comp, status in health_status["components"].items() if status == "unhealthy"]
    if unhealthy_components:
        health_status["overall_status"] = "degraded"
        if len(unhealthy_components) > 2:
            health_status["overall_status"] = "unhealthy"

    return health_status

# Run health check
health = await run_health_check()
print(f"Health Status: {health['overall_status']}")
for component, status in health["components"].items():
    print(f"  {component}: {status}")

if health["issues"]:
    print("\nIssues:")
    for issue in health["issues"]:
        print(f"  • {issue}")
```

## 📈 Metrics and Monitoring

### Key Metrics

The Store Integration Agent tracks comprehensive metrics:

- **Authentication Metrics**: Success rates, session duration, failure reasons
- **Cart Metrics**: Operation times, error rates, abandonment rates
- **Order Metrics**: Conversion rates, fulfillment times, cancellation rates
- **Payment Metrics**: Success rates, processing times, chargeback rates
- **API Performance**: Response times, error rates, rate limiting
- **User Experience**: Session duration, feature usage, satisfaction scores

### CloudWatch Integration

```python
# CloudWatch metrics configuration
metrics_config = {
    "namespace": "GroceryOptima/StoreIntegration",
    "metrics": [
        {
            "name": "AuthenticationSuccessRate",
            "unit": "Percent",
            "dimensions": {"StoreId": store_id}
        },
        {
            "name": "CartOperationTime",
            "unit": "Milliseconds",
            "dimensions": {"Operation": operation_type}
        },
        {
            "name": "OrderFulfillmentTime",
            "unit": "Minutes",
            "dimensions": {"StoreId": store_id}
        },
        {
            "name": "PaymentSuccessRate",
            "unit": "Percent",
            "dimensions": {"PaymentMethod": payment_method}
        }
    ]
}
```

### Performance Dashboards

```python
# Create performance dashboard
dashboard_config = {
    "widgets": [
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/StoreIntegration", "AuthenticationSuccessRate"]],
                "view": "timeSeries",
                "title": "Authentication Success Rate"
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/StoreIntegration", "CartOperationTime"]],
                "view": "timeSeries",
                "title": "Cart Operation Performance"
            }
        },
        {
            "type": "metric",
            "properties": {
                "metrics": [["GroceryOptima/StoreIntegration", "OrderFulfillmentTime"]],
                "view": "timeSeries",
                "title": "Order Fulfillment Time"
            }
        },
        {
            "type": "log",
            "properties": {
                "logGroupName": "/aws/groceryoptima/store-integration",
                "title": "Error Logs"
            }
        }
    ]
}
```

## 🔄 Integration Patterns

### With Other Agents

```python
# Integration with Multi-Store Optimization Agent
async def optimized_multi_store_shopping(user_request):
    """Complete optimized multi-store shopping experience"""

    # Step 1: Use Item Parser to understand shopping list
    parsed_items = await item_parser_agent.parse_items(user_request["shopping_list"])

    # Step 2: Use Catalog Matching to find products across stores
    matched_products = await catalog_matching_agent.match_products(parsed_items)

    # Step 3: Use Price & Availability to get current pricing
    pricing_data = await price_availability_agent.get_prices(matched_products)

    # Step 4: Use Multi-Store Optimization to create optimal shopping plan
    optimization_request = {
        "products": matched_products,
        "available_stores": pricing_data["stores"],
        "user_location": user_request["user_location"],
        "constraints": user_request.get("constraints", {}),
        "optimization_objective": "best_value"
    }

    optimized_plan = await multi_store_optimization_agent.optimize_shopping(optimization_request)

    # Step 5: Use Store Integration to execute the plan
    execution_results = []

    for store_plan in optimized_plan["store_assignments"]:
        # Authenticate with store
        await store_integration_agent.authenticate_user_handler({
            "method": "authenticate_user",
            "params": {
                "user_id": user_request["user_id"],
                "store_id": store_plan["store_id"],
                "username": user_request["credentials"][store_plan["store_id"]]["username"],
                "password": user_request["credentials"][store_plan["store_id"]]["password"]
            }
        })

        # Add products to cart
        for product in store_plan["products"]:
            await store_integration_agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_request["user_id"],
                    "store_id": store_plan["store_id"],
                    "product_id": product["product_id"],
                    "product_name": product["name"],
                    "quantity": product["quantity"],
                    "unit_price": product["price"]
                }
            })

        # Checkout
        order_result = await store_integration_agent.checkout_handler({
            "method": "checkout",
            "params": {
                "user_id": user_request["user_id"],
                "store_id": store_plan["store_id"],
                "payment_method": user_request["payment_method"],
                "delivery_method": store_plan["delivery_method"],
                "delivery_address": user_request["delivery_address"]
            }
        })

        execution_results.append({
            "store_id": store_plan["store_id"],
            "order_result": order_result,
            "estimated_cost": store_plan["estimated_cost"],
            "estimated_time": store_plan["estimated_time"]
        })

    return {
        "optimized_plan": optimized_plan,
        "execution_results": execution_results,
        "total_savings": optimized_plan["total_savings"],
        "estimated_total_time": optimized_plan["estimated_total_time"]
    }

# Execute optimized multi-store shopping
results = await optimized_multi_store_shopping(user_request)
```

### Real-Time Order Tracking

```python
# Real-time order tracking with websockets
class OrderTracker:
    def __init__(self, agent):
        self.agent = agent
        self.active_trackers = {}
        self.websocket_connections = {}

    async def start_tracking(self, order_id, user_id, websocket):
        """Start real-time order tracking"""

        # Store websocket connection
        self.websocket_connections[order_id] = websocket

        # Start tracking task
        tracking_task = asyncio.create_task(self.track_order_updates(order_id, user_id))
        self.active_trackers[order_id] = tracking_task

        try:
            # Keep connection alive and handle client messages
            while True:
                message = await websocket.receive_text()
                data = json.loads(message)

                if data.get("action") == "stop_tracking":
                    break
                elif data.get("action") == "refresh_status":
                    await self.send_status_update(order_id, user_id)

        finally:
            # Cleanup
            tracking_task.cancel()
            if order_id in self.active_trackers:
                del self.active_trackers[order_id]
            if order_id in self.websocket_connections:
                del self.websocket_connections[order_id]

    async def track_order_updates(self, order_id, user_id):
        """Track order updates and send to client"""

        last_status = None

        while True:
            try:
                # Get current order status
                current_status = await self.get_current_status(order_id, user_id)

                # Send update if status changed
                if current_status != last_status:
                    await self.send_status_update(order_id, user_id, current_status)
                    last_status = current_status

                    # Stop tracking if order is complete
                    if current_status in ["delivered", "cancelled", "refunded"]:
                        break

                # Wait before next check
                await asyncio.sleep(30)  # Check every 30 seconds

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error tracking order {order_id}: {e}")
                await asyncio.sleep(60)  # Wait longer on error

    async def send_status_update(self, order_id, user_id, status=None):
        """Send status update to client"""

        if order_id not in self.websocket_connections:
            return

        websocket = self.websocket_connections[order_id]

        if not status:
            # Get current status
            status = await self.get_current_status(order_id, user_id)

        update_message = {
            "type": "order_update",
            "order_id": order_id,
            "status": status,
            "timestamp": datetime.utcnow().isoformat(),
            "estimated_delivery": await self.get_estimated_delivery(order_id, user_id)
        }

        await websocket.send_text(json.dumps(update_message))

    async def get_current_status(self, order_id, user_id):
        """Get current order status"""
        # Extract store_id from order_id or maintain mapping
        store_id = self.get_store_id_from_order(order_id)

        status_result = await self.agent.get_order_status_handler({
            "method": "get_order_status",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id
            }
        })

        return status_result["result"]["status"]

# Usage
tracker = OrderTracker(agent)
await tracker.start_tracking(order_id, user_id, websocket)
```

### Batch Processing for Multiple Users

```python
# Batch processing for efficiency
class BatchProcessor:
    def __init__(self, agent):
        self.agent = agent
        self.batch_size = 10
        self.processing_interval = 5  # seconds

    async def process_batch_operations(self, operations):
        """Process multiple operations in batches"""

        # Group operations by store to minimize API calls
        store_groups = {}
        for operation in operations:
            store_id = operation["store_id"]
            if store_id not in store_groups:
                store_groups[store_id] = []
            store_groups[store_id].append(operation)

        # Process each store's operations
        results = []
        for store_id, store_operations in store_groups.items():
            # Group by operation type
            operation_groups = {}
            for operation in store_operations:
                op_type = operation["method"]
                if op_type not in operation_groups:
                    operation_groups[op_type] = []
                operation_groups[op_type].append(operation)

            # Process each operation type
            for op_type, operations in operation_groups.items():
                batch_results = await self.process_operation_batch(store_id, op_type, operations)
                results.extend(batch_results)

        return results

    async def process_operation_batch(self, store_id, operation_type, operations):
        """Process a batch of the same operation type"""

        if operation_type == "add_to_cart":
            return await self.batch_add_to_cart(store_id, operations)
        elif operation_type == "get_cart":
            return await self.batch_get_cart(store_id, operations)
        elif operation_type == "checkout":
            return await self.batch_checkout(store_id, operations)
        else:
            # Process individually for unsupported batch operations
            results = []
            for operation in operations:
                result = await self.agent.handle_message(operation)
                results.append(result)
            return results

    async def batch_add_to_cart(self, store_id, operations):
        """Batch add to cart operations"""
        # Group by user to batch API calls
        user_groups = {}
        for operation in operations:
            user_id = operation["params"]["user_id"]
            if user_id not in user_groups:
                user_groups[user_id] = []
            user_groups[user_id].append(operation)

        results = []
        for user_id, user_operations in user_groups.items():
            # Check session
            session = self.agent._validate_session(user_id, store_id)
            if not session:
                # Handle authentication error for all operations
                for operation in user_operations:
                    results.append({
                        "error": "User not authenticated",
                        "operation": operation
                    })
                continue

            # Get or create cart
            cart = self.agent._get_user_cart(user_id, store_id)

            # Process all operations for this user
            for operation in user_operations:
                params = operation["params"]
                cart_item = cart.add_item(
                    params["product_id"],
                    params["product_name"],
                    params["quantity"],
                    params["unit_price"]
                )

                results.append({
                    "success": True,
                    "cart_item": cart_item.to_dict(),
                    "operation": operation
                })

        return results

# Usage
batch_processor = BatchProcessor(agent)
batch_results = await batch_processor.process_batch_operations(operations_list)
```

## 🤝 Contributing

1. Follow the existing code structure and patterns
2. Add comprehensive tests for new store integrations
3. Implement proper error handling and logging
4. Update documentation for new features
5. Ensure backward compatibility with existing operations
6. Test performance impact of new features

## 📄 License

This component is part of the GroceryOptima system and follows the same license terms.

## 📞 Support

For support and questions:
- Check the troubleshooting guide
- Review the test examples
- Create an issue with detailed reproduction steps
- Contact the GroceryOptima development team

---

*Store Integration Agent v1.0.0 - Seamless integration with retail platforms for unified shopping experience.*
