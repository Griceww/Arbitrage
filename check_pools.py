import os
from web3 import Web3
from dotenv import load_dotenv
import json
from decimal import Decimal

load_dotenv()

ARB_RPC_URL = os.getenv("ARB_RPC_URL")
w3 = Web3(Web3.HTTPProvider(ARB_RPC_URL))

# Uniswap v3 Factory Address
FACTORY_ADDRESS = "0x1F98431c8aD98523631AE4a59f267346ea31F984"
FACTORY_ABI = '[{"inputs":[{"internalType":"address","name":"tokenA","type":"address"},{"internalType":"address","name":"tokenB","type":"address"},{"internalType":"uint24","name":"fee","type":"uint24"}],"name":"getPool","outputs":[{"internalType":"address","name":"pool","type":"address"}],"stateMutability":"view","type":"function"}]'

# Token Addresses on Arbitrum
# WETH (Token0)
TOKEN_A = "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"
# USDC (Token1)
TOKEN_B = "0xaf88d065e77c8cC2239327C5EDb3A432268e5831"

factory_contract = w3.eth.contract(address=FACTORY_ADDRESS, abi=json.loads(FACTORY_ABI))
POOL_ABI = '[{"inputs":[],"name":"liquidity","outputs":[{"internalType":"uint128","name":"","type":"uint128"}],"stateMutability":"view","type":"function"}, {"inputs":[],"name":"slot0","outputs":[{"internalType":"uint160","name":"sqrtPriceX96","type":"uint160"},{"internalType":"int24","name":"tick","type":"int24"},{"internalType":"uint16","name":"observationIndex","type":"uint16"},{"internalType":"uint16","name":"observationCardinality","type":"uint16"},{"internalType":"uint16","name":"observationCardinalityNext","type":"uint16"},{"internalType":"uint8","name":"feeProtocol","type":"uint8"},{"internalType":"bool","name":"unlocked","type":"bool"}],"stateMutability":"view","type":"function"}]'

def calculate_optimal_arb(p_market, p_pool, liquidity, fee_tier):
    """
    计算针对某个特定池子的最优套利
    p_market: 市场公允价格 (我们假设 0.05% 池子的价格是公允价格)
    p_pool: 目标池子的价格
    liquidity: 目标池子的流动性
    fee_tier: 目标池子的费率 (e.g. 0.0001 for 0.01%)
    """
    p_market = Decimal(str(p_market))
    p_pool = Decimal(str(p_pool))
    L = Decimal(str(liquidity))
    fee = Decimal(str(fee_tier))
    
    # 1. 确定方向
    # 如果池子价格 < 市场价格: 买入 ETH (推高池子价格)
    # 如果池子价格 > 市场价格: 卖出 ETH (压低池子价格)
    spread = p_market - p_pool
    
    # 2. 盈亏平衡检查
    # 价差必须覆盖两边的手续费 (假设我们在主池对冲，主池费率 0.05%)
    # 总费率 = 目标池费率 + 主池费率(0.0005)
    total_fee_rate = fee + Decimal("0.0005")
    
    # 简单判断: 价差百分比是否大于总费率
    spread_pct = abs(spread) / p_market
    if spread_pct <= total_fee_rate:
        return 0, 0, 0 # 没机会
        
    # 3. 计算最优量 (简化版: 单边冲击模型)
    # 我们只考虑目标池子的滑点，假设主池流动性无限大(价格不变)
    # 目标: 让池子价格动到 (p_market - fees)
    # Delta SqrtP = Delta y / L
    
    target_price = p_market * (Decimal(1) - total_fee_rate) if spread > 0 else p_market * (Decimal(1) + total_fee_rate)
    
    # 价格变化的根号差
    delta_sqrt_p = abs(target_price.sqrt() - p_pool.sqrt())
    
    # 需要的 ETH 数量 (Delta x)
    # 在 v3 中，x = L * (1/sqrt(P_new) - 1/sqrt(P_old))  (如果买入 ETH)
    # 或者 y = L * (sqrt(P_new) - sqrt(P_old)) (如果卖出 ETH)
    
    # 这里为了简化展示，统一用近似值
    # amount_eth approx = L * delta_sqrt_p / p_pool
    # 注意单位换算: L 是 x96 调整过的吗？不是，L 是原始值。
    # 价格公式: P = (sqrtP / 2^96)^2 * 10^12
    # sqrtP_real = sqrt(P) / 10^6
    # 这是一个复杂的换算，我们用更直观的近似:
    # 滑点 k = amount / L_effective
    
    # 让我们用一个非常保守的线性估算，只为了给用户一个概念
    # 假设每交易 0.01 ETH，价格动多少？
    # 这是一个启发式搜索
    
    best_amount = 0
    max_profit = 0
    
    # 尝试从小额开始: 0.001 ETH 到 10 ETH
    for amount in [0.001, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0]:
        # 模拟交易
        # 成本 = amount * p_pool (近似)
        # 收入 = amount * p_market
        # 手续费 = (amount * p_pool * fee) + (amount * p_market * 0.0005)
        # 滑点惩罚: 交易量越大，平均成交价越差。假设线性滑点，平均价 = (p_start + p_end) / 2
        # 简单滑点模型: impact = (amount / liquidity) * factor
        # 这里的 liquidity 数值很大 (1e18 级别)，直接除可能不对。
        
        # 让我们用最简单的: 
        gross_profit = amount * float(abs(spread))
        fees_cost = amount * float(p_market) * float(total_fee_rate)
        
        # 估算滑点损失 (非常粗略，仅供参考)
        # 经验公式: 0.01% 池子深度极低，0.1 ETH 可能滑点 0.5%
        # 我们用 liquidity 比例来缩放
        # 基准: 1e18 L -> 100 ETH 动 1%
        # 当前 L -> ?
        slippage_loss = 0 
        if liquidity < 1e17: # 极浅
             slippage_loss = gross_profit * (amount * 10) # 惩罚极大
        
        net = gross_profit - fees_cost - slippage_loss
        
        if net > max_profit:
            max_profit = net
            best_amount = amount
            
    return best_amount, max_profit, spread_pct

