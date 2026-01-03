# Lindenshore Blockchain Data Discovery Project

This project aims to analyze concentrated liquidity distribution and detect cross-chain arbitrage signals by collecting Uniswap v3 data on Ethereum and Arbitrum.

## File Description

### Core Scripts
| Filename | Description |
| :--- | :--- |
| `fetch_prices.py` | **Core Collection Script**: Fetches WETH/USDC prices, Gas costs, and **current Tick Liquidity ($L$)** on Ethereum and Arbitrum every 10 seconds, saving to CSV. |
| `analyze_arbitrage.py` | **Core Analysis Script**: Reads CSV data and calculates **Optimal Amount**, slippage impact, and net profit based on Uniswap v3 mathematical models. |
| `check_pools.py` | **Real-time Arbitrage Scanner**: Continuously scans WETH/USDC pools across all fee tiers (0.01%, 0.05%, 0.3%, 1%) on Arbitrum to discover overlooked arbitrage opportunities. |
| `swaps_raw.csv` | Stores collected raw data (Price, Gas, Liquidity) for quantitative analysis. |
| `.env` | Environment configuration file for securely storing sensitive information like RPC URLs (should not be uploaded to Git). |

### Documentation
| Filename | Description |
| :--- | :--- |
| `Summary.md` | **Project Summary Report**: The final response to the Lindenshore Technical Assessment, summarizing key findings and answers. |
| `Chinese Docs/` | Folder containing original documentation and notes in Chinese (for internal reference). |

### Tools (`tools/` directory)
| Filename | Description |
| :--- | :--- |
| `check_tokens.py` | Tool to check token0 and token1 ordering in pool contracts to ensure correct price calculation logic. |
| `find_arb_pool.py` | Helper script to find the correct WETH/USDC pool contract address on Arbitrum. |
| `debug_gas.py` | Tool to diagnose Ethereum mainnet Gas fees and verify network status and Chain ID. |
| `test_connection.py` | Basic script to test Ethereum and Arbitrum RPC node connection status. |
| `extract_pdf.py` | Tool to extract text from the original task PDF. |

## Key Findings

Through analyzing WETH/USDC (0.05%) pool data, we reached the following conclusions:

1.  **High Market Efficiency**: Within the observation window, the cross-chain spread is typically less than **1 USDC**, far below the break-even point for arbitrage.
2.  **Fees are the Main Barrier**:
    - The break-even spread is approximately **3.14 USDC**.
    - **99%** of the cost comes from Uniswap protocol fees (0.1% round-trip), while Gas costs (on L2) account for only **1%**.
3.  **Importance of Liquidity**:
    - Even when spreads exist, **Pool Depth ($L$)** limits the maximum profitable size.
    - Our model shows that under current liquidity conditions, large trades quickly incur slippage that wipes out profits.

## How to Run

1.  **Environment Setup**:
    *   Ensure Python 3.10+ is installed.
    *   Create and activate a virtual environment (optional but recommended):
        ```bash
        python -m venv .venv
        source .venv/bin/activate  # Linux/Mac
        # .venv\Scripts\activate   # Windows
        ```
    *   Install dependencies:
        ```bash
        pip install -r requirements.txt
        ```
    *   Create a `.env` file in the project root and fill in your RPC node addresses (refer to `.env.example`):
        ```
        ETH_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
        ARB_RPC_URL=https://arb-mainnet.g.alchemy.com/v2/YOUR_KEY
        ```

2.  **Data Collection**:
    *   Run `python fetch_prices.py`.
    *   The script will automatically connect to RPCs, collect data every 10 seconds, and append it to `swaps_raw.csv`.
    *   Recommended to run for 5-10 minutes to accumulate enough samples.

3.  **Strategy Analysis**:
    *   Run `python analyze_arbitrage.py`.
    *   The script will output a detailed analysis report, including:
        *   Number of opportunities found.
        *   Break-even point calculation.
        *   Optimal trade size recommendations based on liquidity depth.

4.  **Real-time Arbitrage Scanning**:
    *   Run `python check_pools.py`.
    *   The script will continuously scan pools across all fee tiers on Arbitrum.
    *   Once an opportunity with **Net Profit > 0.05 USDC** is found, it will immediately print trade suggestions (Buy/Sell direction and optimal amount) to the terminal.

5.  **Helper Tools**:
    *   All helper tools are located in the `tools/` directory.
    *   For example, to check Token ordering: `python tools/check_tokens.py`.
