import matplotlib.pyplot as plt
import pandas as pd
import mysql.connector
import logging
from config import DB_CONFIG

logging.basicConfig(filename='app.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def fetch_data(symbol, choice):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)

        if choice == 1:
            query = "SELECT date, close AS value FROM stocks WHERE symbol = %s ORDER BY date"
        elif choice == 2:
            query = "SELECT date, volume AS value FROM stocks WHERE symbol = %s ORDER BY date"
        elif choice == 3:
            query = "SELECT date, high AS value FROM stocks WHERE symbol = %s ORDER BY date"
        elif choice == 4:
            query = "SELECT date, low AS value FROM stocks WHERE symbol = %s ORDER BY date"
        elif choice == 5:
            query = "SELECT date, open AS value FROM stocks WHERE symbol = %s ORDER BY date"
        elif choice == 6:
            query = """
            SELECT date,
                   ROUND(AVG(close) OVER (ORDER BY date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS value
            FROM stocks
            WHERE symbol = %s
            ORDER BY date
            """
        elif choice == 7:
            query = """
            SELECT date,
                   ROUND(AVG(close) OVER (ORDER BY date ROWS BETWEEN 29 PRECEDING AND CURRENT ROW), 2) AS value
            FROM stocks
            WHERE symbol = %s
            ORDER BY date
            """
        elif choice == 8:
            query = """
            SELECT date, (high - low) AS value
            FROM stocks
            WHERE symbol = %s
            ORDER BY date
            """
        elif choice == 9:
            query = """
            SELECT date,
                   (close - min_close) / NULLIF((max_close - min_close), 0) AS value
            FROM (
                SELECT date, close,
                       MIN(close) OVER () AS min_close,
                       MAX(close) OVER () AS max_close
                FROM stocks
                WHERE symbol = %s
            ) AS subquery
            ORDER BY date
            """
        elif choice == 10:
            query = """
            SELECT date, open, high, low, close
            FROM stocks
            WHERE symbol = %s
            ORDER BY date
            """
        else:
            logging.warning(f"Invalid choice: {choice}")
            return pd.DataFrame()

        cursor.execute(query, (symbol,))
        rows = cursor.fetchall()
        conn.close()
        return pd.DataFrame(rows)

    except Exception as e:
        logging.error(f"Error fetching data for symbol {symbol}, choice {choice}: {e}")
        return pd.DataFrame()

def plot_multiple_stocks(symbols, choice):
    logging.info(f"Generating plot for symbols {symbols} and choice {choice}")
    plt.figure(figsize=(14, 8))

    for symbol in symbols:
        df = fetch_data(symbol, choice)
        if df.empty:
            logging.warning(f"No data found for {symbol}")
            continue

        df['date'] = pd.to_datetime(df['date'])

        if choice in range(1, 10):
            plt.plot(df['date'], df['value'], label=f"{symbol}")
        elif choice == 10:
            plt.plot(df['date'], df['open'], linestyle='--', label=f"{symbol} Open")
            plt.plot(df['date'], df['high'], linestyle='-.', label=f"{symbol} High")
            plt.plot(df['date'], df['low'], linestyle=':', label=f"{symbol} Low")
            plt.plot(df['date'], df['close'], linestyle='-', label=f"{symbol} Close")
        else:
            print("Invalid choice.")
            return

    plt.xlabel("Date")
    plt.ylabel("Value")
    plt.title("Stock Data Visualization")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()