print(f"Checking pools for WETH/USDC on Arbitrum...")
print(f"Assuming Main Pool (0.05%) is the 'Fair Market Price' for arbitrage reference.")
print(f"Press Ctrl+C to stop scanning.\n")

import datetime
import time

# 优化: 预先获取并缓存池子合约对象，避免每次循环都重复查询 Factory
# 这可以减少 4 次 RPC 调用，显著提升速度
pool_cache = {}
print("正在预加载池子地址以加速扫描...")
fees_config = {
    100: 0.0001,   # 0.01% - 极低费率 (通常是稳定币对，但在非稳定币对中即为"僵尸池")
    500: 0.0005,   # 0.05% - 主流费率 (高流动性)
    3000: 0.003,   # 0.3%  - 标准费率
    10000: 0.01    # 1%    - 高费率 (通常用于低流动性代币，也是潜在的"僵尸池")
}

for fee_tier in fees_config.keys():
    try:
        addr = factory_contract.functions.getPool(TOKEN_A, TOKEN_B, fee_tier).call()
        if addr != "0x0000000000000000000000000000000000000000":
            pool_cache[fee_tier] = w3.eth.contract(address=addr, abi=json.loads(POOL_ABI))
            print(f"  Loaded Pool {fee_tier/10000}%: {addr}")
    except Exception as e:
        print(f"  Failed to load pool {fee_tier}: {e}")

print("预加载完成，开始实时扫描...\n")

while True:
    try:
        loop_start = time.time()
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{current_time}] Scanning pools...", end="", flush=True)

        # 1. 先获取主池 (0.05%) 价格作为基准
        if 500 not in pool_cache:
            print("Error: Main pool not found.")
            time.sleep(5)
            continue

        main_pool = pool_cache[500]
        # 计时 RPC 调用
        t0 = time.time()
        main_slot0 = main_pool.functions.slot0().call()
        t1 = time.time()
        
        main_price = (main_slot0[0] / (2**96)) ** 2 * (10**12)
        
        # 打印延迟信息，帮助用户诊断网络
        print(f" (Main Pool RPC: {t1-t0:.2f}s)")

        found_opportunity = False

        for fee_tier, fee_rate in fees_config.items():
            if fee_tier == 500: continue # 跳过主池自己
            if fee_tier not in pool_cache: continue
            
            try:
                pool_contract = pool_cache[fee_tier]
                
                # 并行获取数据 (虽然 Python 是串行的，但这里分步计时)
                liquidity = pool_contract.functions.liquidity().call()
                slot0 = pool_contract.functions.slot0().call()
                price = (slot0[0] / (2**96)) ** 2 * (10**12)
                
                # 计算套利机会
                amount, profit, spread_pct = calculate_optimal_arb(main_price, price, liquidity, fee_rate)
                
                if profit > 0.05: # 过滤掉微不足道的利润 (比如小于 Gas 费)
                    found_opportunity = True
                    print(f"\n  >>> 发现机会! <<<")
                    print(f"  Pool: {fee_tier/10000}% ({fee_tier})")
                    print(f"  Price: {price:.4f} USDC (Main: {main_price:.4f})")
                    print(f"  Spread: {spread_pct*100:.4f}%")
                    print(f"  建议操作: {'买入 WETH' if price < main_price else '卖出 WETH'}")
                    print(f"  建议数量: {amount} ETH")
                    print(f"  预期净赚: {profit:.4f} USDC")
                    print("-" * 30)
            except Exception as e:
                # print(f"Error: {e}")
                pass
            
            # Add a small delay to avoid rate limiting within the loop
            # time.sleep(0.1) # 既然已经缓存了地址，我们可以尝试稍微快一点
        
        loop_duration = time.time() - loop_start
        # print(f"Loop finished in {loop_duration:.2f}s")

        # Wait before next scan
        time.sleep(5)

    except KeyboardInterrupt:
        print("\nStopping scan...")
        break
    except Exception as e:
        print(f"Scan error: {e}")
        time.sleep(5)
