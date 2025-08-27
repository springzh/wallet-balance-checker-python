import requests
import csv
import json
import time
import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, List, Optional

class WalletBalanceCollector:
    def __init__(self, config_file: str = "config.json"):
        self.config = self.load_config(config_file)
        self.rate_limit_delay = self.config.get("rateLimitDelay", 1000) / 1000  # Convert to seconds
        self.max_retries = self.config.get("maxRetries", 3)
        
    def load_config(self, config_file: str) -> Dict:
        """Load configuration from JSON file and environment variables"""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            print(f"Config file {config_file} not found. Using default configuration.")
            config = {
                "etherscanApiKey": "",
                "rateLimitDelay": 1000,
                "maxRetries": 3,
                "inputFile": "data/wallet_addresses.csv",
                "outputFile": "data/wallet_balances.csv",
                "chains": {
                    "ethereum": {
                        "name": "Ethereum Mainnet",
                        "chainId": 1,
                        "etherscanApiUrl": "https://api.etherscan.io",
                        "nativeToken": {"symbol": "ETH", "decimals": 18},
                        "tokens": [
                            {"symbol": "USDT", "address": "0xdAC17F958D2ee523a2206206994597C13D831ec7", "decimals": 6},
                            {"symbol": "USDC", "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "decimals": 6}
                        ]
                    }
                }
            }
        
        # Load API key from environment variables if not set in config
        if not config.get("etherscanApiKey"):
            config["etherscanApiKey"] = os.environ.get("ETHERSCAN_API_KEY", "")
        
        return config
    
    def read_wallet_addresses(self) -> List[str]:
        """Read wallet addresses from CSV file"""
        addresses = []
        input_file = self.config.get("inputFile", "data/wallet_addresses.csv")
        
        try:
            with open(input_file, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if "wallet_address" in row and row["wallet_address"].strip():
                        addresses.append(row["wallet_address"].strip())
            print(f"Read {len(addresses)} wallet addresses from {input_file}")
            return addresses
        except FileNotFoundError:
            print(f"Input file {input_file} not found.")
            return []
    
    def get_native_balance(self, api_key: str, address: str, chain_id: int, base_url: str) -> Optional[str]:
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
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(api_endpoint, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "1" and data.get("message") == "OK":
                    return data["result"]
                else:
                    print(f"API Error: {data.get('message', 'Unknown error')}")
                    
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            
            return None
    
    def get_token_balance(self, api_key: str, address: str, token_address: str, chain_id: int, base_url: str) -> Optional[str]:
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
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(api_endpoint, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                if data.get("status") == "1" and data.get("message") == "OK":
                    return data["result"]
                else:
                    print(f"API Error: {data.get('message', 'Unknown error')}")
                    
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/{self.max_retries}): {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                    continue
            
            return None
    
    def convert_balance(self, raw_balance: str, decimals: int) -> Decimal:
        """Convert raw balance to decimal format"""
        if not raw_balance:
            return Decimal('0')
        return Decimal(raw_balance) / (10 ** decimals)
    
    def write_balance_data(self, data: List[Dict], output_file: str):
        """Write balance data to CSV file"""
        fieldnames = [
            "wallet_address", "chain_name", "chain_id", "token_symbol",
            "token_address", "balance", "raw_balance", "timestamp"
        ]
        
        # Check if file exists to determine write mode
        file_exists = False
        try:
            with open(output_file, 'r') as f:
                file_exists = True
        except FileNotFoundError:
            pass
        
        with open(output_file, 'a', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerows(data)
    
    def collect_balances(self):
        """Main balance collection process"""
        api_key = self.config.get("etherscanApiKey")
        if not api_key:
            api_key = os.environ.get("ETHERSCAN_API_KEY", "")
            if not api_key:
                api_key = input("Enter your Etherscan API key: ").strip()
            self.config["etherscanApiKey"] = api_key
        
        addresses = self.read_wallet_addresses()
        if not addresses:
            print("No wallet addresses found. Please check your input file.")
            return
        
        chains = self.config.get("chains", {})
        output_file = self.config.get("outputFile", "data/wallet_balances.csv")
        
        total_requests = len(addresses) * sum(1 + len(chain.get("tokens", [])) for chain in chains.values())
        print(f"Starting balance collection for {len(addresses)} addresses across {len(chains)} chains")
        print(f"Estimated total API requests: {total_requests}")
        print(f"Rate limit delay: {self.rate_limit_delay}s between chains")
        
        all_balance_data = []
        
        for i, address in enumerate(addresses, 1):
            print(f"\nProcessing address {i}/{len(addresses)}: {address}")
            
            for chain_name, chain_config in chains.items():
                print(f"  Chain: {chain_config['name']}")
                
                base_url = chain_config["etherscanApiUrl"]
                native_token = chain_config["nativeToken"]
                tokens = chain_config.get("tokens", [])
                
                # Fetch native token balance
                native_balance_raw = self.get_native_balance(api_key, address, chain_config["chainId"], base_url)
                if native_balance_raw is not None:
                    native_balance = self.convert_balance(native_balance_raw, native_token["decimals"])
                    
                    all_balance_data.append({
                        "wallet_address": address,
                        "chain_name": chain_config["name"],
                        "chain_id": chain_config["chainId"],
                        "token_symbol": native_token["symbol"],
                        "token_address": "native",
                        "balance": str(native_balance),
                        "raw_balance": native_balance_raw,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    print(f"    {native_token['symbol']}: {native_balance:.8f}")
                
                # Fetch token balances
                for token in tokens:
                    token_balance_raw = self.get_token_balance(api_key, address, token["address"], chain_config["chainId"], base_url)
                    if token_balance_raw is not None:
                        token_balance = self.convert_balance(token_balance_raw, token["decimals"])
                        
                        all_balance_data.append({
                            "wallet_address": address,
                            "chain_name": chain_config["name"],
                            "chain_id": chain_config["chainId"],
                            "token_symbol": token["symbol"],
                            "token_address": token["address"],
                            "balance": str(token_balance),
                            "raw_balance": token_balance_raw,
                            "timestamp": datetime.now().isoformat()
                        })
                        
                        print(f"    {token['symbol']}: {token_balance:.8f}")
                
                # Rate limiting between chains
                time.sleep(self.rate_limit_delay)
            
            # Write data after each address to prevent data loss
            if all_balance_data:
                self.write_balance_data(all_balance_data, output_file)
                all_balance_data = []
        
        print(f"\nBalance collection complete! Data saved to {output_file}")

def main():
    collector = WalletBalanceCollector()
    collector.collect_balances()

if __name__ == "__main__":
    main()