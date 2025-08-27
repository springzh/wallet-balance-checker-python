import requests
import json
import os
from decimal import Decimal

def get_native_balance(api_key, address, chain_id=1):
    """Fetch native token balance using Etherscan API v2"""
    params = {
        "chainid": chain_id,
        "module": "account",
        "action": "balance",
        "address": address,
        "tag": "latest",
        "apikey": api_key
    }
    
    # Use universal v2 API endpoint for all chains
    api_endpoint = "https://api.etherscan.io/v2/api"
    
    try:
        response = requests.get(api_endpoint, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "1" and data.get("message") == "OK":
            return data["result"]
        else:
            print(f"API Error: {data.get('message', 'Unknown error')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}")
        return None

def get_token_balance(api_key, address, token_address, chain_id=1):
    """Fetch ERC20 token balance using Etherscan API v2"""
    params = {
        "chainid": chain_id,
        "module": "account",
        "action": "tokenbalance",
        "contractaddress": token_address,
        "address": address,
        "tag": "latest",
        "apikey": api_key
    }
    
    # Use universal v2 API endpoint for all chains
    api_endpoint = "https://api.etherscan.io/v2/api"
    
    try:
        response = requests.get(api_endpoint, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get("status") == "1" and data.get("message") == "OK":
            return data["result"]
        else:
            print(f"API Error: {data.get('message', 'Unknown error')}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON decode error: {e}")
        return None

def wei_to_eth(wei_balance, decimals=18):
    """Convert wei balance to ETH"""
    if wei_balance is None:
        return None
    return Decimal(wei_balance) / (10 ** decimals)

def main():
    print("Etherscan API Balance Verification Script")
    print("=" * 50)
    
    # Get API key from environment variable or user input
    api_key = os.environ.get("ETHERSCAN_API_KEY", "")
    if not api_key:
        api_key = input("Enter your Etherscan API key: ").strip()
    
    address = input("Enter wallet address to check: ").strip()
    
    print(f"\nChecking balances for address: {address}")
    print("-" * 40)
    
    # Check native ETH balance on Ethereum
    print("Fetching native ETH balance (Ethereum)...")
    eth_balance_wei = get_native_balance(api_key, address, 1)
    
    if eth_balance_wei is not None:
        eth_balance = wei_to_eth(eth_balance_wei)
        print(f"ETH Balance: {eth_balance:.8f} ETH (raw: {eth_balance_wei} wei)")
    else:
        print("Failed to fetch ETH balance")
    
    # Check native ETH balance on Arbitrum
    print("\nFetching native ETH balance (Arbitrum)...")
    arb_eth_balance_wei = get_native_balance(api_key, address, 42161)
    
    if arb_eth_balance_wei is not None:
        arb_eth_balance = wei_to_eth(arb_eth_balance_wei)
        print(f"Arbitrum ETH Balance: {arb_eth_balance:.8f} ETH (raw: {arb_eth_balance_wei} wei)")
    else:
        print("Failed to fetch Arbitrum ETH balance")
    
    # Check USDT balance on Ethereum
    print("\nFetching USDT balance (Ethereum)...")
    usdt_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"  # Mainnet USDT
    usdt_balance_raw = get_token_balance(api_key, address, usdt_address, 1)
    
    if usdt_balance_raw is not None:
        usdt_balance = wei_to_eth(usdt_balance_raw, 6)  # USDT has 6 decimals
        print(f"USDT Balance: {usdt_balance:.6f} USDT (raw: {usdt_balance_raw} units)")
    else:
        print("Failed to fetch USDT balance")
    
    # Check USDT balance on Arbitrum
    print("\nFetching USDT balance (Arbitrum)...")
    arb_usdt_address = "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9"  # Arbitrum USDT
    arb_usdt_balance_raw = get_token_balance(api_key, address, arb_usdt_address, 42161)
    
    if arb_usdt_balance_raw is not None:
        arb_usdt_balance = wei_to_eth(arb_usdt_balance_raw, 6)  # USDT has 6 decimals
        print(f"Arbitrum USDT Balance: {arb_usdt_balance:.6f} USDT (raw: {arb_usdt_balance_raw} units)")
    else:
        print("Failed to fetch Arbitrum USDT balance")
    
    # Check native ETH balance on Base
    print("\nFetching native ETH balance (Base)...")
    base_eth_balance_wei = get_native_balance(api_key, address, 8453)
    
    if base_eth_balance_wei is not None:
        base_eth_balance = wei_to_eth(base_eth_balance_wei)
        print(f"Base ETH Balance: {base_eth_balance:.8f} ETH (raw: {base_eth_balance_wei} wei)")
    else:
        print("Failed to fetch Base ETH balance")
    
    # Check native ETH balance on Optimism
    print("\nFetching native ETH balance (Optimism)...")
    op_eth_balance_wei = get_native_balance(api_key, address, 10)
    
    if op_eth_balance_wei is not None:
        op_eth_balance = wei_to_eth(op_eth_balance_wei)
        print(f"Optimism ETH Balance: {op_eth_balance:.8f} ETH (raw: {op_eth_balance_wei} wei)")
    else:
        print("Failed to fetch Optimism ETH balance")
    
    print("\nVerification complete!")

if __name__ == "__main__":
    main()