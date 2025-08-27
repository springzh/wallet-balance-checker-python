# Wallet Balance Collector

## Overview

A TypeScript-based wallet balance collection script that fetches native tokens and ERC20 token balances from multiple EVM blockchains for specified wallet addresses using Etherscan API. The collected data will be saved to CSV format for further analysis.

## Technology Stack & Dependencies

- **Runtime**: Node.js
- **Language**: TypeScript
- **HTTP Client**: axios
- **CSV Processing**: csv-parser, csv-writer
- **Configuration**: JSON config files
- **Data Validation**: Basic type checking

## Architecture

```mermaid
graph TD
    A[CSV Input] --> B[Address Reader]
    B --> C[Configuration Manager]
    C --> D[Chain Iterator]
    D --> E[Balance Fetcher]
    E --> F[Etherscan API]
    F --> G[Data Transformer]
    G --> H[CSV Writer]

    C --> I[Chain Config]
    C --> J[Token Config]

    E --> K[Rate Limiter]
    K --> L[1s Delay]
```

## Component Architecture

### Core Components

#### 1. Configuration Manager
```typescript
interface ChainConfig {
  name: string;
  chainId: number;
  etherscanApiUrl: string;
  nativeToken: {
    symbol: string;
    decimals: number;
  };
  tokens: TokenConfig[];
}

interface TokenConfig {
  symbol: string;
  address: string;
  decimals: number;
}
```

#### 2. Address Reader
- Reads wallet addresses from `data/wallet_addresses.csv`
- Validates address format
- Returns array of valid addresses

#### 3. Balance Fetcher
- Fetches native token balance via Etherscan API
- Fetches ERC20 token balances for specified tokens
- Handles API response parsing and error handling
- Implements rate limiting with 1-second delays

#### 4. Data Transformer
- Converts raw balance values from wei to decimal format
- Applies token decimal places for accurate amounts
- Formats data for CSV output

#### 5. CSV Writer
- Appends new balance data to `data/wallet_balances.csv`
- Creates file if not exists
- Maintains consistent column structure

## Data Models & Schema

### Input Schema (wallet_addresses.csv)
| Column | Type | Description |
|--------|------|-------------|
| wallet_address | string | Ethereum address (0x...) |

### Output Schema (wallet_balances.csv)
| Column | Type | Description |
|--------|------|-------------|
| wallet_address | string | Ethereum address |
| chain_name | string | Blockchain network name |
| chain_id | number | Chain identifier |
| token_symbol | string | Token symbol (ETH, USDT, etc.) |
| token_address | string | Token contract address (native = "native") |
| balance | number | Actual token amount with decimals |
| raw_balance | string | Raw balance in wei/smallest unit |
| timestamp | string | Collection timestamp (ISO format) |

## Business Logic Layer

### Collection Flow

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Reader as Address Reader
    participant Config as Config Manager
    participant Fetcher as Balance Fetcher
    participant API as Etherscan API
    participant Writer as CSV Writer

    Main->>Reader: Load addresses
    Reader->>Main: Return address list
    Main->>Config: Load chain configs

    loop For each address
        loop For each chain
            Main->>Fetcher: Fetch native balance
            Fetcher->>API: Get ETH balance
            API->>Fetcher: Return balance

            loop For each token
                Fetcher->>API: Get token balance
                API->>Fetcher: Return token balance
            end

            Main->>Writer: Append to CSV
            Main->>Main: Wait 1 second
        end
    end
