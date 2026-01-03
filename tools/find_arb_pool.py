import os
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

FACTORY_ABI = [
    {
        "inputs": [
            {"internalType": "address", "name": "tokenA", "type": "address"},
            {"internalType": "address", "name": "tokenB", "type": "address"},
            {"internalType": "uint24", "name": "fee", "type": "uint24"}
        ],
        "name": "getPool",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    }
]

FACTORY_ADDRESS = "0x1F98431c8aD98523631AE4a59f267346ea31F984"
WETH_ARB = "0x82aF49447D8a07e3bd95BD0d56f35241523fBab1"
USDC_ARB_NATIVE = "0xaf88d065e77c8cC2239327C5EDb3A432268e5831"
USDC_ARB_BRIDGED = "0xFF970A61A04b1CA14834A43f5dE4533eBDDB5CC8"

def find_pool():
    arb_url = os.getenv("ARB_RPC_URL")
    w3 = Web3(Web3.HTTPProvider(arb_url))
    factory = w3.eth.contract(address=Web3.to_checksum_address(FACTORY_ADDRESS), abi=FACTORY_ABI)
    
    pool_native = factory.functions.getPool(
        Web3.to_checksum_address(WETH_ARB), 
        Web3.to_checksum_address(USDC_ARB_NATIVE), 
        500
    ).call()
    pool_bridged = factory.functions.getPool(
        Web3.to_checksum_address(WETH_ARB), 
        Web3.to_checksum_address(USDC_ARB_BRIDGED), 
        500
    ).call()
    
    print(f"Native USDC Pool: {pool_native}")
    print(f"Bridged USDC Pool: {pool_bridged}")

if __name__ == "__main__":
    find_pool()
