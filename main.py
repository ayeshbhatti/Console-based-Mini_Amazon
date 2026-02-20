"""
main.py
Entry point + console menus.
"""
from __future__ import annotations

from typing import Optional

from storage import Storage
from users import UserManager, User
from products import ProductCatalog, Product
from cart import CartManager
from orders import OrderManager


def clear_line() -> None:
    print("-" * 60)


def prompt_str(msg: str) -> str:
    return input(msg).strip()


def prompt_int(msg: str, *, min_value: Optional[int] = None, allow_blank: bool = False) -> Optional[int]:
    while True:
        s = input(msg).strip()
        if allow_blank and s == "":
            return None
        try:
            val = int(s)
            if min_value is not None and val < min_value:
                print(f"Please enter a number >= {min_value}.")
                continue
            return val
        except ValueError:
            print("Invalid number. Try again.")


def prompt_float(msg: str, *, min_value: Optional[float] = None) -> float:
    while True:
        s = input(msg).strip()
        try:
            val = float(s)
            if min_value is not None and val < min_value:
                print(f"Please enter a number >= {min_value}.")
                continue
            return val
        except ValueError:
            print("Invalid number. Try again.")


def show_products(catalog: ProductCatalog) -> None:
    clear_line()
    print("PRODUCTS")
    clear_line()
    products = catalog.list_all()
    if not products:
        print("No products available.")
        return
    print(f"{'ID':<8} {'Name':<30} {'Price':>8} {'Stock':>8}")
    clear_line()
    for p in products:
        print(f"{p.product_id:<8} {p.name:<30} {p.price:>8.2f} {p.stock:>8}")
    clear_line()


def show_product_details(catalog: ProductCatalog) -> None:
    pid = prompt_str("Enter product ID: ")
    prod = catalog.get(pid)
    if not prod:
        print("Product not found.")
        return
    clear_line()
    print("PRODUCT DETAILS")
    clear_line()
    print(f"ID:    {prod.product_id}")
    print(f"Name:  {prod.name}")
    print(f"Price: {prod.price:.2f}")
    print(f"Stock: {prod.stock}")
    clear_line()


def cart_view(username: str, carts: CartManager) -> None:
    items = carts.cart_items_detailed(username)
    clear_line()
    print("YOUR CART")
    clear_line()
    if not items:
        print("Cart is empty.")
        clear_line()
        return
    print(f"{'ID':<8} {'Name':<25} {'Qty':>5} {'Unit':>8} {'Sub':>10}")
    clear_line()
    total = 0.0
    for prod, qty, sub in items:
        total += sub
        print(f"{prod.product_id:<8} {prod.name:<25} {qty:>5} {prod.price:>8.2f} {sub:>10.2f}")
    clear_line()
    print(f"TOTAL: {total:.2f}")
    clear_line()


def cart_add(username: str, carts: CartManager, catalog: ProductCatalog) -> None:
    pid = prompt_str("Enter product ID to add: ")
    prod = catalog.get(pid)
    if not prod:
        print("Product not found.")
        return
    qty = prompt_int("Enter quantity: ", min_value=1)
    try:
        carts.add_item(username, prod.product_id, int(qty))
        print("Added to cart.")
    except ValueError as e:
        print(f"Error: {e}")


def cart_remove(username: str, carts: CartManager) -> None:
    pid = prompt_str("Enter product ID to remove: ")
    mode = prompt_str("Type 'all' to remove completely, or press Enter to reduce quantity: ").lower()
    try:
        if mode == "all":
            carts.remove_item(username, pid, qty=None)
            print("Removed item.")
        else:
            qty = prompt_int("Reduce by quantity: ", min_value=1)
            carts.remove_item(username, pid, qty=int(qty))
            print("Updated cart.")
    except ValueError as e:
        print(f"Error: {e}")


def checkout(username: str, orders: OrderManager) -> None:
    try:
        order = orders.checkout(username)
    except ValueError as e:
        print(f"Checkout failed: {e}")
        return

    clear_line()
    print("CHECKOUT SUCCESS ✅  (Receipt)")
    clear_line()
    print(f"Order ID:  {order.order_id}")
    print(f"Username:  {order.username}")
    print(f"Timestamp: {order.timestamp}")
    clear_line()
    print(f"{'Item':<30} {'Qty':>5} {'Unit':>8} {'Sub':>10}")
    clear_line()
    for it in order.items:
        sub = it.qty * it.unit_price
        print(f"{it.name:<30} {it.qty:>5} {it.unit_price:>8.2f} {sub:>10.2f}")
    clear_line()
    print(f"TOTAL: {order.total:.2f}")
    clear_line()


