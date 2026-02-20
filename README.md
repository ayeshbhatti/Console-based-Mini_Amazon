# Mini-Amazon (Console E‑Commerce) — Python

Console-based Mini-Amazon / e-commerce system for the **Programming with Python** course project.

## How to run

Requirements: **Python 3.9+** (works on 3.8+ too)

```bash
cd mini_amazon
python main.py
```

Data is stored in JSON files inside the `data/` folder:
- `users.json` — registered users (passwords are **hashed + salted**)
- `products.json` — product catalog (id, name, price, stock)
- `carts.json` — carts mapped by username
- `orders.json` — order history (receipts)

## Features implemented (Core)

- User registration (unique username, password min length 6)
- User login (authenticated access to store)
- Product catalog
  - list products
  - search products (case-insensitive)
  - view product details
  - stock validation
- Cart system (per user, persistent)
  - add items
  - remove items (reduce qty or remove completely)
  - view cart with subtotals + total
- Checkout
  - re-validates stock
  - deducts stock
  - generates receipt (order id, items, total, timestamp)
  - clears cart
  - saves to order history
- Order history viewing
- Input validation + error handling (program should not crash on bad input)

## Bonus extensions included

1. **Password hashing** using `hashlib` (SHA-256) with per-user random salt
2. **Admin mode** to add/update products
   - Login with username `admin` (created automatically on first run)
   - Admin menu: add product, update stock/price, rename product

## Notes / limitations

- This is a file-based system (no SQLite). JSON is used for persistence.
- Password reset is not implemented.
- Concurrency is not handled (single-user console app).

## File structure

- `main.py` — program entry point (menus, flow)
- `storage.py` — safe JSON read/write helpers
- `users.py` — user registration/login, hashing
- `products.py` — product catalog logic
- `cart.py` — cart logic
- `orders.py` — checkout + order history
