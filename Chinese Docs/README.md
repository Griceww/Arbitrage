# Lindenshore Blockchain Data Discovery Project

本项目旨在通过采集 Ethereum 和 Arbitrum 上的 Uniswap v3 数据，分析集中流动性分布并检测跨链价格套利信号。

## 文件说明

### 核心文件
| 文件名 | 描述 |
| :--- | :--- |
| `fetch_prices.py` | **核心采集脚本**：每 10 秒抓取一次 Ethereum 和 Arbitrum 上的 WETH/USDC 价格、Gas 成本及**当前 Tick 流动性 ($L$)**，并保存至 CSV。 |
| `analyze_arbitrage.py` | **核心分析脚本**：读取 CSV 数据，基于 Uniswap v3 数学模型计算**最优套利规模 (Optimal Amount)**、滑点冲击及净利润。 |
| `check_pools.py` | **实时套利扫描器**：持续扫描 Arbitrum 上所有费率层级 (0.01%, 0.05%, 0.3%, 1%) 的 WETH/USDC 池子，实时发现被忽视的套利机会。 |
| `swaps_raw.csv` | 存储采集到的原始数据（含 Price, Gas, Liquidity），用于量化分析。 |
| `.env` | 环境变量配置文件，用于安全存储 RPC URL 等敏感信息（不应上传至 Git）。 |

### 文档与报告
| 文件名 | 描述 |
| :--- | :--- |
| `Chinese Docs/Summary.md` | **项目总结报告**：针对 Lindenshore 技术评估要求的最终答卷，汇总了核心发现与回答。 |
| `Chinese Docs/plan.md` | 项目总体规划文档，包含任务概述、套利分析逻辑及 Uniswap v3 流动性分析方案。 |
| `Chinese Docs/pre.md` | 区块链与 DeFi 基础知识笔记，涵盖稳定币、AMM 机制、CEX/DEX 对比及跨链桥原理。 |
| `Chinese Docs/Arbitrage.md` | 跨链套利专项分析文档，记录了原创性洞察方向及详细的实施方案。 |
| `Chinese Docs/Liquidity.md` | Uniswap v3 集中流动性专项分析文档，包含流动性墙、JIT 攻击等深度分析方向。 |

### 工具脚本 (`tools/` 目录)
| 文件名 | 描述 |
| :--- | :--- |
| `check_tokens.py` | 用于检查不同链上池子合约中 token0 和 token1 顺序的工具，确保价格计算逻辑正确。 |
| `find_arb_pool.py` | 用于在 Arbitrum 上查找正确的 WETH/USDC 池子合约地址的辅助脚本。 |
| `debug_gas.py` | 用于诊断 Ethereum 主网 Gas 费用的工具脚本，验证网络状态和 Chain ID。 |
| `test_connection.py` | 用于测试 Ethereum 和 Arbitrum RPC 节点连接状态的基础脚本。 |
| `extract_pdf.py` | 用于从原始任务书 PDF 中提取文本的工具脚本。 |

## 核心发现 (Key Findings)

通过对 WETH/USDC (0.05%) 池子的数据分析，我们得出以下结论：

1.  **市场极度有效**：在观测窗口内，两链价差（Spread）通常小于 **1 USDC**，远低于套利所需的盈亏平衡点。
2.  **手续费是最大障碍**：
    - 盈亏平衡价差 (Break-even Spread) 约为 **3.14 USDC**。
    - 其中 **99%** 的成本来自 Uniswap 协议手续费 (0.1% 双边)，仅 **1%** 来自 Gas 成本。
3.  **流动性的重要性**：
    - 即使出现价差，**池子深度 ($L$)** 也限制了最大可盈利规模。
    - 我们的模型显示，在当前流动性下，大额交易会迅速产生滑点从而抹平利润。

## 如何运行

1.  **环境准备**：
    *   确保已安装 Python 3.10+。
    *   创建并激活虚拟环境（可选但推荐）：
        ```bash
        python -m venv .venv
        source .venv/bin/activate  # Linux/Mac
        # .venv\Scripts\activate   # Windows
        ```
    *   安装依赖：
        ```bash
        pip install -r requirements.txt
        ```
    *   在项目根目录创建一个 `.env` 文件，并填入你的 RPC 节点地址（参考 `.env.example`）：
        ```
        ETH_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
        ARB_RPC_URL=https://arb-mainnet.g.alchemy.com/v2/YOUR_KEY
        ```

2.  **数据采集**：
    *   运行 `python fetch_prices.py`。
    *   脚本将自动连接 RPC，每 10 秒采集一次数据并追加写入 `swaps_raw.csv`。
    *   建议运行 5-10 分钟以积累足够样本。

3.  **策略分析**：
    *   运行 `python analyze_arbitrage.py`。
    *   脚本将输出详细的分析报告，包括：
        *   发现的机会数量。
        *   盈亏平衡点计算。
        *   基于流动性深度的最优交易规模建议。

4.  **实时套利扫描**：
    *   运行 `python check_pools.py`。
    *   脚本将持续扫描 Arbitrum 上所有费率层级的池子。
    *   一旦发现**净利润 > 0.05 USDC** 的机会，会立即在终端打印交易建议（买/卖方向及最优数量）。

5.  **辅助工具**：
    *   所有辅助工具均位于 `tools/` 目录下。
    *   例如，检查 Token 顺序：`python tools/check_tokens.py`。
