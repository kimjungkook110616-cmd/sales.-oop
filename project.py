import pandas as pd
import sqlite3
import matplotlib.pyplot as plt


class DataCleaner:
    def __init__(self, orders_file, users_file):
        self.orders_file = orders_file
        self.users_file = users_file

    def load_data(self):
        orders = pd.read_csv(self.orders_file)
        users = pd.read_csv(self.users_file)
        return orders, users

    def clean_orders(self, orders):
        orders = orders.copy()
        orders = orders.drop_duplicates()
        orders = orders.dropna()

        if "order date" in orders.columns:
            orders["order date"] = pd.to_datetime(orders["order date"], errors="coerce")
            orders = orders.dropna(subset=["order date"])

        return orders

    def clean_users(self, users):
        users = users.copy()
        users = users.drop_duplicates()
        users = users.dropna()

        if "signup date" in users.columns:
            users["signup date"] = pd.to_datetime(users["signup date"], errors="coerce")
            users = users.dropna(subset=["signup date"])

        return users


class DatabaseManager:
    def __init__(self, db_name="sales.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name)

    def save_data(self, orders, users):
        orders.to_sql("orders", self.conn, if_exists="replace", index=False)
        users.to_sql("users", self.conn, if_exists="replace", index=False)

    def close(self):
        self.conn.close()


class SalesAnalyzer:
    def __init__(self, conn):
        self.conn = conn

    def sales_by_category(self):
        query = """
        SELECT category, SUM(quantity) AS total_quantity
        FROM orders
        GROUP BY category
        ORDER BY total_quantity DESC
        """
        df = pd.read_sql(query, self.conn)

        plt.figure(figsize=(8, 5))
        plt.bar(df["category"], df["total_quantity"], color="skyblue")
        plt.title("Sales By Category")
        plt.xlabel("Category")
        plt.ylabel("Total Quantity")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("sales_by_category.png")
        plt.show()

    def monthly_sales(self):
        query = """
        SELECT strftime('%Y-%m', [order date]) AS month,
               SUM(quantity) AS total_quantity
        FROM orders
        GROUP BY month
        ORDER BY month
        """
        df = pd.read_sql(query, self.conn)

        plt.figure(figsize=(8, 5))
        plt.plot(df["month"], df["total_quantity"], marker="o", color="green")
        plt.title("Monthly Sales")
        plt.xlabel("Month")
        plt.ylabel("Total Quantity")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("monthly_sales.png")
        plt.show()

    def top_products(self):
        query = """
        SELECT product, SUM(quantity) AS total_quantity
        FROM orders
        GROUP BY product
        ORDER BY total_quantity DESC
        LIMIT 5
        """
        df = pd.read_sql(query, self.conn)

        plt.figure(figsize=(8, 5))
        plt.barh(df["product"], df["total_quantity"], color="orange")
        plt.title("Top 5 Products")
        plt.xlabel("Total Quantity")
        plt.ylabel("Product")
        plt.tight_layout()
        plt.savefig("top_products.png")
        plt.show()


def main():
    cleaner = DataCleaner("orders.csv", "users.csv")
    orders, users = cleaner.load_data()

    cleaned_orders = cleaner.clean_orders(orders)
    cleaned_users = cleaner.clean_users(users)

    db = DatabaseManager("sales.db")
    db.save_data(cleaned_orders, cleaned_users)

    analyzer = SalesAnalyzer(db.conn)
    analyzer.sales_by_category()
    analyzer.monthly_sales()
    analyzer.top_products()

    db.close()
    print("Project Done")


if __name__ == "__main__":
    main()