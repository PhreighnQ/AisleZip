"""
Store Integration Agent for GroceryOptima

This module provides the Store Integration Agent that handles real-time integration
with store APIs for cart management, order placement, payment processing, and
order tracking across multiple retail platforms.
"""

import asyncio
import logging
import json
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import aiohttp
from functools import wraps
from collections import defaultdict

# Import MCP Framework
from ..mcp-framework import (
    BaseAgent, AgentConfig, AgentType,
    MCPProtocol, MessageType, ErrorCode
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

__version__ = "1.0.0"
__author__ = "GroceryOptima Team"
__description__ = "Store integration and order management agent"


class OrderStatus(Enum):
    """Order status states"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    READY_FOR_PICKUP = "ready_for_pickup"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    FAILED = "failed"


class PaymentMethod(Enum):
    """Payment method types"""
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    DIGITAL_WALLET = "digital_wallet"
    STORE_CREDIT = "store_credit"
    LOYALTY_POINTS = "loyalty_points"
    CASH = "cash"
    CHECK = "check"


class DeliveryMethod(Enum):
    """Delivery method types"""
    PICKUP = "pickup"
    DELIVERY = "delivery"
    CURBSIDE = "curbside"
    SHIP_TO_HOME = "ship_to_home"


class CartItem:
    """Item in a shopping cart"""

    def __init__(self, product_id: str, product_name: str, quantity: float,
                 unit_price: float, store_id: str):
        self.cart_item_id = str(uuid.uuid4())
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price
        self.store_id = store_id
        self.added_at = datetime.utcnow()
        self.modified_at = datetime.utcnow()
        self.special_instructions: Optional[str] = None
        self.substitutions_allowed: bool = True
        self.coupon_applied: Optional[str] = None

    def get_subtotal(self) -> float:
        """Calculate subtotal for this item"""
        return self.quantity * self.unit_price

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "cart_item_id": self.cart_item_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "store_id": self.store_id,
            "added_at": self.added_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "subtotal": self.get_subtotal(),
            "special_instructions": self.special_instructions,
            "substitutions_allowed": self.substitutions_allowed,
            "coupon_applied": self.coupon_applied
        }


class ShoppingCart:
    """Shopping cart for a specific store"""

    def __init__(self, store_id: str, user_id: str):
        self.cart_id = str(uuid.uuid4())
        self.store_id = store_id
        self.user_id = user_id
        self.items: List[CartItem] = []
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.coupon_codes: List[str] = []
        self.delivery_fee: float = 0.0
        self.tax_amount: float = 0.0
        self.discount_amount: float = 0.0
        self.special_instructions: Optional[str] = None

    def add_item(self, product_id: str, product_name: str, quantity: float,
                unit_price: float) -> CartItem:
        """Add item to cart"""
        # Check if item already exists
        for item in self.items:
            if item.product_id == product_id:
                item.quantity += quantity
                item.modified_at = datetime.utcnow()
                self.updated_at = datetime.utcnow()
                return item

        # Create new item
        item = CartItem(product_id, product_name, quantity, unit_price, self.store_id)
        self.items.append(item)
        self.updated_at = datetime.utcnow()
        return item

    def remove_item(self, cart_item_id: str) -> bool:
        """Remove item from cart"""
        for i, item in enumerate(self.items):
            if item.cart_item_id == cart_item_id:
                self.items.pop(i)
                self.updated_at = datetime.utcnow()
                return True
        return False

    def update_quantity(self, cart_item_id: str, quantity: float) -> bool:
        """Update item quantity"""
        for item in self.items:
            if item.cart_item_id == cart_item_id:
                item.quantity = quantity
                item.modified_at = datetime.utcnow()
                self.updated_at = datetime.utcnow()
                return True
        return False

    def get_subtotal(self) -> float:
        """Calculate cart subtotal"""
        return sum(item.get_subtotal() for item in self.items)

    def get_total(self) -> float:
        """Calculate cart total"""
        subtotal = self.get_subtotal()
        return subtotal + self.delivery_fee + self.tax_amount - self.discount_amount

    def get_item_count(self) -> int:
        """Get total item count"""
        return len(self.items)

    def clear(self):
        """Clear all items from cart"""
        self.items.clear()
        self.coupon_codes.clear()
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "cart_id": self.cart_id,
            "store_id": self.store_id,
            "user_id": self.user_id,
            "items": [item.to_dict() for item in self.items],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "coupon_codes": self.coupon_codes,
            "delivery_fee": self.delivery_fee,
            "tax_amount": self.tax_amount,
            "discount_amount": self.discount_amount,
            "special_instructions": self.special_instructions,
            "subtotal": self.get_subtotal(),
            "total": self.get_total(),
            "item_count": self.get_item_count()
        }


@dataclass
class UserSession:
    """User session for store authentication"""
    session_id: str
    user_id: str
    store_id: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    expires_at: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None

    def is_expired(self) -> bool:
        """Check if session is expired"""
        if not self.expires_at:
            return False
        return datetime.utcnow() > self.expires_at

    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity = datetime.utcnow()


@dataclass
class PaymentInfo:
    """Payment information"""
    payment_method: PaymentMethod
    card_last_four: Optional[str] = None
    card_brand: Optional[str] = None
    wallet_type: Optional[str] = None
    billing_address: Optional[Dict[str, str]] = None
    save_for_future: bool = False
    loyalty_points_used: int = 0
    store_credit_used: float = 0.0


@dataclass
class DeliveryInfo:
    """Delivery information"""
    delivery_method: DeliveryMethod
    delivery_address: Optional[Dict[str, str]] = None
    pickup_location: Optional[str] = None
    scheduled_time: Optional[str] = None  # ISO 8601 format
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    special_instructions: Optional[str] = None


@dataclass
class Order:
    """Complete order information"""
    order_id: str
    user_id: str
    store_id: str
    cart: ShoppingCart
    payment_info: PaymentInfo
    delivery_info: DeliveryInfo
    order_status: OrderStatus = OrderStatus.PENDING
    order_total: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    estimated_delivery_time: Optional[str] = None
    actual_delivery_time: Optional[str] = None
    tracking_number: Optional[str] = None
    receipt_url: Optional[str] = None
    loyalty_points_earned: int = 0
    refund_amount: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "order_id": self.order_id,
            "user_id": self.user_id,
            "store_id": self.store_id,
            "cart": self.cart.to_dict(),
            "payment_info": {
                "payment_method": self.payment_info.payment_method.value,
                "card_last_four": self.payment_info.card_last_four,
                "card_brand": self.payment_info.card_brand,
                "wallet_type": self.payment_info.wallet_type,
                "loyalty_points_used": self.payment_info.loyalty_points_used,
                "store_credit_used": self.payment_info.store_credit_used
            },
            "delivery_info": {
                "delivery_method": self.delivery_info.delivery_method.value,
                "delivery_address": self.delivery_info.delivery_address,
                "pickup_location": self.delivery_info.pickup_location,
                "scheduled_time": self.delivery_info.scheduled_time,
                "contact_name": self.delivery_info.contact_name,
                "contact_phone": self.delivery_info.contact_phone,
                "special_instructions": self.delivery_info.special_instructions
            },
            "order_status": self.order_status.value,
            "order_total": self.order_total,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "estimated_delivery_time": self.estimated_delivery_time,
            "actual_delivery_time": self.actual_delivery_time,
            "tracking_number": self.tracking_number,
            "receipt_url": self.receipt_url,
            "loyalty_points_earned": self.loyalty_points_earned,
            "refund_amount": self.refund_amount
        }


class StoreAPIClient:
    """Generic store API client"""

    def __init__(self, store_id: str, base_url: str, api_key: Optional[str] = None):
        self.store_id = store_id
        self.base_url = base_url
        self.api_key = api_key
        self.session: Optional[aiohttp.ClientSession] = None
        self.logger = logging.getLogger(f"StoreAPIClient.{store_id}")

    async def initialize(self):
        """Initialize the API client"""
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30),
                headers=self._get_default_headers()
            )

    async def close(self):
        """Close the API client"""
        if self.session:
            await self.session.close()
            self.session = None

    def _get_default_headers(self) -> Dict[str, str]:
        """Get default headers for API requests"""
        headers = {
            'User-Agent': f'GroceryOptima-StoreAgent/1.0 ({self.store_id})',
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }

        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'

        return headers

    async def authenticate(self, username: str, password: str) -> Optional[UserSession]:
        """Authenticate user with store"""
        # Implementation depends on store's authentication API
        raise NotImplementedError("Subclasses must implement authenticate")

    async def get_cart(self, session: UserSession) -> Optional[ShoppingCart]:
        """Get user's shopping cart"""
        raise NotImplementedError("Subclasses must implement get_cart")

    async def add_to_cart(self, session: UserSession, product_id: str,
                         quantity: float) -> bool:
        """Add item to cart"""
        raise NotImplementedError("Subclasses must implement add_to_cart")

    async def update_cart_item(self, session: UserSession, cart_item_id: str,
                              quantity: float) -> bool:
        """Update cart item quantity"""
        raise NotImplementedError("Subclasses must implement update_cart_item")

    async def remove_from_cart(self, session: UserSession, cart_item_id: str) -> bool:
        """Remove item from cart"""
        raise NotImplementedError("Subclasses must implement remove_from_cart")

    async def checkout(self, session: UserSession, cart: ShoppingCart,
                      payment_info: PaymentInfo, delivery_info: DeliveryInfo) -> Optional[Order]:
        """Checkout and place order"""
        raise NotImplementedError("Subclasses must implement checkout")

    async def get_order_status(self, session: UserSession, order_id: str) -> Optional[OrderStatus]:
        """Get order status"""
        raise NotImplementedError("Subclasses must implement get_order_status")

    async def cancel_order(self, session: UserSession, order_id: str) -> bool:
        """Cancel order"""
        raise NotImplementedError("Subclasses must implement cancel_order")

    async def get_order_history(self, session: UserSession, limit: int = 10) -> List[Order]:
        """Get order history"""
        raise NotImplementedError("Subclasses must implement get_order_history")


class WalmartAPIClient(StoreAPIClient):
    """Walmart API client"""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__("walmart", "https://api.walmart.com", api_key)

    async def authenticate(self, username: str, password: str) -> Optional[UserSession]:
        """Authenticate with Walmart"""
        auth_data = {
            "username": username,
            "password": password,
            "grant_type": "password"
        }

        try:
            async with self.session.post(f"{self.base_url}/auth/token", json=auth_data) as response:
                if response.status == 200:
                    data = await response.json()
                    return UserSession(
                        session_id=str(uuid.uuid4()),
                        user_id=username,
                        store_id="walmart",
                        access_token=data.get("access_token"),
                        refresh_token=data.get("refresh_token"),
                        expires_at=datetime.utcnow() + timedelta(seconds=data.get("expires_in", 3600))
                    )
        except Exception as e:
            self.logger.error(f"Walmart authentication failed: {e}")

        return None

    async def get_cart(self, session: UserSession) -> Optional[ShoppingCart]:
        """Get Walmart cart"""
        headers = self._get_default_headers()
        headers['Authorization'] = f'Bearer {session.access_token}'

        try:
            async with self.session.get(f"{self.base_url}/cart", headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    cart = ShoppingCart("walmart", session.user_id)

                    for item_data in data.get("items", []):
                        cart_item = CartItem(
                            item_data["product_id"],
                            item_data["product_name"],
                            item_data["quantity"],
                            item_data["unit_price"],
                            "walmart"
                        )
                        cart.items.append(cart_item)

                    return cart
        except Exception as e:
            self.logger.error(f"Get Walmart cart failed: {e}")

        return None

    async def add_to_cart(self, session: UserSession, product_id: str, quantity: float) -> bool:
        """Add item to Walmart cart"""
        headers = self._get_default_headers()
        headers['Authorization'] = f'Bearer {session.access_token}'

        cart_data = {
            "product_id": product_id,
            "quantity": quantity
        }

        try:
            async with self.session.post(f"{self.base_url}/cart/items", headers=headers, json=cart_data) as response:
                return response.status == 201
        except Exception as e:
            self.logger.error(f"Add to Walmart cart failed: {e}")
            return False

    async def checkout(self, session: UserSession, cart: ShoppingCart,
                      payment_info: PaymentInfo, delivery_info: DeliveryInfo) -> Optional[Order]:
        """Walmart checkout"""
        headers = self._get_default_headers()
        headers['Authorization'] = f'Bearer {session.access_token}'

        order_data = {
            "cart_id": cart.cart_id,
            "payment_method": payment_info.payment_method.value,
            "delivery_method": delivery_info.delivery_method.value,
            "delivery_address": delivery_info.delivery_address,
            "scheduled_time": delivery_info.scheduled_time
        }

        try:
            async with self.session.post(f"{self.base_url}/orders", headers=headers, json=order_data) as response:
                if response.status == 201:
                    data = await response.json()
                    order = Order(
                        order_id=data["order_id"],
                        user_id=session.user_id,
                        store_id="walmart",
                        cart=cart,
                        payment_info=payment_info,
                        delivery_info=delivery_info,
                        order_total=cart.get_total(),
                        estimated_delivery_time=data.get("estimated_delivery")
                    )
                    return order
        except Exception as e:
            self.logger.error(f"Walmart checkout failed: {e}")

        return None


class MockStoreAPIClient(StoreAPIClient):
    """Mock store API client for testing"""

    def __init__(self, store_id: str):
        super().__init__(store_id, f"mock://{store_id}", None)
        self.carts: Dict[str, ShoppingCart] = {}
        self.orders: Dict[str, Order] = {}
        self.sessions: Dict[str, UserSession] = {}

    async def authenticate(self, username: str, password: str) -> Optional[UserSession]:
        """Mock authentication"""
        await asyncio.sleep(0.1)  # Simulate network delay

        session = UserSession(
            session_id=str(uuid.uuid4()),
            user_id=username,
            store_id=self.store_id,
            access_token=f"mock_token_{username}",
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )

        self.sessions[session.session_id] = session
        return session

    async def get_cart(self, session: UserSession) -> Optional[ShoppingCart]:
        """Get mock cart"""
        await asyncio.sleep(0.05)

        cart_key = f"{session.user_id}_{self.store_id}"
        if cart_key not in self.carts:
            # Create empty cart
            self.carts[cart_key] = ShoppingCart(self.store_id, session.user_id)

        return self.carts[cart_key]

    async def add_to_cart(self, session: UserSession, product_id: str, quantity: float) -> bool:
        """Add item to mock cart"""
        await asyncio.sleep(0.05)

        cart = await self.get_cart(session)
        if cart:
            # Mock product data
            product_name = f"Product {product_id}"
            unit_price = float(product_id.replace("product_", "")) if "product_" in product_id else 5.99

            cart.add_item(product_id, product_name, quantity, unit_price)
            return True

        return False

    async def checkout(self, session: UserSession, cart: ShoppingCart,
                      payment_info: PaymentInfo, delivery_info: DeliveryInfo) -> Optional[Order]:
        """Mock checkout"""
        await asyncio.sleep(0.1)

        order = Order(
            order_id=f"order_{int(time.time())}_{self.store_id}",
            user_id=session.user_id,
            store_id=self.store_id,
            cart=cart,
            payment_info=payment_info,
            delivery_info=delivery_info,
            order_total=cart.get_total(),
            estimated_delivery_time=(datetime.utcnow() + timedelta(hours=2)).isoformat()
        )

        self.orders[order.order_id] = order
        return order

    async def get_order_status(self, session: UserSession, order_id: str) -> Optional[OrderStatus]:
        """Get mock order status"""
        await asyncio.sleep(0.05)

        if order_id in self.orders:
            return OrderStatus.CONFIRMED  # Mock status
        return None


class StoreIntegrationAgent(BaseAgent):
    """
    Store Integration Agent for cart management and order placement

    Features:
    - Multi-store authentication and session management
    - Shopping cart management across different retailers
    - Real-time order placement and status tracking
    - Payment processing and loyalty program integration
    - Order history and receipt management
    - Order modifications and cancellations
    - Multi-store basket coordination
    """

    def __init__(self):
        config = AgentConfig(
            name="store-integration-agent",
            type=AgentType.STORE_INTEGRATION,
            capabilities=[
                "cart_management", "order_placement", "payment_processing",
                "session_management", "order_tracking", "multi_store_coordination",
                "loyalty_integration", "receipt_management", "order_modification"
            ],
            version="1.0.0",
            description="Store integration and order management agent"
        )

        super().__init__(config)

        # Store API clients
        self.store_clients: Dict[str, StoreAPIClient] = {}

        # Session and cart management
        self.user_sessions: Dict[str, Dict[str, UserSession]] = defaultdict(dict)  # user_id -> store_id -> session
        self.user_carts: Dict[str, Dict[str, ShoppingCart]] = defaultdict(dict)     # user_id -> store_id -> cart
        self.active_orders: Dict[str, Order] = {}                                   # order_id -> order

        # Register message handlers
        self._register_integration_handlers()

        logger.info(f"Store Integration Agent {self.config.name} initialized")

    def _register_integration_handlers(self):
        """Register message handlers for store integration operations"""
        self.register_handler("authenticate_user", self.authenticate_user_handler)
        self.register_handler("get_cart", self.get_cart_handler)
        self.register_handler("add_to_cart", self.add_to_cart_handler)
        self.register_handler("update_cart_item", self.update_cart_item_handler)
        self.register_handler("remove_from_cart", self.remove_from_cart_handler)
        self.register_handler("clear_cart", self.clear_cart_handler)
        self.register_handler("checkout", self.checkout_handler)
        self.register_handler("get_order_status", self.get_order_status_handler)
        self.register_handler("cancel_order", self.cancel_order_handler)
        self.register_handler("get_order_history", self.get_order_history_handler)
        self.register_handler("get_receipt", self.get_receipt_handler)
        self.register_handler("modify_order", self.modify_order_handler)

    async def initialize(self):
        """Initialize the agent and store clients"""
        await super().initialize()

        # Initialize store clients based on configuration
        await self._initialize_store_clients()

        logger.info("Store Integration Agent fully initialized")

    async def _initialize_store_clients(self):
        """Initialize API clients for different stores"""
        # Initialize mock clients for testing
        mock_stores = ["walmart", "target", "safeway", "whole_foods", "costco"]

        for store_id in mock_stores:
            self.store_clients[store_id] = MockStoreAPIClient(store_id)
            await self.store_clients[store_id].initialize()

        logger.info(f"Initialized {len(self.store_clients)} store API clients")

    def _get_user_session(self, user_id: str, store_id: str) -> Optional[UserSession]:
        """Get user session for a specific store"""
        return self.user_sessions[user_id].get(store_id)

    def _set_user_session(self, user_id: str, store_id: str, session: UserSession):
        """Set user session for a specific store"""
        self.user_sessions[user_id][store_id] = session

    def _get_user_cart(self, user_id: str, store_id: str) -> ShoppingCart:
        """Get or create user cart for a specific store"""
        if store_id not in self.user_carts[user_id]:
            self.user_carts[user_id][store_id] = ShoppingCart(store_id, user_id)

        return self.user_carts[user_id][store_id]

    def _validate_session(self, user_id: str, store_id: str) -> Optional[UserSession]:
        """Validate user session and refresh if needed"""
        session = self._get_user_session(user_id, store_id)

        if not session:
            return None

        if session.is_expired():
            # In a real implementation, you would refresh the token
            logger.warning(f"Session expired for user {user_id} at {store_id}")
            return None

        session.update_activity()
        return session

    # Message handlers

    async def authenticate_user_handler(self, message) -> Dict[str, Any]:
        """Handle user authentication requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            username = message.params.get("username", "")
            password = message.params.get("password", "")

            if not all([user_id, store_id, username, password]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: user_id, store_id, username, password",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            if store_id not in self.store_clients:
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message=f"Store '{store_id}' not supported",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Authenticate with store
            client = self.store_clients[store_id]
            session = await client.authenticate(username, password)

            if session:
                # Store session
                self._set_user_session(user_id, store_id, session)

                return {
                    "authenticated": True,
                    "session_id": session.session_id,
                    "user_id": user_id,
                    "store_id": store_id,
                    "expires_at": session.expires_at.isoformat() if session.expires_at else None
                }
            else:
                return {
                    "authenticated": False,
                    "error": "Authentication failed",
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in authenticate_user_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_cart_handler(self, message) -> Dict[str, Any]:
        """Handle get cart requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")

            if not all([user_id, store_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: user_id, store_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Get local cart (for now, we'll use local cart management)
            cart = self._get_user_cart(user_id, store_id)

            return {
                "cart": cart.to_dict(),
                "user_id": user_id,
                "store_id": store_id
            }

        except Exception as e:
            logger.error(f"Error in get_cart_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def add_to_cart_handler(self, message) -> Dict[str, Any]:
        """Handle add to cart requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            product_id = message.params.get("product_id", "")
            product_name = message.params.get("product_name", "")
            quantity = message.params.get("quantity", 1.0)
            unit_price = message.params.get("unit_price", 0.0)

            if not all([user_id, store_id, product_id, product_name]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Add to local cart
            cart = self._get_user_cart(user_id, store_id)
            cart_item = cart.add_item(product_id, product_name, quantity, unit_price)

            return {
                "success": True,
                "cart_item": cart_item.to_dict(),
                "cart_summary": {
                    "item_count": cart.get_item_count(),
                    "subtotal": cart.get_subtotal(),
                    "total": cart.get_total()
                },
                "user_id": user_id,
                "store_id": store_id
            }

        except Exception as e:
            logger.error(f"Error in add_to_cart_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def update_cart_item_handler(self, message) -> Dict[str, Any]:
        """Handle update cart item requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            cart_item_id = message.params.get("cart_item_id", "")
            quantity = message.params.get("quantity", 0.0)

            if not all([user_id, store_id, cart_item_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get cart and update item
            cart = self._get_user_cart(user_id, store_id)
            success = cart.update_quantity(cart_item_id, quantity)

            if success:
                return {
                    "success": True,
                    "cart_summary": {
                        "item_count": cart.get_item_count(),
                        "subtotal": cart.get_subtotal(),
                        "total": cart.get_total()
                    },
                    "user_id": user_id,
                    "store_id": store_id
                }
            else:
                return {
                    "success": False,
                    "error": "Cart item not found",
                    "cart_item_id": cart_item_id,
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in update_cart_item_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def remove_from_cart_handler(self, message) -> Dict[str, Any]:
        """Handle remove from cart requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            cart_item_id = message.params.get("cart_item_id", "")

            if not all([user_id, store_id, cart_item_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Get cart and remove item
            cart = self._get_user_cart(user_id, store_id)
            success = cart.remove_item(cart_item_id)

            if success:
                return {
                    "success": True,
                    "cart_summary": {
                        "item_count": cart.get_item_count(),
                        "subtotal": cart.get_subtotal(),
                        "total": cart.get_total()
                    },
                    "user_id": user_id,
                    "store_id": store_id
                }
            else:
                return {
                    "success": False,
                    "error": "Cart item not found",
                    "cart_item_id": cart_item_id,
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in remove_from_cart_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def clear_cart_handler(self, message) -> Dict[str, Any]:
        """Handle clear cart requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")

            if not all([user_id, store_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: user_id, store_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Clear cart
            cart = self._get_user_cart(user_id, store_id)
            cart.clear()

            return {
                "success": True,
                "cart_summary": {
                    "item_count": 0,
                    "subtotal": 0.0,
                    "total": 0.0
                },
                "user_id": user_id,
                "store_id": store_id
            }

        except Exception as e:
            logger.error(f"Error in clear_cart_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def checkout_handler(self, message) -> Dict[str, Any]:
        """Handle checkout requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            payment_method = message.params.get("payment_method", "")
            delivery_method = message.params.get("delivery_method", "")
            delivery_address = message.params.get("delivery_address", {})

            if not all([user_id, store_id, payment_method, delivery_method]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Get cart
            cart = self._get_user_cart(user_id, store_id)
            if not cart.items:
                return {
                    "error": "Cart is empty",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Create payment and delivery info
            payment_info = PaymentInfo(
                payment_method=PaymentMethod(payment_method),
                billing_address=delivery_address
            )

            delivery_info = DeliveryInfo(
                delivery_method=DeliveryMethod(delivery_method),
                delivery_address=delivery_address if delivery_method == "delivery" else None,
                contact_name=message.params.get("contact_name"),
                contact_phone=message.params.get("contact_phone")
            )

            # Process checkout with store API
            if store_id in self.store_clients:
                client = self.store_clients[store_id]
                order = await client.checkout(session, cart, payment_info, delivery_info)

                if order:
                    # Store order
                    self.active_orders[order.order_id] = order

                    # Clear cart after successful order
                    cart.clear()

                    return {
                        "success": True,
                        "order": order.to_dict(),
                        "user_id": user_id,
                        "store_id": store_id
                    }
                else:
                    return {
                        "success": False,
                        "error": "Checkout failed",
                        "user_id": user_id,
                        "store_id": store_id
                    }
            else:
                return {
                    "success": False,
                    "error": f"Store '{store_id}' not supported",
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in checkout_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_order_status_handler(self, message) -> Dict[str, Any]:
        """Handle get order status requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            order_id = message.params.get("order_id", "")

            if not all([user_id, store_id, order_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Get order status from store API
            if store_id in self.store_clients:
                client = self.store_clients[store_id]
                status = await client.get_order_status(session, order_id)

                if status:
                    return {
                        "order_id": order_id,
                        "status": status.value,
                        "user_id": user_id,
                        "store_id": store_id
                    }
                else:
                    return {
                        "error": "Order not found",
                        "order_id": order_id,
                        "user_id": user_id,
                        "store_id": store_id
                    }
            else:
                return {
                    "error": f"Store '{store_id}' not supported",
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in get_order_status_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def cancel_order_handler(self, message) -> Dict[str, Any]:
        """Handle cancel order requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            order_id = message.params.get("order_id", "")

            if not all([user_id, store_id, order_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Cancel order via store API
            if store_id in self.store_clients:
                client = self.store_clients[store_id]
                success = await client.cancel_order(session, order_id)

                if success:
                    # Update local order status if we have it
                    if order_id in self.active_orders:
                        self.active_orders[order_id].order_status = OrderStatus.CANCELLED

                    return {
                        "success": True,
                        "order_id": order_id,
                        "status": "cancelled",
                        "user_id": user_id,
                        "store_id": store_id
                    }
                else:
                    return {
                        "success": False,
                        "error": "Cancellation failed",
                        "order_id": order_id,
                        "user_id": user_id,
                        "store_id": store_id
                    }
            else:
                return {
                    "success": False,
                    "error": f"Store '{store_id}' not supported",
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in cancel_order_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_order_history_handler(self, message) -> Dict[str, Any]:
        """Handle get order history requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            limit = message.params.get("limit", 10)

            if not all([user_id, store_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters: user_id, store_id",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Get order history from store API
            if store_id in self.store_clients:
                client = self.store_clients[store_id]
                orders = await client.get_order_history(session, limit)

                return {
                    "orders": [order.to_dict() for order in orders],
                    "total_orders": len(orders),
                    "user_id": user_id,
                    "store_id": store_id
                }
            else:
                return {
                    "error": f"Store '{store_id}' not supported",
                    "user_id": user_id,
                    "store_id": store_id
                }

        except Exception as e:
            logger.error(f"Error in get_order_history_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def get_receipt_handler(self, message) -> Dict[str, Any]:
        """Handle get receipt requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            order_id = message.params.get("order_id", "")

            if not all([user_id, store_id, order_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Check local orders first
            if order_id in self.active_orders:
                order = self.active_orders[order_id]
                return {
                    "receipt": order.to_dict(),
                    "user_id": user_id,
                    "store_id": store_id,
                    "order_id": order_id
                }

            return {
                "error": "Receipt not found",
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id
            }

        except Exception as e:
            logger.error(f"Error in get_receipt_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def modify_order_handler(self, message) -> Dict[str, Any]:
        """Handle order modification requests"""
        try:
            user_id = message.params.get("user_id", "")
            store_id = message.params.get("store_id", "")
            order_id = message.params.get("order_id", "")
            modifications = message.params.get("modifications", {})

            if not all([user_id, store_id, order_id]):
                return MCPProtocol.create_error(
                    request_id=message.id,
                    error_code=ErrorCode.INVALID_PARAMS,
                    message="Missing required parameters",
                    source_agent=self.name,
                    target_agent=message.source_agent,
                    correlation_id=message.correlation_id
                ).error

            # Validate session
            session = self._validate_session(user_id, store_id)
            if not session:
                return {
                    "error": "User not authenticated",
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Check if order exists and can be modified
            if order_id not in self.active_orders:
                return {
                    "error": "Order not found",
                    "order_id": order_id,
                    "user_id": user_id,
                    "store_id": store_id
                }

            order = self.active_orders[order_id]

            # Check if order can be modified (not delivered, etc.)
            if order.order_status in [OrderStatus.DELIVERED, OrderStatus.CANCELLED]:
                return {
                    "success": False,
                    "error": f"Order cannot be modified (status: {order.order_status.value})",
                    "order_id": order_id,
                    "user_id": user_id,
                    "store_id": store_id
                }

            # Apply modifications (simplified implementation)
            if "delivery_time" in modifications:
                order.estimated_delivery_time = modifications["delivery_time"]

            if "special_instructions" in modifications:
                if order.delivery_info:
                    order.delivery_info.special_instructions = modifications["special_instructions"]

            order.updated_at = datetime.utcnow()

            return {
                "success": True,
                "order": order.to_dict(),
                "modifications_applied": list(modifications.keys()),
                "user_id": user_id,
                "store_id": store_id,
                "order_id": order_id
            }

        except Exception as e:
            logger.error(f"Error in modify_order_handler: {e}")
            return MCPProtocol.create_error(
                request_id=message.id,
                error_code=ErrorCode.INTERNAL_ERROR,
                message=str(e),
                source_agent=self.name,
                target_agent=message.source_agent,
                correlation_id=message.correlation_id
            ).error

    async def shutdown(self):
        """Shutdown the agent and close store clients"""
        logger.info(f"Shutting down Store Integration Agent {self.config.name}")

        # Close all store clients
        for client in self.store_clients.values():
            try:
                await client.close()
            except Exception as e:
                logger.error(f"Error closing store client: {e}")

        await super().shutdown()


# Example usage and testing functions
async def demo_store_integration_agent():
    """Demonstrate Store Integration Agent capabilities"""
    print("=== Store Integration Agent Comprehensive Demo ===")

    agent = StoreIntegrationAgent()
    await agent.initialize()

    try:
        user_id = "demo_user"
        store_id = "walmart"

        # Demo 1: User Authentication
        print("\n--- Demo 1: User Authentication ---")
        auth_result = await agent.authenticate_user_handler({
            "method": "authenticate_user",
            "params": {
                "user_id": user_id,
                "store_id": store_id,
                "username": "demo_user",
                "password": "demo_pass"
            }
        })

        print(f"Authentication result: {auth_result}")

        if auth_result.get("authenticated"):
            session_id = auth_result["session_id"]

            # Demo 2: Cart Management
            print("\n--- Demo 2: Cart Management ---")

            # Add items to cart
            cart_result = await agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "product_id": "product_001",
                    "product_name": "Whole Milk",
                    "quantity": 2.0,
                    "unit_price": 3.99
                }
            })

            print(f"Add to cart result: {cart_result}")

            # Add another item
            await agent.add_to_cart_handler({
                "method": "add_to_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "product_id": "product_002",
                    "product_name": "White Bread",
                    "quantity": 1.0,
                    "unit_price": 2.49
                }
            })

            # Get cart
            get_cart_result = await agent.get_cart_handler({
                "method": "get_cart",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id
                }
            })

            print(f"Cart contents: {get_cart_result}")

            # Demo 3: Checkout Process
            print("\n--- Demo 3: Checkout Process ---")

            checkout_result = await agent.checkout_handler({
                "method": "checkout",
                "params": {
                    "user_id": user_id,
                    "store_id": store_id,
                    "payment_method": "credit_card",
                    "delivery_method": "delivery",
                    "delivery_address": {
                        "street": "123 Main St",
                        "city": "Anytown",
                        "state": "NY",
                        "zip": "12345"
                    },
                    "contact_name": "John Doe",
                    "contact_phone": "555-0123"
                }
            })

            print(f"Checkout result: {checkout_result}")

            if checkout_result.get("success"):
                order_id = checkout_result["order"]["order_id"]

                # Demo 4: Order Status Tracking
                print("\n--- Demo 4: Order Status Tracking ---")

                status_result = await agent.get_order_status_handler({
                    "method": "get_order_status",
                    "params": {
                        "user_id": user_id,
                        "store_id": store_id,
                        "order_id": order_id
                    }
                })

                print(f"Order status: {status_result}")

                # Demo 5: Get Receipt
                print("\n--- Demo 5: Get Receipt ---")

                receipt_result = await agent.get_receipt_handler({
                    "method": "get_receipt",
                    "params": {
                        "user_id": user_id,
                        "store_id": store_id,
                        "order_id": order_id
                    }
                })

                print(f"Receipt: {receipt_result}")

    finally:
        await agent.shutdown()

    print("
=== Demo Complete ===")


if __name__ == "__main__":
    # Run the comprehensive demo
    asyncio.run(demo_store_integration_agent())
