"""
orders.py
Checkout + order history.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional

from storage import Storage
from products import ProductCatalog
from cart import CartManager


@dataclass
class OrderItem:
    product_id: str
    name: str
    qty: int
    unit_price: float


@dataclass
class Order:
    order_id: str
    username: str
    items: List[OrderItem]
    total: float
    timestamp: str


class OrderManager:
    ORDERS_FILE = "orders.json"

    def __init__(self, storage: Storage, catalog: ProductCatalog, carts: CartManager) -> None:
        self.storage = storage
        self.catalog = catalog
        self.carts = carts

    def _load_raw(self) -> List[Dict]:
        return self.storage.read_json(self.ORDERS_FILE, default=[])

    def _save_raw(self, orders: List[Dict]) -> None:
        self.storage.write_json(self.ORDERS_FILE, orders)

    def _next_order_id(self, orders: List[Dict]) -> str:
        max_n = 0
        for o in orders:
            oid = str(o.get("order_id", ""))
            if oid.upper().startswith("O"):
                tail = oid[1:]
                if tail.isdigit():
                    max_n = max(max_n, int(tail))
        return f"O{max_n + 1:04d}"

    def checkout(self, username: str) -> Order:
        cart = self.carts.get_cart(username)
        if not cart:
            raise ValueError("Your cart is empty.")

        # 1) Re-validate stock for all items
        detailed = []
        for pid, qty in cart.items():
            prod = self.catalog.get(pid)
            if prod is None:
                raise ValueError(f"Product {pid} no longer exists.")
            if qty <= 0:
                raise ValueError("Invalid quantity in cart.")
            if qty > prod.stock:
                raise ValueError(f"Not enough stock for {prod.name}. Available: {prod.stock}, requested: {qty}.")
            detailed.append((prod, qty))

        # 2) Deduct stock
        for prod, qty in detailed:
            self.catalog.deduct_stock(prod.product_id, qty)

        # 3) Generate order summary
        orders = self._load_raw()
        order_id = self._next_order_id(orders)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        items = []
        total = 0.0
        for prod, qty in detailed:
            items.append(
                {
                    "product_id": prod.product_id,
                    "name": prod.name,
                    "qty": int(qty),
                    "unit_price": float(prod.price),
                }
            )
            total += float(prod.price) * int(qty)
        total = round(total, 2)

        record = {
            "order_id": order_id,
            "username": username,
            "items": items,
            "total": total,
            "timestamp": timestamp,
        }
        orders.append(record)
        self._save_raw(orders)

        # 4) Clear cart
        self.carts.clear(username)

        # return Order object
        order_items = [OrderItem(**it) for it in items]
        return Order(order_id=order_id, username=username, items=order_items, total=total, timestamp=timestamp)

    def history_for_user(self, username: str) -> List[Order]:
        orders = self._load_raw()
        out = []
        for o in orders:
            if str(o.get("username", "")).lower() == username.lower():
                items = [OrderItem(**it) for it in o.get("items", [])]
                out.append(
                    Order(
                        order_id=o.get("order_id", ""),
                        username=o.get("username", ""),
                        items=items,
                        total=float(o.get("total", 0.0)),
                        timestamp=o.get("timestamp", ""),
                    )
                )
        return out
