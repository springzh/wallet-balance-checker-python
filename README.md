# Wallet Balance Collector (Python)

A Python-based wallet balance collection script that fetches native tokens and ERC20 token balances from multiple EVM blockchains using Etherscan API v2. The collected data is saved to CSV format for further analysis.

## Features

- Supports multiple EVM chains: Ethereum, Arbitrum, Base, and Optimism
- Fetches both native token balances and ERC20 token balances
- Uses Etherscan API v2 with universal endpoint
- Rate limiting and error handling with retry mechanism
- CSV input/output for easy integration with other tools
- Decimal conversion for accurate balance formatting

## Supported Chains

- **Ethereum Mainnet** (Chain ID: 1)
- **Arbitrum One** (Chain ID: 42161) 
- **Base Mainnet** (Chain ID: 8453)
- **OP Mainnet** (Chain ID: 10)

## Installation

1. Clone or download this repository
2. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

1. **Set up environment variables**: Copy `.env.example` to `.env` and add your Etherscan API key:
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API key:
   ```env
   ETHERSCAN_API_KEY=YOUR_ETHERSCAN_API_KEY_HERE
   ```

2. **Configure chains and settings**: The `config.json` file contains chain configurations and settings:
   ```json
   {
     "etherscanApiKey": "",  # Leave empty - API key is loaded from environment
     "rateLimitDelay": 1000,
     "maxRetries": 3,
     "inputFile": "data/wallet_addresses.csv",
     "outputFile": "data/wallet_balances.csv",
     "chains": {
       # Chain configurations...
     }
   }
   ```

3. **Create wallet addresses file**: Create `data/wallet_addresses.csv` with wallet addresses:
   ```csv
   wallet_address
   0x1234567890abcdef1234567890abcdef12345678
   0xabcdef1234567890abcdef1234567890abcdef12
   ```

## Usage

### Verification Script

Test the API connection and check balances for a single address. The script will automatically use the API key from your `.env` file:

```bash
python verify_balance.py
```

### Full Collection Script

Run the complete balance collection for all addresses in the CSV. The script will automatically use the API key from your `.env` file:

```bash
python wallet_balance_collector.py
```

### Alternative: Environment Variable

You can also set the API key as an environment variable directly:

```bash
export ETHERSCAN_API_KEY=YOUR_API_KEY_HERE
python wallet_balance_collector.py
```

## Output Format

The script generates `data/wallet_balances.csv` with the following columns:

- `wallet_address`: Ethereum address
- `chain_name`: Blockchain network name
- `chain_id`: Chain identifier
- `token_symbol`: Token symbol (ETH, USDT, USDC, etc.)
- `token_address`: Token contract address ("native" for native tokens)
- `balance`: Actual token amount with decimals
- `raw_balance`: Raw balance in wei/smallest unit
- `timestamp`: Collection timestamp (ISO format)

## API Requirements

- Etherscan API key (free tier available)
- Internet connection for API calls
- Rate limiting: 1 second delay between chains to respect API limits

## File Structure

```
wallet-balance-checker-python/
├── .env.example             # Environment variables template
├── .gitignore              # Git ignore rules
├── config.json             # Configuration file (chains, settings)
├── verify_balance.py       # Verification script
├── wallet_balance_collector.py  # Main collection script
├── requirements.txt        # Python dependencies
├── data/
│   ├── test_addresses.csv     # Sample/test addresses (tracked in git)
│   ├── wallet_addresses.csv   # Input: wallet addresses (ignored)
│   └── wallet_balances.csv    # Output: collected balances (ignored)
└── README.md               # This file
```

**Note**: The `.env` file (not shown) should be created locally and contains your API key. It is excluded from git for security.

## Error Handling

The script includes comprehensive error handling:
- API failures are logged and the script continues
- Rate limiting with exponential backoff
- Invalid addresses are skipped with warnings
- Network errors are retried up to 3 times
- File I/O errors terminate with clear messages

## Contributing

Feel free to submit issues and enhancement requests!