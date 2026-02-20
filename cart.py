"""
cart.py
Per-user cart, persisted in carts.json (username -> {product_id: qty}).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from storage import Storage
from products import ProductCatalog, Product


class CartManager:
    CARTS_FILE = "carts.json"

    def __init__(self, storage: Storage, catalog: ProductCatalog) -> None:
        self.storage = storage
        self.catalog = catalog

    def _load_raw(self) -> Dict[str, Dict[str, int]]:
        return self.storage.read_json(self.CARTS_FILE, default={})

    def _save_raw(self, carts: Dict[str, Dict[str, int]]) -> None:
        self.storage.write_json(self.CARTS_FILE, carts)

    def get_cart(self, username: str) -> Dict[str, int]:
        carts = self._load_raw()
        return dict(carts.get(username, {}))

    def set_cart(self, username: str, cart: Dict[str, int]) -> None:
        carts = self._load_raw()
        carts[username] = cart
        self._save_raw(carts)

    def add_item(self, username: str, product_id: str, qty: int) -> None:
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0.")
        product = self.catalog.get(product_id)
        if product is None:
            raise ValueError("Product not found.")

        cart = self.get_cart(username)
        current = int(cart.get(product.product_id, 0))
        desired = current + qty

        # stock validation against current stock
        if desired > product.stock:
            raise ValueError(f"Not enough stock. Available: {product.stock}, in cart: {current}.")

        cart[product.product_id] = desired
        self.set_cart(username, cart)

    def remove_item(self, username: str, product_id: str, qty: int | None = None) -> None:
        cart = self.get_cart(username)
        # normalize product_id key (case insensitive)
        key = None
        for pid in cart.keys():
            if pid.lower() == product_id.strip().lower():
                key = pid
                break
        if key is None:
            raise ValueError("Item not found in cart.")

        if qty is None:
            # remove completely
            del cart[key]
        else:
            if qty <= 0:
                raise ValueError("Quantity must be greater than 0.")
            new_qty = cart[key] - qty
            if new_qty > 0:
                cart[key] = new_qty
            else:
                del cart[key]
        self.set_cart(username, cart)

    def clear(self, username: str) -> None:
        carts = self._load_raw()
        carts[username] = {}
        self._save_raw(carts)

    def cart_items_detailed(self, username: str) -> List[Tuple[Product, int, float]]:
        """
        Returns list of tuples: (Product, qty, subtotal)
        Skips products that no longer exist.
        """
        cart = self.get_cart(username)
        out = []
        for pid, qty in cart.items():
            prod = self.catalog.get(pid)
            if prod is None:
                continue
            subtotal = float(prod.price) * int(qty)
            out.append((prod, int(qty), subtotal))
        return out

    def cart_total(self, username: str) -> float:
        return round(sum(sub for _, _, sub in self.cart_items_detailed(username)), 2)
