import os
from web3 import Web3
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

def test_connections():
    eth_url = os.getenv("ETH_RPC_URL")
    arb_url = os.getenv("ARB_RPC_URL")
    
    if not eth_url or not arb_url:
        print("错误: 未在 .env 文件中找到 RPC URL")
        return

    # 连接到 Ethereum
    w3_eth = Web3(Web3.HTTPProvider(eth_url))
    # 连接到 Arbitrum
    w3_arb = Web3(Web3.HTTPProvider(arb_url))

    if w3_eth.is_connected():
        print(f"✅ 成功连接到 Ethereum! 区块高度: {w3_eth.eth.block_number}")
    else:
        print("❌ 连接 Ethereum 失败")

    if w3_arb.is_connected():
        print(f"✅ 成功连接到 Arbitrum! 区块高度: {w3_arb.eth.block_number}")
    else:
        print("❌ 连接 Arbitrum 失败")

if __name__ == "__main__":
    test_connections()
