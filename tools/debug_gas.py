import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

def check_gas_details():
    eth_url = os.getenv("ETH_RPC_URL")
    w3 = Web3(Web3.HTTPProvider(eth_url))
    
    if not w3.is_connected():
        print("无法连接到 Ethereum")
        return

    # 获取最新区块信息
    block = w3.eth.get_block('latest')
    gas_price = w3.eth.gas_price
    
    print(f"--- Ethereum Gas 诊断 ---")
    print(f"当前区块号: {block['number']}")
    print(f"网络 ID: {w3.eth.chain_id} (1 代表主网)")
    print(f"Base Fee (Gwei): {Web3.from_wei(block.get('baseFeePerGas', 0), 'gwei')}")
    print(f"Suggested Gas Price (Gwei): {Web3.from_wei(gas_price, 'gwei')}")
    
    # 估算一个 Swap 的成本
    gas_limit = 150000
    cost_eth = Web3.from_wei(gas_limit * gas_price, 'ether')
    print(f"估算 Swap 成本 (ETH): {cost_eth}")

if __name__ == "__main__":
    check_gas_details()
