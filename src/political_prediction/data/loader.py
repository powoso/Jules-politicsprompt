import pandas as pd
import os

def load_historical_data(filepath=None):
    """
    Loads historical election data from a CSV file.

    Args:
        filepath (str): Path to the CSV file. If None, uses the default path.

    Returns:
        pd.DataFrame: DataFrame containing the historical data.
    """
    if filepath is None:
        # Default to the data directory relative to this file
        base_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(base_dir, 'historical_data.csv')

    try:
        df = pd.read_csv(filepath)
        return df
    except FileNotFoundError:
        print(f"Error: File not found at {filepath}")
        return None
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

if __name__ == "__main__":
    # Verification block
    df = load_historical_data()
    if df is not None:
        print("Data loaded successfully:")
        print(df.head())
    else:
        print("Failed to load data.")