def view_order_history(username: str, orders: OrderManager) -> None:
    hist = orders.history_for_user(username)
    clear_line()
    print("ORDER HISTORY")
    clear_line()
    if not hist:
        print("No orders yet.")
        clear_line()
        return
    for o in hist:
        print(f"{o.order_id} | {o.timestamp} | Total: {o.total:.2f}")
        for it in o.items:
            print(f"  - {it.name} x{it.qty} @ {it.unit_price:.2f}")
        clear_line()


# --- Admin (bonus) ---
def admin_menu(catalog: ProductCatalog) -> None:
    while True:
        clear_line()
        print("ADMIN MENU")
        print("1) Add product")
        print("2) Update product (name/price/stock)")
        print("3) Back to store menu")
        choice = prompt_str("Choose: ")
        if choice == "1":
            name = prompt_str("Product name: ")
            price = prompt_float("Price: ", min_value=0.01)
            stock = prompt_int("Stock: ", min_value=0)
            try:
                p = catalog.add_product(name, float(price), int(stock))
                print(f"Added: {p.product_id} - {p.name}")
            except ValueError as e:
                print(f"Error: {e}")
        elif choice == "2":
            pid = prompt_str("Product ID: ")
            # allow blank to skip
            name = prompt_str("New name (blank to keep): ")
            price = prompt_str("New price (blank to keep): ")
            stock = prompt_str("New stock (blank to keep): ")
            kwargs = {}
            if name != "":
                kwargs["name"] = name
            if price != "":
                try:
                    kwargs["price"] = float(price)
                except ValueError:
                    print("Invalid price.")
                    continue
            if stock != "":
                try:
                    kwargs["stock"] = int(stock)
                except ValueError:
                    print("Invalid stock.")
                    continue
            try:
                p = catalog.update_product(pid, **kwargs)
                print(f"Updated: {p.product_id} - {p.name} (price {p.price:.2f}, stock {p.stock})")
            except ValueError as e:
                print(f"Error: {e}")
        elif choice == "3":
            return
        else:
            print("Invalid choice.")


def store_menu(user: User, catalog: ProductCatalog, carts: CartManager, orders: OrderManager) -> None:
    while True:
        clear_line()
        print(f"STORE MENU (logged in as: {user.username}{' [ADMIN]' if user.is_admin else ''})")
        print("1) Browse products")
        print("2) Search products")
        print("3) View product details")
        print("4) View cart")
        print("5) Add to cart")
        print("6) Remove from cart")
        print("7) Checkout")
        print("8) View order history")
        if user.is_admin:
            print("9) Admin mode (add/update products)")
            print("0) Logout")
        else:
            print("9) Logout")
        choice = prompt_str("Choose: ")

        if choice == "1":
            show_products(catalog)
        elif choice == "2":
            kw = prompt_str("Search keyword: ")
            results = catalog.search(kw)
            clear_line()
            print("SEARCH RESULTS")
            clear_line()
            if not results:
                print("No results.")
            else:
                print(f"{'ID':<8} {'Name':<30} {'Price':>8} {'Stock':>8}")
                clear_line()
                for p in results:
                    print(f"{p.product_id:<8} {p.name:<30} {p.price:>8.2f} {p.stock:>8}")
            clear_line()
        elif choice == "3":
            show_product_details(catalog)
        elif choice == "4":
            cart_view(user.username, carts)
        elif choice == "5":
            cart_add(user.username, carts, catalog)
        elif choice == "6":
            cart_remove(user.username, carts)
        elif choice == "7":
            checkout(user.username, orders)
        elif choice == "8":
            view_order_history(user.username, orders)
        elif choice == "9" and not user.is_admin:
            print("Logging out...")
            return
        elif choice == "9" and user.is_admin:
            admin_menu(catalog)
        elif choice == "0" and user.is_admin:
            print("Logging out...")
            return
        else:
            print("Invalid choice. Try again.")


def welcome_menu() -> None:
    storage = Storage(data_dir="data")
    users = UserManager(storage)
    catalog = ProductCatalog(storage)
    carts = CartManager(storage, catalog)
    orders = OrderManager(storage, catalog, carts)

    while True:
        clear_line()
        print("WELCOME MENU")
        print("1) Register")
        print("2) Login")
        print("3) Exit")
        choice = prompt_str("Choose: ")

        if choice == "1":
            username = prompt_str("Choose a username: ")
            password = prompt_str("Choose a password (min 6 chars): ")
            try:
                users.register(username, password)
                print("Registration successful. You can now login.")
            except ValueError as e:
                print(f"Registration failed: {e}")
        elif choice == "2":
            username = prompt_str("Username: ")
            password = prompt_str("Password: ")
            user = users.authenticate(username, password)
            if not user:
                print("Login failed: wrong username or password.")
            else:
                print("Login successful.")
                store_menu(user, catalog, carts, orders)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    welcome_menu()
