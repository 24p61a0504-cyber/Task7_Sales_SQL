import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os

DB_FILE = "sales_data.db"

# --- 1) Create DB and example table + data (only first time) ---
def create_sample_db(db_file=DB_FILE):
    first_time = not os.path.exists(db_file)
    conn = sqlite3.connect(db_file)
    cur = conn.cursor()

    if first_time:
        cur.execute("""
            CREATE TABLE sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                product TEXT,
                quantity INTEGER,
                price REAL
            )
        """)

        sample_data = [
            ("2025-10-01", "Widget", 10, 9.99),
            ("2025-10-02", "Widget", 5, 9.99),
            ("2025-10-01", "Gadget", 7, 14.50),
            ("2025-10-03", "Gizmo", 3, 25.00),
            ("2025-10-04", "Gadget", 4, 14.50),
            ("2025-10-05", "Widget", 8, 9.99),
            ("2025-10-05", "Gizmo", 2, 25.00)
        ]

        cur.executemany("INSERT INTO sales (date, product, quantity, price) VALUES (?, ?, ?, ?)", sample_data)
        conn.commit()
        print("Database created & sample data inserted.")
    else:
        print("Database already exists — using existing data.")

    conn.close()


# --- 2) Query DB and load results into pandas ---
def query_sales_summary(db_file=DB_FILE):
    conn = sqlite3.connect(db_file)

    query = """
        SELECT
            product,
            SUM(quantity) AS total_qty,
            SUM(quantity * price) AS revenue
        FROM sales
        GROUP BY product
    """

    df = pd.read_sql_query(query, conn)

    total_query = """
        SELECT
            SUM(quantity * price) AS total_revenue,
            SUM(quantity) AS total_quantity
        FROM sales
    """
    totals = pd.read_sql_query(total_query, conn)

    conn.close()
    return df, totals


# --- 3) Print and plot ---
def print_and_plot(df, totals):
    print("\n--- Sales Summary by Product ---")
    print(df.to_string(index=False))

    print("\n--- Overall Totals ---")
    print(totals.to_string(index=False))

    # create bar chart
    ax = df.plot(kind="bar", x="product", y="revenue", legend=False)
    ax.set_title("Revenue by Product")
    ax.set_ylabel("Revenue")

    plt.tight_layout()
    plt.savefig("sales_chart.png")
    print("\nChart saved as sales_chart.png")

    plt.show()


# --- RUN EVERYTHING ---
if __name__ == "__main__":
    create_sample_db()
    df, totals = query_sales_summary()
    print_and_plot(df, totals)
