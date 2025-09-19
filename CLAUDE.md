# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is the **autofib** project - a Fibonacci analysis tool for Solana trading focused on GeckoTerminal API integration. The project is currently in the research/planning phase with comprehensive API documentation for building Fibonacci retracement and extension analysis tools on the Solana blockchain.

## Key Components and Architecture

### API Integration Focus
- **Primary Data Source**: GeckoTerminal API v2 (https://api.geckoterminal.com/api/v2)
- **Target Network**: Solana ecosystem with support for 1,600+ DEXs
- **Rate Limits**: 30 calls/minute (free tier), no authentication required
- **Data Coverage**: Real-time OHLCV data with 6-month historical availability

### Supported Timeframes
- **Minute data**: 1, 5, 15-minute candles for scalping analysis
- **Hour data**: 1, 4, 12-hour candles for swing trading
- **Day data**: Daily candles for long-term Fibonacci retracements

### Key Solana Integration Points
- **DEX Ecosystem**: Raydium (~50.5% market share), Orca, Meteora, Pump.fun, Jupiter
- **Token Standards**: SPL tokens with Base58 encoding
- **Network Performance**: 2-3 second refresh rates, 38.91M+ daily transactions

## Development Considerations

### Data Handling Requirements
- **Precision**: Use string-formatted numbers (not floating-point) for accurate Fibonacci calculations
- **Timestamps**: Unix epoch in seconds, not milliseconds
- **Response Format**: OHLCV arrays in format [timestamp, open, high, low, close, volume]
- **Chronological Order**: Most recent candle first in API responses

### Rate Limiting Strategy
Implement proper rate limiting to stay within 30 calls/minute:
- Cache frequently accessed pool data
- Use batch endpoints for multiple pools (up to 30 addresses per request)
- Implement exponential backoff for failed requests
- Monitor and track API usage per minute

### Pool Selection Criteria
When implementing pool discovery, prioritize:
- High liquidity (`reserve_in_usd`)
- Consistent 24-hour volume (`volume_usd.h24`)
- Established DEX platforms (Raydium, Orca)
- Active transaction counts

### Fibonacci Analysis Implementation
- Support multiple timeframes for different trading strategies
- Handle high volatility common in Solana meme coin ecosystem  
- Implement proper decimal precision for accurate level calculations
- Consider Solana's low-fee, high-throughput characteristics

## Important Token Addresses

### Popular Solana Tokens
- **SOL (Wrapped)**: `So11111111111111111111111111111111111111112`
- **USDC**: `EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v`
- **BONK**: `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`
- **Jupiter (JUP)**: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`

### High-Liquidity Pool Examples
- **SOL/USDC (Orca)**: `FpCMFDFGYotvufJ7HrFHsWEiiQCGbkLCtwHiDnh7o28Q`
- **WIF/SOL (Raydium)**: `EP2ib6dYdEeqD8MfE2ezHCxX3kP3K2eLKkirfPm5eyMx`
- **BONK/SOL (Orca)**: `3ne4mWqdYuNiYrYZC9TrA3FcfuFdErghH97vNPbjicr1`

## Development Commands

### Web Application (HTML/JS/CSS)
```bash
# Install dependencies
npm install

# Start development server with live reload
npm run dev
# or
npm start

# Build the application (static files)
npm run build

# Run tests (currently not implemented)
npm test
```

### Python CLI Tool
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the interactive CLI Fibonacci analyzer
python fib_cli.py

# Run the standalone version
python fib_cli_standalone.py
```

### Development Server
The project uses `live-server` on port 3000 for development. The web app runs entirely client-side with no backend required.

## Implementation Architecture

### Frontend Structure (Web App)
- **index.html**: Single-page application with three-panel layout (left sidebar, chart area, right sidebar)
- **script.js**: Main application logic with AutoFibApp class managing API calls, UI state, and real-time updates
- **styles.css**: Complete UI styling with dark theme, responsive design, and professional trading interface

### Key Frontend Components
- **AutoFibApp Class**: Central application controller handling:
  - API communication with GeckoTerminal and Jupiter APIs
  - Rate limiting (30 calls/minute)
  - Real-time token search and pool discovery
  - Fibonacci level calculation and display
  - Timeframe and DEX selection management

- **Search System**: Dynamic token search with autocomplete, supporting both token symbols and direct address input

- **Chart Integration**: Placeholder for Chart.js integration with Fibonacci overlay system

### Python CLI Architecture
- **FibonacciAnalyzer Class**: Core analysis engine with:
  - Rate-limited API requests (2.1 second intervals)
  - High-precision decimal calculations (28-digit precision)
  - Colorized terminal output with support/resistance level visualization
  - Interactive prompts for token selection and timeframe

### API Integration Patterns
- **Rate Limiting**: Implemented across both web and CLI applications
- **Error Handling**: Comprehensive error handling for network failures and API limits
- **Data Formatting**: String-based number handling to prevent floating-point precision issues
- **Caching Strategy**: Session-based caching for frequently accessed pool data

## Project Status

This project has moved beyond research phase and includes working implementations:

1. **Web Application**: Fully functional UI with real-time API integration
2. **Python CLI**: Interactive command-line tool for Fibonacci analysis
3. **API Integration**: Complete GeckoTerminal and Jupiter API implementation
4. **Rate Limiting**: Production-ready rate limiting implementation
5. **Responsive Design**: Professional trading interface with mobile support

When extending the project, focus on:
- Chart.js integration for visual price data
- Advanced Fibonacci extension calculations
- WebSocket integration for real-time price updates
- Additional technical indicators beyond Fibonacci levels
- Export functionality for analysis results