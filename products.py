"""
products.py
Product catalog: list, search, details, stock updates.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from storage import Storage


@dataclass
class Product:
    product_id: str
    name: str
    price: float
    stock: int


class ProductCatalog:
    PRODUCTS_FILE = "products.json"

    def __init__(self, storage: Storage) -> None:
        self.storage = storage
        self._seed_if_empty()

    def _seed_if_empty(self) -> None:
        products = self.storage.read_json(self.PRODUCTS_FILE, default=[])
        if products:
            return
        seed = [
            {"product_id": "P1001", "name": "USB-C Cable", "price": 9.99, "stock": 30},
            {"product_id": "P1002", "name": "Wireless Mouse", "price": 19.99, "stock": 15},
            {"product_id": "P1003", "name": "Laptop Stand", "price": 24.50, "stock": 10},
            {"product_id": "P1004", "name": "Bluetooth Headphones", "price": 49.90, "stock": 8},
            {"product_id": "P1005", "name": "Notebook (A5)", "price": 2.99, "stock": 50},
        ]
        self.storage.write_json(self.PRODUCTS_FILE, seed)

    def _load_raw(self) -> List[Dict]:
        return self.storage.read_json(self.PRODUCTS_FILE, default=[])

    def _save_raw(self, products: List[Dict]) -> None:
        self.storage.write_json(self.PRODUCTS_FILE, products)

    def list_all(self) -> List[Product]:
        return [Product(**p) for p in self._load_raw()]

    def get(self, product_id: str) -> Optional[Product]:
        product_id = product_id.strip()
        for p in self._load_raw():
            if p["product_id"].lower() == product_id.lower():
                return Product(**p)
        return None

    def search(self, keyword: str) -> List[Product]:
        k = keyword.strip().lower()
        if not k:
            return []
        out = []
        for p in self._load_raw():
            if k in p["name"].lower():
                out.append(Product(**p))
        return out

    def validate_stock(self, product_id: str, qty: int) -> bool:
        prod = self.get(product_id)
        if prod is None:
            raise ValueError("Product not found.")
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0.")
        if qty > prod.stock:
            return False
        return True

    def deduct_stock(self, product_id: str, qty: int) -> None:
        products = self._load_raw()
        for p in products:
            if p["product_id"].lower() == product_id.lower():
                if qty > p["stock"]:
                    raise ValueError("Not enough stock to deduct.")
                p["stock"] -= qty
                self._save_raw(products)
                return
        raise ValueError("Product not found.")

    # Admin helpers (bonus)
    def _next_product_id(self, products: List[Dict]) -> str:
        # Create P#### (max existing + 1). If parsing fails, fallback to random.
        max_n = 1000
        for p in products:
            pid = str(p.get("product_id", ""))
            if pid.upper().startswith("P"):
                tail = pid[1:]
                if tail.isdigit():
                    max_n = max(max_n, int(tail))
        return f"P{max_n + 1}"

    def add_product(self, name: str, price: float, stock: int) -> Product:
        if not name.strip():
            raise ValueError("Name cannot be empty.")
        if price <= 0:
            raise ValueError("Price must be > 0.")
        if stock < 0:
            raise ValueError("Stock cannot be negative.")
        products = self._load_raw()
        pid = self._next_product_id(products)
        prod = {"product_id": pid, "name": name.strip(), "price": float(price), "stock": int(stock)}
        products.append(prod)
        self._save_raw(products)
        return Product(**prod)

    def update_product(
        self,
        product_id: str,
        *,
        name: Optional[str] = None,
        price: Optional[float] = None,
        stock: Optional[int] = None,
    ) -> Product:
        products = self._load_raw()
        for p in products:
            if p["product_id"].lower() == product_id.strip().lower():
                if name is not None:
                    if not name.strip():
                        raise ValueError("Name cannot be empty.")
                    p["name"] = name.strip()
                if price is not None:
                    if price <= 0:
                        raise ValueError("Price must be > 0.")
                    p["price"] = float(price)
                if stock is not None:
                    if stock < 0:
                        raise ValueError("Stock cannot be negative.")
                    p["stock"] = int(stock)
                self._save_raw(products)
                return Product(**p)
        raise ValueError("Product not found.")
