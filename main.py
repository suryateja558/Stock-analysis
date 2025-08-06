import mysql.connector
import pandas as pd
import logging
from config import DB_CONFIG
from visualizations1 import plot_multiple_stocks

# Configure logging
logging.basicConfig(filename='app.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def connect_db():
    logging.info("Connecting to database...")
    return mysql.connector.connect(**DB_CONFIG)

def create_table(cursor):
    logging.info("Creating table if not exists...")
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS stocks (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE,
        symbol VARCHAR(10),
        open FLOAT,
        high FLOAT,
        low FLOAT,
        close FLOAT,
        volume BIGINT
    )
    """)

def insert_data(cursor, data):
    logging.info(f"Inserting {len(data)} rows into the database...")
    for _, row in data.iterrows():
        cursor.execute("""
            INSERT INTO stocks (date, symbol, open, high, low, close, volume)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, tuple(row))

if __name__ == "__main__":
    try:
        conn = connect_db()
        cursor = conn.cursor()
        create_table(cursor)

        df = pd.read_csv("multi_company_stock_data.csv")
        insert_data(cursor, df)
        conn.commit()
        logging.info("Data inserted and committed successfully.")

        
        # Step 1: Get available symbols from DB
        cursor.execute("SELECT DISTINCT UPPER(symbol) AS symbol FROM stocks")
        valid_symbols = {row[0] for row in cursor.fetchall()}

        # Step 2: Get user input
        symbols_input = input("Enter stock symbols to visualize (comma-separated, e.g., AAPL,MSFT,GOOGL,AMZN,TSLA): ")
        user_symbols = [s.strip().upper() for s in symbols_input.split(",")]

        # Step 3: Validate
        symbols = [s for s in user_symbols if s in valid_symbols]
        invalid = [s for s in user_symbols if s not in valid_symbols]

        # Step 4: Warn if any invalid
        if invalid:
            print(f"Warning: These symbols are not in the database and will be skipped: {', '.join(invalid)}")
            logging.warning(f"Invalid symbols entered and skipped: {invalid}")

        # Step 5: If no valid symbols left, exit
        if not symbols:
            print("No valid stock symbols entered. Exiting.")
            logging.warning("No valid stock symbols to visualize.")
            exit()


        print("\nSelect the type of visualization or filter to apply:")
        print("1. Show closing prices")
        print("2. Show volume trends")
        print("3. Show high prices")
        print("4. Show low prices")
        print("5. Show opening prices")
        print("6. Show moving average (7-day)")
        print("7. Show moving average (30-day)")
        print("8. Show max-min price difference")
        print("9. Show normalized prices")
        print("10. Show combined (Open, High, Low, Close) trends")

        try:
            choice = int(input("Enter your choice (1-10): "))
        except ValueError:
            print("Invalid input. Defaulting to option 1 (closing prices).")
            choice = 1
            logging.warning("Invalid visualization choice input. Defaulted to 1.")

        plot_multiple_stocks(symbols, choice)

        cursor.close()
        conn.close()
        logging.info("Database connection closed.")

    except Exception as e:
        logging.error(f"An error occurred: {e}")