import pandas as pd
from sklearn.linear_model import LinearRegression
import joblib
import os
import numpy as np

class FundamentalsModel:
    def __init__(self):
        self.model = LinearRegression()
        # Updated to include inflation
        self.feature_cols = ['incumbent_approval', 'q2_gdp_growth', 'inflation']
        self.target_col = 'incumbent_vote_share'

    def train(self, df):
        """
        Trains the Linear Regression model on the provided DataFrame.
        """
        if df is None or df.empty:
            raise ValueError("Training data is empty or None")

        # Ensure required columns exist
        missing_cols = [col for col in self.feature_cols + [self.target_col] if col not in df.columns]
        if missing_cols:
            raise ValueError(f"Missing columns in training data: {missing_cols}")

        X = df[self.feature_cols]
        y = df[self.target_col]

        self.model.fit(X, y)
        print("Model trained successfully.")
        print(f"Coefficients: {self.model.coef_}")
        print(f"Intercept: {self.model.intercept_}")

    def predict(self, approval, gdp_growth, inflation):
        """
        Predicts incumbent vote share based on approval rating, Q2 GDP growth, and inflation.
        """
        input_data = pd.DataFrame([[approval, gdp_growth, inflation]], columns=self.feature_cols)
        prediction = self.model.predict(input_data)
        return prediction[0]

    def save(self, filepath):
        """Saves the trained model to a file."""
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")

    def load(self, filepath):
        """Loads a trained model from a file."""
        if not os.path.exists(filepath):
             raise FileNotFoundError(f"Model file not found: {filepath}")
        self.model = joblib.load(filepath)
        print(f"Model loaded from {filepath}")

if __name__ == "__main__":
    # Simple verification logic
    # Make sure to run this from the project root using `python -m src.political_prediction.models.fundamentals`
    # or with PYTHONPATH set.
    try:
        from political_prediction.data.loader import load_historical_data
    except ImportError:
         import sys
         sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
         from political_prediction.data.loader import load_historical_data

    print("Loading data...")
    df = load_historical_data()

    if df is not None:
        model = FundamentalsModel()
        print("\nTraining model...")
        model.train(df)

        # Test prediction (e.g., a scenario with 50% approval, 2% GDP growth, 3% inflation)
        approval = 50.0
        gdp = 2.0
        inflation = 3.0
        pred = model.predict(approval, gdp, inflation)
        print(f"\nPrediction for Approval={approval}%, GDP Growth={gdp}%, Inflation={inflation}%: {pred:.2f}% Vote Share")

        # Save and Load verification
        model_path = "fundamentals_model.pkl"
        model.save(model_path)

        loaded_model = FundamentalsModel()
        loaded_model.load(model_path)
        pred_loaded = loaded_model.predict(approval, gdp, inflation)
        print(f"Loaded Model Prediction: {pred_loaded:.2f}% Vote Share")

        assert np.isclose(pred, pred_loaded), "Model save/load failed!"
        print("Verification complete.")

        # Clean up
        if os.path.exists(model_path):
            os.remove(model_path)
    else:
        print("Could not load data for verification.")