```

### Error Handling Strategy

1. **API Failures**: Log error, continue with next request
2. **Rate Limiting**: Automatic retry with exponential backoff
3. **Invalid Addresses**: Skip and log warning
4. **Network Errors**: Retry up to 3 times
5. **File I/O Errors**: Terminate with clear error message

## API Integration Layer

### Etherscan API Endpoints

#### Native Token Balance
```
GET {baseUrl}/api?module=account&action=balance&address={address}&tag=latest&apikey={apiKey}
```

#### ERC20 Token Balance
```
GET {baseUrl}/api?module=account&action=tokenbalance&contractaddress={tokenAddress}&address={address}&tag=latest&apikey={apiKey}
```

### Supported Networks

| Network | Base URL | Chain ID |
|---------|----------|----------|
| Ethereum Mainnet | https://api.etherscan.io | 1 |
| Arbitrum One | https://api.arbiscan.io | 42161 |
| Base Mainnet | https://api.basescan.org | 8453 |
| OP Mainnet | https://api.optimistic.etherscan.io | 10 |

## Configuration Architecture

### chains.json
```json
{
  "ethereum": {
    "name": "Ethereum Mainnet",
    "chainId": 1,
    "etherscanApiUrl": "https://api.etherscan.io",
    "nativeToken": {
      "symbol": "ETH",
      "decimals": 18
    },
    "tokens": [
      {
        "symbol": "USDT",
        "address": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
        "decimals": 6
      },
      {
        "symbol": "USDC",
        "address": "0xA0b86a33E6e6d44b39c2d17D6b8fcE204b3E8C29",
        "decimals": 6
      }
    ]
  },
  "arbitrum": {
    "name": "Arbitrum One",
    "chainId": 42161,
    "etherscanApiUrl": "https://api.arbiscan.io",
    "nativeToken": {
      "symbol": "ETH",
      "decimals": 18
    },
    "tokens": [
      {
        "symbol": "USDT",
        "address": "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9",
        "decimals": 6
      },
      {
        "symbol": "USDC",
        "address": "0xFF970A61A04b1cA14834A43f5dE4533eBDDB5CC8",
        "decimals": 6
      }
    ]
  }
}
```

### app.config.json
```json
{
  "etherscanApiKey": "YOUR_API_KEY",
  "rateLimitDelay": 1000,
  "maxRetries": 3,
  "inputFile": "data/wallet_addresses.csv",
  "outputFile": "data/wallet_balances.csv"
}
```

## File Structure

```
wallet-balance-checker/
├── src/
│   ├── config/
│   │   ├── chains.json
│   │   └── app.config.json
│   ├── types/
│   │   ├── chain.types.ts
│   │   ├── balance.types.ts
│   │   └── api.types.ts
│   ├── services/
│   │   ├── addressReader.service.ts
│   │   ├── balanceFetcher.service.ts
│   │   ├── csvWriter.service.ts
│   │   └── configManager.service.ts
│   ├── utils/
│   │   ├── rateLimiter.util.ts
│   │   ├── formatter.util.ts
│   │   └── validator.util.ts
│   └── main.ts
├── data/
│   ├── wallet_addresses.csv
│   └── wallet_balances.csv (generated)
├── package.json
├── tsconfig.json
└── README.md
```

## Rate Limiting Strategy

### Implementation Details
1. **Per-Chain Delay**: 1-second delay after completing all token fetches for each chain
2. **API Request Delay**: 100ms between individual API calls within the same chain
3. **Error Recovery**: Exponential backoff on API errors (2s, 4s, 8s)
4. **Burst Protection**: Maximum 5 concurrent requests per chain

### Rate Limiter Component
```typescript
class RateLimiter {
  private lastRequestTime: number = 0;
  private readonly delayMs: number;

  async waitIfNeeded(): Promise<void> {
    const now = Date.now();
    const elapsed = now - this.lastRequestTime;
    if (elapsed < this.delayMs) {
      await new Promise(resolve =>
        setTimeout(resolve, this.delayMs - elapsed)
      );
    }
    this.lastRequestTime = Date.now();
  }
}
```

## Testing Strategy

### Unit Testing Framework
- **Framework**: Jest
- **Coverage Target**: >80%

### Test Categories

#### 1. Service Tests
- Address validation
- API response parsing
- CSV file operations
- Configuration loading

#### 2. Integration Tests
- End-to-end balance collection flow
- Error handling scenarios
- Rate limiting behavior

#### 3. Mock Strategy
- Mock Etherscan API responses
- Mock file system operations
- Simulate network errors and timeouts

### Test Data
```typescript
const mockApiResponses = {
  nativeBalance: {
    status: "1",
    message: "OK",
    result: "1000000000000000000" // 1 ETH in wei
  },
  tokenBalance: {
    status: "1",
    message: "OK",
    result: "1000000" // 1 USDT (6 decimals)
  }
};
```