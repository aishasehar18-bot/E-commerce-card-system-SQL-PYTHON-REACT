import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# =========================
# DATABASE SETUP
# =========================
conn = sqlite3.connect("clothing_store_labeled.db")
cursor = conn.cursor()

# Products table: stores all clothing items
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price INTEGER
)
""")

# Orders table: stores all orders placed by customers
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT,
    quantity INTEGER,
    total INTEGER,
    customer TEXT
)
""")
conn.commit()

# =========================
# APP DATA
# =========================
cart = []

# =========================
# FUNCTIONS
# =========================
def add_product():
    """Add a new product to the database"""
    name = name_entry.get()
    price = price_entry.get()
    if name == "" or price == "":
        messagebox.showerror("Error", "Fill all fields")
        return
    cursor.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, int(price)))
    conn.commit()
    name_entry.delete(0, tk.END)
    price_entry.delete(0, tk.END)
    view_products()

def view_products(search=""):
    """Display all products or search results"""
    for i in products_tree.get_children():
        products_tree.delete(i)
    if search:
        cursor.execute("SELECT * FROM products WHERE name LIKE ?", (f"%{search}%",))
    else:
        cursor.execute("SELECT * FROM products")
    for row in cursor.fetchall():
        products_tree.insert("", "end", values=(row[0], row[1], row[2]))

def search_products():
    """Search products by name"""
    search = search_entry.get()
    view_products(search)

def add_to_cart():
    """Add selected product to cart with quantity"""
    selected = products_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select a product")
        return
    quantity = quantity_entry.get()
    if quantity == "" or int(quantity) <= 0:
        messagebox.showerror("Error", "Enter valid quantity")
        return
    values = products_tree.item(selected, "values")
    product_name = values[1]
    price = int(values[2])
    total = price * int(quantity)
    cart.append({"name": product_name, "quantity": int(quantity), "total": total})
    refresh_cart()

def refresh_cart():
    """Refresh cart list and calculate total price"""
    for i in cart_tree.get_children():
        cart_tree.delete(i)
    total_price = 0
    for item in cart:
        cart_tree.insert("", "end", values=(item["name"], item["quantity"], item["total"]))
        total_price += item["total"]
    total_label.config(text=f"Total: Rs.{total_price}")

def remove_from_cart():
    """Remove selected item from cart"""
    selected = cart_tree.focus()
    if not selected:
        messagebox.showerror("Error", "Select item in cart")
        return
    index = cart_tree.index(selected)
    del cart[index]
    refresh_cart()

def place_order():
    """Place an order for all items in cart"""
    if not cart:
        messagebox.showerror("Error", "Cart is empty")
        return
    customer = customer_entry.get()
    if not customer:
        messagebox.showerror("Error", "Enter customer name")
        return
    for item in cart:
        cursor.execute("INSERT INTO orders (product_name, quantity, total, customer) VALUES (?, ?, ?, ?)",
                       (item["name"], item["quantity"], item["total"], customer))
    conn.commit()
    messagebox.showinfo("Success", "Order Placed")
    cart.clear()
    refresh_cart()
    customer_entry.delete(0, tk.END)
    view_orders()

def view_orders():
    """View all orders in admin-style panel"""
    for i in orders_tree.get_children():
        orders_tree.delete(i)
    cursor.execute("SELECT * FROM orders")
    for row in cursor.fetchall():
        orders_tree.insert("", "end", values=(row[0], row[1], row[2], row[3], row[4]))

# =========================
# GUI SETUP
# =========================
root = tk.Tk()
root.title("Clothing Store - Easy & Advanced")
root.geometry("950x600")

# Tabs for organization
tab_control = ttk.Notebook(root)
tab_products = ttk.Frame(tab_control)
tab_cart = ttk.Frame(tab_control)
tab_orders = ttk.Frame(tab_control)
tab_control.add(tab_products, text="Products")
tab_control.add(tab_cart, text="Cart")
tab_control.add(tab_orders, text="Orders")
tab_control.pack(expand=1, fill="both")

