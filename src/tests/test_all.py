import unittest
import sys
import os
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from political_prediction.data.loader import load_historical_data
from political_prediction.models.fundamentals import FundamentalsModel
from political_prediction.data.polling import fetch_current_polling_data
from political_prediction.engine.probability import ProbabilityEngine

class TestPoliticalPrediction(unittest.TestCase):

    def test_data_loader(self):
        df = load_historical_data()
        self.assertIsNotNone(df)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertFalse(df.empty)
        self.assertIn('incumbent_approval', df.columns)
        self.assertIn('inflation', df.columns) # Added verification for new column

    def test_fundamentals_model(self):
        df = load_historical_data()
        model = FundamentalsModel()
        model.train(df)

        # Test prediction logic with inflation
        pred = model.predict(50.0, 2.0, 3.0)
        self.assertIsInstance(pred, float)
        self.assertTrue(0 <= pred <= 100)

    def test_polling_fetch(self):
        data = fetch_current_polling_data()
        self.assertIsInstance(data, dict)
        self.assertIn('incumbent', data)
        self.assertIn('challenger', data)

    def test_probability_engine(self):
        engine = ProbabilityEngine(fundamentals_weight=0.5, polling_weight=0.5)
        prob, combined = engine.calculate_win_probability(52.0, 48.0)

        self.assertEqual(combined, 50.0)
        self.assertAlmostEqual(prob, 0.5, places=1) # With 50% vote share, win prob should be 50%

if __name__ == '__main__':
    unittest.main()
