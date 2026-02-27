import sys
import os
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Add the src directory to the python path so it can be run from src or root
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from political_prediction.data.loader import load_historical_data
from political_prediction.models.fundamentals import FundamentalsModel
from political_prediction.data.polling import fetch_current_polling_data
from political_prediction.engine.probability import ProbabilityEngine

def main():
    parser = argparse.ArgumentParser(description="Political Prediction Dashboard")
    parser.add_argument("--approval", type=float, default=45.0, help="Current Incumbent Approval Rating (0-100)")
    parser.add_argument("--gdp", type=float, default=2.0, help="Q2 GDP Growth Rate (%)")
    parser.add_argument("--inflation", type=float, default=3.0, help="Inflation Rate (%)")
    parser.add_argument("--election_year", type=int, default=2024, help="Election Year")

    args = parser.parse_args()

    print(f"--- Political Prediction System ({args.election_year}) ---")

    # 1. Load Data
    print("\n[1] Loading Historical Data...")
    df = load_historical_data()
    if df is None:
        print("Error: Could not load historical data.")
        return

    # 2. Train Fundamentals Model
    print("\n[2] Training Fundamentals Model...")
    fund_model = FundamentalsModel()
    fund_model.train(df)

    # Predict vote share based on user inputs
    fund_vote_share = fund_model.predict(args.approval, args.gdp, args.inflation)
    print(f"Fundamentals Prediction (Incumbent): {fund_vote_share:.2f}%")

    # 3. Fetch Polling Data
    print("\n[3] Fetching Current Polling Data...")
    polling_data = fetch_current_polling_data(election_id=str(args.election_year))
    poll_avg = polling_data.get('incumbent', 0.0)
    print(f"Current Polling Average (Incumbent): {poll_avg:.2f}%")

    # 4. Probability Engine
    print("\n[4] Calculating Win Probability...")
    engine = ProbabilityEngine(fundamentals_weight=0.6, polling_weight=0.4)
    win_prob, combined_share = engine.calculate_win_probability(fund_vote_share, poll_avg)

    print(f"Combined Vote Share Projection: {combined_share:.2f}%")
    print(f"Win Probability (Incumbent): {win_prob:.2%}")

    # 5. Visualization (Simple Text-Based)
    print("\n[5] Dashboard Summary")
    print("=" * 40)
    print(f"Election Year: {args.election_year}")
    print(f"Incumbent Approval: {args.approval}%")
    print(f"GDP Growth (Q2): {args.gdp}%")
    print(f"Inflation:       {args.inflation}%")
    print("-" * 40)
    print(f"Fundamentals Vote Share: {fund_vote_share:.2f}%")
    print(f"Polling Average:       {poll_avg:.2f}%")
    print(f"Projected Vote Share:  {combined_share:.2f}%")
    print("-" * 40)
    print(f"WIN PROBABILITY:       {win_prob:.1%}")
    print("=" * 40)

    # Generate a simple plot (saved to file)
    try:
        fig, ax = plt.subplots()
        categories = ['Fundamentals', 'Polling', 'Combined']
        values = [fund_vote_share, poll_avg, combined_share]
        colors = ['blue', 'green', 'purple']

        bars = ax.bar(categories, values, color=colors)
        ax.set_ylim(40, 60)  # Focus on the competitive range
        ax.axhline(50, color='red', linestyle='--', label='Win Threshold')
        ax.set_ylabel('Vote Share (%)')
        ax.set_title(f'{args.election_year} Election Prediction')

        # Add values on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height:.1f}%',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom')

        plt.legend()
        plt.tight_layout()
        plot_filename = f'prediction_dashboard_{args.election_year}.png'
        plt.savefig(plot_filename)
        print(f"\nVisualization saved to {plot_filename}")
    except Exception as e:
        print(f"Error generating plot: {e}")

if __name__ == "__main__":
    main()
