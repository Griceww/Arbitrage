import os
import time
import pandas as pd
from web3 import Web3
from dotenv import load_dotenv
from decimal import Decimal
from datetime import datetime

# 加载环境变量
load_dotenv()

# Uniswap v3 Pool ABI (包含 slot0 和 liquidity 函数)
MINIMAL_ABI = [
    {
        "inputs": [],
        "name": "slot0",
        "outputs": [
            {"internalType": "uint160", "name": "sqrtPriceX96", "type": "uint160"},
            {"internalType": "int24", "name": "tick", "type": "int24"},
            {"internalType": "uint16", "name": "observationIndex", "type": "uint16"},
            {"internalType": "uint16", "name": "observationCardinality", "type": "uint16"},
            {"internalType": "uint16", "name": "observationCardinalityNext", "type": "uint16"},
            {"internalType": "uint8", "name": "feeProtocol", "type": "uint8"},
            {"internalType": "bool", "name": "unlocked", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "liquidity",
        "outputs": [{"internalType": "uint128", "name": "", "type": "uint128"}],
        "stateMutability": "view",
        "type": "function"
    }
]

# 合约地址 (WETH/USDC 0.05% 池子)
ETH_POOL_ADDRESS = "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"
ARB_POOL_ADDRESS = "0xC6962004f452bE9203591991D15f6b388e09E8D0"

# 估算 Gas 消耗量 (Uniswap v3 Swap 大约消耗 130k-160k Gas)
GAS_LIMIT_ESTIMATE = 150000

def convert_sqrt_price(sqrtPriceX96, token0_decimals, token1_decimals, is_eth=True):
    """将 sqrtPriceX96 转换为人类可读的 USDC/ETH 价格"""
    sqrtPriceX96 = Decimal(sqrtPriceX96)
    p_raw = (sqrtPriceX96 / Decimal(2**96)) ** 2
    
    if is_eth:
        # Ethereum: token0=USDC(6), token1=WETH(18) -> p_raw = WETH/USDC
        # Price = 1/p_raw * 10^(18-6)
        price = (Decimal(1) / p_raw) * Decimal(10**(token1_decimals - token0_decimals))
    else:
        # Arbitrum: token0=WETH(18), token1=USDC(6) -> p_raw = USDC/WETH
        # Price = p_raw * 10^(18-6)
        price = p_raw * Decimal(10**(token0_decimals - token1_decimals))
    return price

def get_gas_cost_in_usdc(w3, gas_price_wei, eth_price_usdc):
    """计算一笔交易的 Gas 成本（以 USDC 为单位）"""
    # Cost in ETH = GasLimit * GasPrice / 10^18
    gas_cost_eth = (Decimal(GAS_LIMIT_ESTIMATE) * Decimal(gas_price_wei)) / Decimal(10**18)
    # Cost in USDC = Cost in ETH * ETH_Price
    return gas_cost_eth * eth_price_usdc

def fetch_and_log_data():
    eth_url = os.getenv("ETH_RPC_URL")
    arb_url = os.getenv("ARB_RPC_URL")
    
    w3_eth = Web3(Web3.HTTPProvider(eth_url))
    w3_arb = Web3(Web3.HTTPProvider(arb_url))

    # 实例化合约
    eth_pool = w3_eth.eth.contract(address=Web3.to_checksum_address(ETH_POOL_ADDRESS), abi=MINIMAL_ABI)
    arb_pool = w3_arb.eth.contract(address=Web3.to_checksum_address(ARB_POOL_ADDRESS), abi=MINIMAL_ABI)

    csv_file = "swaps_raw.csv"

    print(f"开始采集数据... (按 Ctrl+C 停止)")
    print(f"{'Time':<20} | {'Eth Price':<10} | {'Arb Price':<10} | {'Eth Liquidity':<15} | {'Eth Gas (USDC)':<10}")
    print("-" * 95)

    while True:
        try:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 1. 获取价格和流动性
            eth_slot0 = eth_pool.functions.slot0().call()
            eth_price = convert_sqrt_price(eth_slot0[0], 6, 18, is_eth=True)
            eth_liquidity = eth_pool.functions.liquidity().call()
            
            arb_slot0 = arb_pool.functions.slot0().call()
            arb_price = convert_sqrt_price(arb_slot0[0], 18, 6, is_eth=False)
            arb_liquidity = arb_pool.functions.liquidity().call()
            
            # 2. 获取 Gas 价格
            eth_gas_price = w3_eth.eth.gas_price
            arb_gas_price = w3_arb.eth.gas_price
            
            # 3. 计算 Gas 成本 (以 USDC 计价)
            eth_gas_cost_usdc = get_gas_cost_in_usdc(w3_eth, eth_gas_price, eth_price)
            arb_gas_cost_usdc = get_gas_cost_in_usdc(w3_arb, arb_gas_price, arb_price)
            
            spread = eth_price - arb_price
            
            # 打印到控制台
            print(f"{now:<20} | {eth_price:<10.2f} | {arb_price:<10.2f} | {eth_liquidity:<15} | {eth_gas_cost_usdc:<10.2f}")
            
            # 4. 保存到 CSV
            data = {
                "timestamp": [now],
                "eth_price": [float(eth_price)],
                "arb_price": [float(arb_price)],
                "eth_liquidity": [float(eth_liquidity)],
                "arb_liquidity": [float(arb_liquidity)],
                "spread": [float(spread)],
                "eth_gas_price_gwei": [float(Web3.from_wei(eth_gas_price, 'gwei'))],
                "arb_gas_price_gwei": [float(Web3.from_wei(arb_gas_price, 'gwei'))],
                "eth_gas_cost_usdc": [float(eth_gas_cost_usdc)],
                "arb_gas_cost_usdc": [float(arb_gas_cost_usdc)],
                "eth_block": [w3_eth.eth.block_number],
                "arb_block": [w3_arb.eth.block_number]
            }
            
            df = pd.DataFrame(data)
            if not os.path.isfile(csv_file):
                df.to_csv(csv_file, index=False)
            else:
                df.to_csv(csv_file, mode='a', header=False, index=False)
                
        except Exception as e:
            print(f"\n采集出错: {e}")
            
        time.sleep(10) # 每 10 秒采集一次

if __name__ == "__main__":
    fetch_and_log_data()
