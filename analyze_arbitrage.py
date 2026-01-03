import pandas as pd
import os
from decimal import Decimal
import numpy as np

def calculate_optimal_amount(p_high, l_high, p_low, l_low, fee=0.0005):
    """
    计算最优套利金额 (ETH)
    
    逻辑解释:
    1. 我们在价格低的链买入，价格高的链卖出。
    2. 交易会产生滑点: 价格低的链价格会上涨，价格高的链价格会下跌。
    3. 当 [低价链上涨后的价格] + [手续费] == [高价链下跌后的价格] - [手续费] 时，
       继续增加交易量反而会亏钱。
    4. 这个函数就是通过导数算出那个利润最大的平衡点。
    """
    p_high, l_high = Decimal(str(p_high)), Decimal(str(l_high))
    p_low, l_low = Decimal(str(p_low)), Decimal(str(l_low))
    f = Decimal(str(fee))

    # 分子: 初始价差带来的利润空间 (考虑手续费)
    # 比如 ETH 差 10 刀，手续费扣掉 3 刀，还剩 7 刀空间
    numerator = p_high * (1 - f) - p_low * (1 + f)
    
    if numerator <= 0:
        return 0

    # 分母: 两边池子的价格冲击系数之和
    # 这里的数学推导基于 Uniswap v3 公式: P = (L / (L/sqrt(P) + delta_x))^2
    # 简化后的边际价格变化率约为 2*sqrt(P)/L
    denom = (2 * p_high.sqrt() * (1 - f) / l_high) + (2 * p_low.sqrt() * (1 + f) / l_low)
    
    optimal_x = numerator / denom
    return float(optimal_x)

def analyze_data():
    """
    主分析函数:
    1. 加载 fetch_prices.py 采集的 CSV 数据。
    2. 计算每一时刻的 Gas 成本。
    3. 模拟每一时刻如果进行套利，能赚到的最大利润。
    4. 统计胜率、平均利润和成本结构。
    """
    csv_file = "swaps_raw.csv"
    if not os.path.exists(csv_file):
        print(f"错误: 找不到 {csv_file}，请先运行 fetch_prices.py 采集数据。")
        return

    # 读取数据
    df = pd.read_csv(csv_file)
    
    # 1. 计算基础成本
    df['total_gas_cost_usdc'] = df['eth_gas_cost_usdc'] + df['arb_gas_cost_usdc']
    
    # 2. 计算最优套利规模和预期利润
    optimal_amounts = []
    max_profits = []
    
    for _, row in df.iterrows():
        if row['eth_price'] > row['arb_price']:
            p_high, l_high = row['eth_price'], row['eth_liquidity']
            p_low, l_low = row['arb_price'], row['arb_liquidity']
        else:
            p_high, l_high = row['arb_price'], row['arb_liquidity']
            p_low, l_low = row['eth_price'], row['eth_liquidity']
            
        opt_x = calculate_optimal_amount(p_high, l_high, p_low, l_low)
        
        # 计算该规模下的总利润: Profit = x * (avg_delta_p) - Gas
        # 平均执行价格约等于 (初始价格 + 边际价格) / 2
        # 简化计算: Profit = x * (Initial_Spread_Net_Fee) - x^2 * (Impact_Factor) - Gas
        f = 0.0005
        b = p_high * (1 - f) - p_low * (1 + f)
        # Impact factor is half of the denominator used for marginal price
        a = (float(p_high**0.5) * (1 - f) / float(l_high)) + (float(p_low**0.5) * (1 + f) / float(l_low))
        
        profit = opt_x * b - (opt_x**2) * a - row['total_gas_cost_usdc']
        
        optimal_amounts.append(opt_x)
        max_profits.append(max(0, profit))

    df['optimal_amount_eth'] = optimal_amounts
    df['max_net_profit_usdc'] = max_profits
    
    # 3. 识别真实的套利机会
    opportunities = df[df['max_net_profit_usdc'] > 0]
    
    print(f"--- 深度套利分析报告 (基于池子流动性) ---")
    print(f"总采集样本数: {len(df)}")
    print(f"发现可盈利机会数: {len(opportunities)}")
    
    # 计算盈亏平衡点 (Break-even Spread)
    # 至少需要覆盖: 0.1% 手续费 + Gas
    avg_price = df['eth_price'].mean()
    break_even_spread = avg_price * 0.001 + (df['total_gas_cost_usdc'].mean())
    print(f"当前市场盈亏平衡价差: {break_even_spread:.4f} USDC (约 {break_even_spread/avg_price*100:.4f}%)")
    print(f"当前最大观测价差: {df['spread'].abs().max():.4f} USDC")

    if len(opportunities) > 0:
        win_rate = (len(opportunities) / len(df)) * 100
        print(f"机会出现频率: {win_rate:.2f}%")
        print(f"平均最优交易规模: {opportunities['optimal_amount_eth'].mean():.4f} ETH")
        print(f"平均最大净利润: {opportunities['max_net_profit_usdc'].mean():.4f} USDC")
        
        best_opp = opportunities.loc[opportunities['max_net_profit_usdc'].idxmax()]
        print(f"\n--- 最佳机会详情 ---")
        print(f"时间: {best_opp['timestamp']}")
        print(f"最优规模: {best_opp['optimal_amount_eth']:.4f} ETH")
        print(f"预期净利润: {best_opp['max_net_profit_usdc']:.4f} USDC")
        print(f"当时价差: {abs(best_opp['spread']):.4f} USDC")
    else:
        print("\n结论: 当前流动性深度下，价差不足以覆盖滑点、手续费和 Gas。")

    # 4. 成本结构分析
    avg_eth_gas = df['eth_gas_cost_usdc'].mean()
    avg_arb_gas = df['arb_gas_cost_usdc'].mean()
    print(f"\n--- 成本结构 ---")
    print(f"平均 Ethereum Gas: {avg_eth_gas:.4f} USDC")
    print(f"平均 Arbitrum Gas: {avg_arb_gas:.4f} USDC")

if __name__ == "__main__":
    analyze_data()