# ===== Products Tab =====
tk.Label(tab_products, text="Add New Product", font=("Arial", 14, "bold")).pack(pady=5)

frame_add = tk.Frame(tab_products)
frame_add.pack(pady=5)
tk.Label(frame_add, text="Name:").grid(row=0, column=0)
name_entry = tk.Entry(frame_add, width=20)
name_entry.grid(row=0, column=1, padx=5)
name_entry.insert(0, "Product Name")

tk.Label(frame_add, text="Price:").grid(row=0, column=2)
price_entry = tk.Entry(frame_add, width=10)
price_entry.grid(row=0, column=3, padx=5)
price_entry.insert(0, "Price")

tk.Button(frame_add, text="Add Product", command=add_product, bg="green", fg="white").grid(row=0, column=4, padx=5)

# Product search & refresh
frame_search = tk.Frame(tab_products)
frame_search.pack(pady=5)
tk.Label(frame_search, text="Search:").grid(row=0, column=0)
search_entry = tk.Entry(frame_search, width=20)
search_entry.grid(row=0, column=1, padx=5)
tk.Button(frame_search, text="Search", command=search_products, bg="orange").grid(row=0, column=2, padx=5)
tk.Button(frame_search, text="Refresh", command=view_products).grid(row=0, column=3, padx=5)

# Product table
products_tree = ttk.Treeview(tab_products, columns=("ID", "Name", "Price"), show="headings")
products_tree.heading("ID", text="ID")
products_tree.heading("Name", text="Product Name")
products_tree.heading("Price", text="Price")
products_tree.pack(pady=10, fill="x")

# ===== Cart Tab =====
tk.Label(tab_cart, text="Cart Management", font=("Arial", 14, "bold")).pack(pady=5)

frame_cart_top = tk.Frame(tab_cart)
frame_cart_top.pack(pady=5)
tk.Label(frame_cart_top, text="Quantity:").grid(row=0, column=0)
quantity_entry = tk.Entry(frame_cart_top, width=5)
quantity_entry.grid(row=0, column=1, padx=5)
tk.Button(frame_cart_top, text="Add to Cart", command=add_to_cart, bg="blue", fg="white").grid(row=0, column=2, padx=5)
tk.Button(frame_cart_top, text="Remove Selected", command=remove_from_cart, bg="red", fg="white").grid(row=0, column=3, padx=5)

# Cart table
cart_tree = ttk.Treeview(tab_cart, columns=("Product", "Quantity", "Total"), show="headings")
cart_tree.heading("Product", text="Product Name")
cart_tree.heading("Quantity", text="Quantity")
cart_tree.heading("Total", text="Total")
cart_tree.pack(pady=10, fill="x")

total_label = tk.Label(tab_cart, text="Total: Rs.0", font=("Arial", 12, "bold"))
total_label.pack(pady=5)

customer_entry = tk.Entry(tab_cart, width=30)
customer_entry.pack(pady=5)
customer_entry.insert(0, "Customer Name")
tk.Button(tab_cart, text="Place Order", command=place_order, bg="green", fg="white").pack(pady=5)

# ===== Orders Tab =====
tk.Label(tab_orders, text="All Orders (Admin View)", font=("Arial", 14, "bold")).pack(pady=5)
orders_tree = ttk.Treeview(tab_orders, columns=("ID", "Product", "Quantity", "Total", "Customer"), show="headings")
orders_tree.heading("ID", text="ID")
orders_tree.heading("Product", text="Product Name")
orders_tree.heading("Quantity", text="Quantity")
orders_tree.heading("Total", text="Total")
orders_tree.heading("Customer", text="Customer Name")
orders_tree.pack(pady=10, fill="x")
tk.Button(tab_orders, text="Refresh Orders", command=view_orders, bg="purple", fg="white").pack(pady=5)

# Initial load
view_products()
view_orders()
refresh_cart()

root.mainloop()
