"""
Question 3: Agricultural Commodity Trading

Problem:
Given an array `daily_prices` where `daily_prices[i]` is the price of a commodity 
on day `i`, and an integer `max_trades`, find the maximum profit you can achieve.
You are allowed to complete at most `max_trades` transactions (buy and sell). 
Crucially, you cannot hold multiple lots of the commodity simultaneously 
(i.e., you must sell the commodity before you buy again).

Logic:
This is a Dynamic Programming problem. We use a DP table where `dp[t][d]` 
represents the maximum profit using at most `t` transactions by day `d`.
- If we do nothing on day `d`, the profit is `dp[t][d-1]`.
- If we sell on day `d`, we must have bought on some day `j < d`. 
  The profit would be `prices[d] + (dp[t-1][j-1] - prices[j])`.
We optimize this by keeping track of the `max_diff` (the best previous 
buying opportunity) to achieve O(max_trades * n) time complexity.
"""

from typing import List

def max_profit(daily_prices: List[int], max_trades: int) -> int:
    """
    Calculates the maximum profit from at most 'max_trades' transactions.

    Args:
        daily_prices: List of prices for each day.
        max_trades: Maximum number of buy-sell cycles allowed.

    Returns:
        The maximum achievable profit.
    """
    if not daily_prices or max_trades <= 0:
        return 0

    n = len(daily_prices)
    
    # If max_trades is very large, it's equivalent to the "unlimited trades" problem.
    # This optimization prevents unnecessary large DP tables.
    if max_trades >= n // 2:
        profit = 0
        for i in range(1, n):
            if daily_prices[i] > daily_prices[i-1]:
                profit += daily_prices[i] - daily_prices[i-1]
        return profit

    # dp[t][i] = max profit using at most t transactions up to day i
    # We use (max_trades + 1) rows and n columns.
    dp = [[0] * n for _ in range(max_trades + 1)]

    for t in range(1, max_trades + 1):
        # max_diff tracks the maximum value of (dp[t-1][j-1] - prices[j])
        # This represents our "bank balance" after buying a stock for the t-th trade.
        max_diff = -daily_prices[0]
        
        for d in range(1, n):
            # Option 1: Don't sell today (take profit from yesterday)
            # Option 2: Sell today (price today + best buying balance from before)
            dp[t][d] = max(dp[t][d-1], daily_prices[d] + max_diff)
            
            # Update max_diff for the next day's potential sell.
            # We use dp[t-1][d-1] because we need the profit from the *previous* 
            # transaction set to buy the current one.
            max_diff = max(max_diff, dp[t-1][d-1] - daily_prices[d])

    return dp[max_trades][n-1]

def main():
    """
    Main function to run examples from the problem description.
    """
    print("--- Question 3: Agricultural Commodity Trading ---")

    # Example 1: max_trades = 2, prices = [2000, 4000, 1000]
    prices1 = [2000, 4000, 1000]
    trades1 = 2
    result1 = max_profit(prices1, trades1)
    print(f"Example 1 Input: prices={prices1}, max_trades={trades1}")
    print(f"Example 1 Output (Max Profit): {result1}")
    print(f"Expected: 2000\n")

    # Example 2: More complex scenario
    # Prices: [100, 500, 200, 700, 300, 900], max_trades = 2
    # Trade 1: Buy 100, Sell 500 (400 profit) OR Buy 200, Sell 700 (500 profit)
    # Trade 2: Buy 300, Sell 900 (600 profit)
    # Best: (Buy 100, Sell 700) = 600 + (Buy 300, Sell 900) = 600 -> Total 1200?
    # No, Buy 100, Sell 500 (400) + Buy 200, Sell 900 (700) = 1100
    # Wait: Buy 100, Sell 700 (600) + Buy 700 is not allowed. 
    # Buy 100, Sell 500 (400) then Buy 200, Sell 900 (700) = 1100.
    prices2 = [100, 500, 200, 700, 300, 900]
    trades2 = 2
    result2 = max_profit(prices2, trades2)
    print(f"Example 2 Input: prices={prices2}, max_trades={trades2}")
    print(f"Example 2 Output (Max Profit): {result2}")
    print(f"Expected: 1100\n")

if __name__ == "__main__":
    main()
