-- Coffee Shop Sales & Menu Analytics Database Schema
-- Table 1: Menu Items
CREATE TABLE IF NOT EXISTS menu (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_name TEXT NOT NULL,
    category TEXT NOT NULL CHECK(category IN ('Beverage', 'Bakery', 'Snacks')),
    price REAL NOT NULL
);

-- Table 2: Sales Transactions
CREATE TABLE IF NOT EXISTS sales (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK(quantity > 0),
    order_date DATE NOT NULL,
    FOREIGN KEY (item_id) REFERENCES menu(item_id)
);
