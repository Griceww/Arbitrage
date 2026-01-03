# Lindenshore Technical Assessment: Project Summary

## 1. Why this data is interesting?

We chose to collect real-time trading data (Price, Gas, Liquidity) for **Uniswap v3 WETH/USDC** pools on **Ethereum** and **Arbitrum**, based on three main considerations:

1.  **Cornerstone of Cross-Chain Arbitrage**:
    *   Ethereum acts as the "anchor" for asset pricing, while Arbitrum is a highly active L2. The spread between them reflects the efficiency and friction costs of cross-chain capital flow.
    *   WETH/USDC is the deepest and most fairly priced asset pair in DeFi, making it the perfect sample for studying market microstructure.

2.  **Testing Ground for L2 Economics**:
    *   By comparing Gas costs between the two chains (Ethereum ~$2.0 vs Arbitrum <$0.01), we can directly quantify how L2 empowers high-frequency trading strategies (like arbitrage).

3.  **Deep Value of Concentrated Liquidity ($L$)**:
    *   Uniswap v3's $L$ value is not just a number; it is the core parameter for calculating "Market Depth" and "Price Impact". Without it, any arbitrage model is merely theoretical.

## 2. What you learned after exploring it?

By writing scripts (`fetch_prices.py`, `check_pools.py`) and performing quantitative analysis (`analyze_arbitrage.py`), we reached the following key conclusions:

### A. Market Efficiency
*   **Observation**: Within the observation window, the spread between the main pools (0.05%) on Ethereum and Arbitrum is typically less than **1 USDC** (<0.03%).
*   **Conclusion**: The market is highly mature. Simple cross-chain arbitrage opportunities are virtually non-existent. Any visible spread is instantly closed by MEV bots.

### B. Fees are the Biggest Barrier (Fees > Gas)
*   **Data**: Our model calculated a Break-even Spread of approximately **3.14 USDC**.
*   **Structure**: **99%** of the cost comes from Uniswap protocol fees (0.1% round-trip), while Gas costs (on L2) account for only **1%**.
*   **Insight**: For retail arbitrageurs, the real enemy is not the Gas War, but the high protocol fees.

### C. Hidden Gold Mine: Multi-Tier Arbitrage
*   **Discovery**: Through scanning with `check_pools.py`, we found an overlooked **0.01% (Fee 100)** pool on Arbitrum.
*   **Opportunity**: This pool's price once deviated from the main pool by **23 USDC (0.7%)**.
*   **Reason**: This pool has extremely low liquidity (only 0.5% of the main pool), preventing large capital from entering (due to high slippage).
*   **Strategy**: This offers a perfect "Long Tail Arbitrage" opportunity for retail users—using small amounts of capital (e.g., 0.01 ETH) for risk-free arbitrage, accumulating small profits over time.

## 3. Potential applications of your findings

Based on the data and models from this project, three specific practical applications can be derived:

### 1. Zombie Pool Arbitrage Bot
*   **Core Logic**: Mainstream capital focuses only on pools with the best liquidity (e.g., 0.05% fee tier), often ignoring non-standard fee tiers (e.g., 0.01% or 1%), which we call "Zombie Pools".
*   **Implementation**:
    *   Deploy `check_pools.py` from this project.
    *   **Strategy**: When the price of the 0.01% pool deviates from the main pool due to occasional retail trading, the bot uses small capital (to avoid slippage) to quickly take the order and reverse the position in the main pool.
    *   **Advantage**: Extremely low competition, no need to compete on Gas speed with top-tier MEV bots.

### 2. Smart Router with Split Routing
*   **Pain Point**: When users make large trades, slippage in a single pool causes significant losses.
*   **Implementation**:
    *   Utilize the **Optimal Amount** formula derived in `analyze_arbitrage.py`.
    *   **Scenario Example**: Suppose a user wants to sell 100 ETH.
        *   *Standard Routing*: Sell all in the 0.05% main pool, average price 3000 USDC.
        *   *Smart Routing*: The system calculates that although the 0.01% "Zombie Pool" is shallow, it offers a better price (3010 USDC) for the first 5 ETH of depth.
        *   *Execution*: Split the order into **95 ETH (Main Pool) + 5 ETH (Zombie Pool)**.
    *   **Result**: The user achieves a better composite execution price than any single path.

### 3. Data-Driven LP Strategy
*   **Core Logic**: The $L$ value distribution map of Uniswap v3 is effectively a "Resistance Map" of the market.
*   **Implementation**:
    *   **Identify "Liquidity Walls"**: By analyzing Liquidity data fetched by `fetch_prices.py`, if the $L$ value in a certain price range (Tick) is abnormally high, it means the price will struggle to break through that range in one go.
    *   **Strategy Execution**:
        *   *Range Oscillation Strategy*: Set a market-making range in front of the "Wall" to earn fees, as the price is likely to bounce off it.
        *   *Breakout Hedging*: Once a large order is detected consuming this "Wall" ($L$ drops sharply), it indicates a trend is established; immediately withdraw liquidity and trade with the trend.

---
*Please refer to the root directory and `Chinese Docs/` folder for project code and detailed analysis documentation.*
