import numpy as np

class ProbabilityEngine:
    def __init__(self, fundamentals_weight=0.5, polling_weight=0.5):
        """
        Combines fundamental models and polling data to estimate win probabilities.

        Args:
            fundamentals_weight (float): Weight given to the fundamentals model prediction (0-1).
            polling_weight (float): Weight given to the polling average (0-1).
                                    Weights should ideally sum to 1.0.
        """
        if abs(fundamentals_weight + polling_weight - 1.0) > 1e-6:
             print("Warning: Weights do not sum to 1.0. Normalizing...")
             total = fundamentals_weight + polling_weight
             self.fundamentals_weight = fundamentals_weight / total
             self.polling_weight = polling_weight / total
        else:
            self.fundamentals_weight = fundamentals_weight
            self.polling_weight = polling_weight

    def calculate_win_probability(self, fundamentals_pred, polling_avg, uncertainty_std=3.0):
        """
        Calculates the probability of the incumbent winning based on weighted average
        of fundamentals and polling.

        Args:
            fundamentals_pred (float): Predicted vote share from fundamentals model (e.g., 52.0).
            polling_avg (float): Current polling average for the incumbent (e.g., 49.5).
            uncertainty_std (float): Standard deviation representing the uncertainty in the prediction.
                                     Higher values mean more uncertainty (closer to 50/50).

        Returns:
            float: Probability of the incumbent winning (0.0 to 1.0).
        """
        # Weighted average of the two signals
        combined_vote_share = (self.fundamentals_weight * fundamentals_pred) + \
                              (self.polling_weight * polling_avg)

        # Calculate win probability assuming a normal distribution centered at
        # combined_vote_share with standard deviation 'uncertainty_std'
        # We want P(vote_share > 50.0)

        # Z-score: (50 - mean) / std_dev
        z_score = (50.0 - combined_vote_share) / uncertainty_std

        # Cumulative distribution function (CDF) gives P(X <= 50)
        # So P(X > 50) = 1 - CDF(50)
        import scipy.stats as stats
        win_prob = 1.0 - stats.norm.cdf(z_score)

        return win_prob, combined_vote_share

if __name__ == "__main__":
    # Verification block
    engine = ProbabilityEngine(fundamentals_weight=0.6, polling_weight=0.4)

    # Scenario: Strong fundamentals (53%), weaker polls (48%)
    fund_pred = 53.0
    poll_avg = 48.0

    prob, combined = engine.calculate_win_probability(fund_pred, poll_avg)
    print(f"Fundamentals: {fund_pred}%, Polls: {poll_avg}%")
    print(f"Combined Vote Share: {combined:.2f}%")
    print(f"Win Probability: {prob:.4f}")
