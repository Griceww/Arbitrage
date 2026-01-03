import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

POOL_ABI = [
    {"inputs": [], "name": "token0", "outputs": [{"internalType": "address", "name": "", "type": "address"}], "stateMutability": "view", "type": "function"},
    {"inputs": [], "name": "token1", "outputs": [{"internalType": "address", "name": "", "type": "address"}], "stateMutability": "view", "type": "function"}
]

ETH_POOL = "0x88e6a0c2ddd26feeb64f039a2c41296fcb3f5640"
ARB_POOL = "0xC6962004f452bE9203591991D15f6b388e09E8D0"

def check_tokens():
    eth_url = os.getenv("ETH_RPC_URL")
    arb_url = os.getenv("ARB_RPC_URL")
    
    w3_eth = Web3(Web3.HTTPProvider(eth_url))
    w3_arb = Web3(Web3.HTTPProvider(arb_url))
    
    eth_contract = w3_eth.eth.contract(address=Web3.to_checksum_address(ETH_POOL), abi=POOL_ABI)
    arb_contract = w3_arb.eth.contract(address=Web3.to_checksum_address(ARB_POOL), abi=POOL_ABI)
    
    print("Ethereum Pool:")
    print(f"Token0: {eth_contract.functions.token0().call()}")
    print(f"Token1: {eth_contract.functions.token1().call()}")
    
    print("\nArbitrum Pool:")
    print(f"Token0: {arb_contract.functions.token0().call()}")
    print(f"Token1: {arb_contract.functions.token1().call()}")

if __name__ == "__main__":
    check_tokens()
