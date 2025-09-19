# AutoFib - Fibonacci Analysis CLI for Solana Trading

A command-line tool for Fibonacci retracement and extension analysis on Solana tokens using the GeckoTerminal API.

## Features

- **Multiple Analysis Modes**: Support hunting, resistance targeting, and auto-detection
- **Base/Quote Token Detection**: Automatically handles token position in trading pairs
- **Multiple Timeframes**: 1m, 5m, 15m, 1h, 4h, 1d candles
- **Real-time Data**: Live OHLCV data from GeckoTerminal API
- **Market Cap Analysis**: Shows projected market caps at Fibonacci levels
- **Solana DEX Support**: Raydium, Meteora, Orca, Pump.fun, Jupiter and more

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/fciaf420/autofib.git
   cd autofib
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the CLI**:
   ```bash
   python fib_cli.py
   ```

## Usage

### Quick Start
```bash
python fib_cli.py
```

Enter a token symbol (e.g., "1", "BONK") or token address to analyze.

### Analysis Modes

#### 1. Support Analysis (Bounce Hunting)
- **Purpose**: Find where price might bounce as it falls
- **Direction**: High → Low
- **Use Case**: Looking for buying opportunities

#### 2. Resistance Analysis (Breakout Targets)
- **Purpose**: Find where price might face resistance as it rises
- **Direction**: Low → High
- **Use Case**: Looking for selling opportunities

#### 3. Auto-Detection
- **Uptrend**: Shows retracement levels from high
- **Downtrend**: Shows bounce levels from low

### Example Output
```
Fibonacci Analysis - Support Levels (Bounce Zones)
Drawing from: $0.021106 down to $0.007963
================================================================================
Level      Price         Market Cap          Direction
----------------================================================================
  0.0% $0.021106     $21.1M     ^ TARGET
 23.6% $0.018004     $18.0M     ^ TARGET
 38.2% $0.016085     $16.1M     ^ TARGET
 50.0% $0.014534     $14.5M     ^ TARGET
 61.8% $0.012984     $13.0M     ^ TARGET
 78.6% $0.010776     $10.8M     v SUPPORT
100.0% $0.007963      $8.0M     v SUPPORT
```

## Supported Tokens

### Popular Examples
- **SOL (Wrapped)**: `So11111111111111111111111111111111111111112`
- **USDC**: `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`
- **BONK**: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **Jupiter (JUP)**: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`

## API Information

- **Data Source**: GeckoTerminal API v2
- **Rate Limit**: 30 calls/minute (free tier)
- **Historical Data**: Up to 6 months of OHLCV data
- **Supported DEXs**: 1,600+ DEXs on Solana

## Technical Details

### Fibonacci Levels
- **Standard Ratios**: 0%, 23.6%, 38.2%, 50%, 61.8%, 78.6%, 100%
- **Precision**: Uses Decimal class for accurate financial calculations
- **Inversion Logic**: Handles base vs quote token analysis automatically

### Timeframes
- **Minute**: 1, 5, 15-minute candles for scalping
- **Hour**: 1, 4, 12-hour candles for swing trading
- **Day**: Daily candles for long-term analysis

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Disclaimer

This tool is for educational and analysis purposes only. Not financial advice. Trade at your own risk.