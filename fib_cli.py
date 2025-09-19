#!/usr/bin/env python3
"""
AutoFib CLI - Fibonacci Retracement Analysis for Solana Tokens
Prompts for token/pool input and timeframe, outputs Fibonacci levels
"""

import requests
import time
import sys
from typing import List, Dict, Tuple, Optional
from decimal import Decimal, getcontext
from colorama import init, Fore, Back, Style

# Initialize colorama for Windows compatibility
init(autoreset=True)

# Set high precision for financial calculations
getcontext().prec = 28

# Color schemes
class Colors:
    # Fibonacci level colors
    SUPPORT = Fore.GREEN + Style.BRIGHT      # Green for support levels (below current)
    RESISTANCE = Fore.RED + Style.BRIGHT     # Red for resistance levels (above current)
    CURRENT = Fore.YELLOW + Style.BRIGHT     # Yellow for current/near levels
    
    # Market cap colors
    MCAP_LOW = Fore.CYAN                     # Cyan for lower market caps
    MCAP_MID = Fore.BLUE + Style.BRIGHT      # Bright blue for mid market caps
    MCAP_HIGH = Fore.MAGENTA + Style.BRIGHT  # Magenta for high market caps
    
    # Headers and info
    HEADER = Fore.WHITE + Style.BRIGHT       # White for headers
    INFO = Fore.BLUE                         # Blue for info text
    SUCCESS = Fore.GREEN                     # Green for success messages
    WARNING = Fore.YELLOW                    # Yellow for warnings
    ERROR = Fore.RED                         # Red for errors
    
    # Reset
    RESET = Style.RESET_ALL

class FibonacciAnalyzer:
    def __init__(self):
        self.base_url = "https://api.geckoterminal.com/api/v2"
        self.session = requests.Session()
        self.last_request_time = 0
        self.min_request_interval = 2.1  # Stay under 30 calls/minute
        
    def rate_limit(self):
        """Ensure we don't exceed rate limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        self.last_request_time = time.time()
    
    def get_token_info(self, token_address: str) -> Dict:
        """Get token information including total supply"""
        self.rate_limit()
        
        url = f"{self.base_url}/networks/solana/tokens/{token_address}"
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.json().get('data', {})
            else:
                print(f"Token info API Error: {response.status_code}")
                return {}
        except Exception as e:
            print(f"Error fetching token info: {e}")
            return {}
    
    def search_pools(self, token_input: str) -> Tuple[List[Dict], str]:
        """Search for pools by token address or symbol, return pools and token address"""
        self.rate_limit()
        
        token_address = None
        
        # Try as token address first
        if len(token_input) > 20:  # Likely a token address
            token_address = token_input
            url = f"{self.base_url}/networks/solana/tokens/{token_input}/pools"
            try:
                response = self.session.get(url, timeout=10)
                if response.status_code == 200:
                    return response.json().get('data', []), token_address
            except:
                pass
        
        # Try searching by symbol
        url = f"{self.base_url}/search/pools"
        params = {'query': token_input, 'network': 'solana'}
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                pools = response.json().get('data', [])
                # Try to extract token address from first pool
                if pools:
                    first_pool = pools[0]
                    relationships = first_pool.get('relationships', {})
                    base_token = relationships.get('base_token', {}).get('data', {})
                    if base_token.get('id'):
                        token_address = base_token['id'].replace('solana_', '')
                return pools, token_address
        except Exception as e:
            print(f"Error searching pools: {e}")
            return [], None
    
    def get_ohlcv_data(self, pool_address: str, timeframe: str = '1h', aggregate: int = 1, limit: int = 1000, invert_for_quote: bool = False) -> List[List]:
        """Get OHLCV data for a pool with proper aggregate parameter and optional inversion for quote token analysis"""
        self.rate_limit()

        # Remove network prefix if present
        if pool_address.startswith('solana_'):
            pool_address = pool_address[7:]

        url = f"{self.base_url}/networks/solana/pools/{pool_address}/ohlcv/{timeframe}"
        params = {
            'aggregate': aggregate,
            'limit': limit,
            'currency': 'usd'
        }
        
        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json().get('data', {})
                ohlcv_list = data.get('attributes', {}).get('ohlcv_list', [])

                # If analyzing quote token, invert all price data
                if invert_for_quote and ohlcv_list:
                    inverted_ohlcv = []
                    for candle in ohlcv_list:
                        if len(candle) >= 6:  # timestamp, open, high, low, close, volume
                            timestamp = candle[0]
                            open_price = float(candle[1])
                            high_price = float(candle[2])
                            low_price = float(candle[3])
                            close_price = float(candle[4])
                            volume = candle[5]

                            # Skip candles with zero prices to avoid division by zero
                            if open_price > 0 and high_price > 0 and low_price > 0 and close_price > 0:
                                # Invert prices: when inverting, high becomes low and low becomes high
                                inverted_open = 1.0 / open_price
                                inverted_high = 1.0 / low_price   # Note: inverted low becomes high
                                inverted_low = 1.0 / high_price   # Note: inverted high becomes low
                                inverted_close = 1.0 / close_price

                                inverted_ohlcv.append([timestamp, inverted_open, inverted_high, inverted_low, inverted_close, volume])

                    return inverted_ohlcv

                return ohlcv_list
            else:
                print(f"API Error: {response.status_code} - {response.text[:200]}")
                return []
        except Exception as e:
            print(f"Error fetching OHLCV data: {e}")
            return []
    
    def calculate_fibonacci_levels(self, high: Decimal, low: Decimal, trend: str = 'uptrend') -> Dict[str, Decimal]:
        """Calculate Fibonacci retracement levels"""
        price_range = high - low
        
        # Standard Fibonacci ratios
        fib_ratios = {
            '0.0%': Decimal('0.0'),
            '23.6%': Decimal('0.236'),
            '38.2%': Decimal('0.382'),
            '50.0%': Decimal('0.5'),
            '61.8%': Decimal('0.618'),
            '78.6%': Decimal('0.786'),
            '100.0%': Decimal('1.0')
        }
        
        levels = {}
        
        if trend == 'uptrend':
            # Retracement from high
            for level_name, ratio in fib_ratios.items():
                levels[level_name] = high - (price_range * ratio)
        else:
            # Extension from low
            for level_name, ratio in fib_ratios.items():
                levels[level_name] = low + (price_range * ratio)
        
        return levels
    
    def calculate_extensions(self, high: Decimal, low: Decimal, current: Decimal) -> Dict[str, Decimal]:
        """Calculate Fibonacci extension levels"""
        price_range = high - low
        
        extension_ratios = {
            '127.2%': Decimal('1.272'),
            '161.8%': Decimal('1.618'),
            '200.0%': Decimal('2.0'),
            '261.8%': Decimal('2.618'),
            '361.8%': Decimal('3.618')
        }
        
        extensions = {}
        for level_name, ratio in extension_ratios.items():
            extensions[level_name] = current + (price_range * ratio)
        
        return extensions

def get_recommended_candles(timeframe: str, aggregate: int, analysis_type: str) -> tuple:
    """Get recommended candle count with explanation based on actual timeframe"""

    # Calculate actual timeframe in minutes
    multipliers = {'minute': 1, 'hour': 60, 'day': 1440}
    actual_minutes = multipliers.get(timeframe, 60) * aggregate

    # Create recommendations based on actual timeframe
    recommendations = {
        1: {  # 1-minute
            'support': (1000, "1000 candles = 16.7 hours of data for short-term bounces"),
            'resistance': (800, "800 candles = 13.3 hours to find recent resistance levels"),
            'auto': (1000, "1000 candles = 16.7 hours for comprehensive 1min analysis")
        },
        5: {  # 5-minute
            'support': (1000, "1000 candles = 3.5 days of data for short-term bounces"),
            'resistance': (600, "600 candles = 2.1 days to find recent resistance levels"),
            'auto': (800, "800 candles = 2.8 days for comprehensive 5min analysis")
        },
        15: {  # 15-minute
            'support': (800, "800 candles = 8.3 days of data for swing bounces"),
            'resistance': (500, "500 candles = 5.2 days to find resistance levels"),
            'auto': (600, "600 candles = 6.25 days for comprehensive 15min analysis")
        },
        60: {  # 1-hour
            'support': (1000, "1000 candles = 41.7 days to find major swing lows"),
            'resistance': (700, "700 candles = 29 days to identify key resistance zones"),
            'auto': (1000, "1000 candles = 41.7 days for complete swing analysis")
        },
        240: {  # 4-hour
            'support': (500, "500 candles = 83 days to find major swing lows"),
            'resistance': (300, "300 candles = 50 days to identify key resistance zones"),
            'auto': (400, "400 candles = 66 days for comprehensive 4h analysis")
        },
        1440: {  # 1-day
            'support': (1000, "1000 candles = 2.7 years to find long-term support"),
            'resistance': (500, "500 candles = 16 months for major resistance levels"),
            'auto': (800, "800 candles = 2.2 years for comprehensive trend analysis")
        }
    }
    
    # Get recommendation based on actual timeframe in minutes
    if actual_minutes in recommendations:
        return recommendations[actual_minutes][analysis_type]

    # Default recommendation for unsupported timeframes
    return 1000, "1000 candles recommended for thorough analysis"

def get_user_input():
    """Get user input for token/pool and timeframe"""
    print(f"{Colors.HEADER}AutoFib CLI - Fibonacci Analysis for Solana{Colors.RESET}")
    print("=" * 50)
    
    # Get token/pool input
    token_input = input(f"\n{Colors.INFO}Enter token symbol, CA, or pool address: {Colors.RESET}").strip()
    if not token_input:
        print(f"{Colors.ERROR}Error: Token input required{Colors.RESET}")
        sys.exit(1)
    
    # Get timeframe
    print(f"\n{Colors.INFO}Available timeframes:{Colors.RESET}")
    print("1. 1m (1 minute)")
    print("2. 5m (5 minutes)")
    print("3. 15m (15 minutes)")
    print("4. 1h (1 hour)")
    print("5. 4h (4 hours)")
    print("6. 1d (1 day)")
    
    timeframe_choice = input(f"\n{Colors.INFO}Select timeframe (1-6): {Colors.RESET}").strip()
    
    # Get analysis type
    print(f"\n{Colors.INFO}Analysis type:{Colors.RESET}")
    print("1. Auto-detect trend")
    print("2. Support levels (bounce hunting)")
    print("3. Resistance levels (breakout targets)")
    
    analysis_choice = input(f"\n{Colors.INFO}Select analysis type (1-3): {Colors.RESET}").strip()
    
    timeframe_config = {
        '1': ('minute', 1),   # 1-minute
        '2': ('minute', 5),   # 5-minute
        '3': ('minute', 15),  # 15-minute
        '4': ('hour', 1),     # 1-hour
        '5': ('hour', 4),     # 4-hour
        '6': ('day', 1)       # 1-day
    }

    timeframe, aggregate = timeframe_config.get(timeframe_choice, ('hour', 1))
    
    analysis_map = {
        '1': 'auto',
        '2': 'support',
        '3': 'resistance'
    }
    
    analysis_type = analysis_map.get(analysis_choice, 'auto')
    
    # Get candle count recommendation
    recommended_candles, explanation = get_recommended_candles(timeframe, aggregate, analysis_type)
    
    print(f"\n{Colors.INFO}Candle Count Recommendation:{Colors.RESET}")
    print(f"{Colors.SUCCESS}Recommended: {recommended_candles} candles{Colors.RESET}")
    print(f"{Colors.INFO}{explanation}{Colors.RESET}")
    
    candle_choice = input(f"\n{Colors.INFO}Use recommended count? (y/n) or enter custom: {Colors.RESET}").strip().lower()
    
    if candle_choice == '' or candle_choice == 'y' or candle_choice == 'yes':
        candle_count = recommended_candles
    elif candle_choice == 'n' or candle_choice == 'no':
        try:
            candle_count = int(input(f"{Colors.INFO}Enter candle count (1-1000): {Colors.RESET}"))
            candle_count = max(1, min(1000, candle_count))  # Clamp between 1-1000
        except ValueError:
            candle_count = recommended_candles
            print(f"{Colors.WARNING}Invalid input, using recommended: {candle_count}{Colors.RESET}")
    else:
        try:
            candle_count = int(candle_choice)
            candle_count = max(1, min(1000, candle_count))  # Clamp between 1-1000
        except ValueError:
            candle_count = recommended_candles
            print(f"{Colors.WARNING}Invalid input, using recommended: {candle_count}{Colors.RESET}")
    
    return token_input, timeframe, aggregate, analysis_type, candle_count

def display_pool_options(pools: List[Dict]) -> Optional[str]:
    """Display pool options and get user selection"""
    if not pools:
        print(f"{Colors.ERROR}No pools found{Colors.RESET}")
        return None
    
    print(f"\n{Colors.SUCCESS}Found {len(pools)} pools:{Colors.RESET}")
    print("-" * 80)
    
    for i, pool in enumerate(pools[:10]):  # Show max 10 pools
        attrs = pool.get('attributes', {})
        name = attrs.get('name', 'Unknown')

        # Extract DEX name from relationships
        dex_info = pool.get('relationships', {}).get('dex', {}).get('data', {})
        dex_id = dex_info.get('id', 'Unknown')

        # Format DEX names properly
        dex_names = {
            'raydium': 'Raydium',
            'raydium-clmm': 'Raydium CLMM',
            'meteora': 'Meteora',
            'meteora-damm-v2': 'Meteora DAMM V2',
            'orca': 'Orca',
            'jupiter': 'Jupiter',
            'pumpfun': 'Pump.fun'
        }
        dex = dex_names.get(dex_id, dex_id.title())

        reserve = attrs.get('reserve_in_usd', '0')
        volume_24h = attrs.get('volume_usd', {}).get('h24', '0')
        
        print(f"{i+1:2d}. {name}")
        print(f"     DEX: {dex} | Reserve: ${float(reserve):,.0f} | 24h Vol: ${float(volume_24h):,.0f}")
    
    while True:
        try:
            choice = input(f"\nSelect pool (1-{min(len(pools), 10)}): ").strip()
            pool_idx = int(choice) - 1
            if 0 <= pool_idx < min(len(pools), 10):
                return pools[pool_idx]['id']
            else:
                print("Invalid selection")
        except ValueError:
            print("Please enter a valid number")

def display_fibonacci_analysis(ohlcv_data: List[List], pool_name: str, timeframe: str, token_info: Dict = None, analysis_type: str = 'auto'):
    """Display Fibonacci analysis results with market cap"""
    if not ohlcv_data:
        print("No price data available")
        return
    
    # Convert to Decimal for precise calculations
    prices = []
    for candle in ohlcv_data:
        high = Decimal(str(candle[2]))
        low = Decimal(str(candle[3]))
        prices.extend([high, low])
    
    if not prices:
        return
    
    period_high = max(prices)
    period_low = min(prices)
    current_price = Decimal(str(ohlcv_data[0][4]))  # Latest close
    
    analyzer = FibonacciAnalyzer()
    
    # Get token data for market cap calculations
    current_fdv = None
    current_price_usd = None
    total_supply = None
    
    if token_info:
        attrs = token_info.get('attributes', {})
        
        # Get FDV and current price from API
        fdv_str = attrs.get('fdv_usd')
        price_str = attrs.get('price_usd')
        total_supply_str = attrs.get('total_supply')
        
        if fdv_str and price_str:
            try:
                current_fdv = Decimal(str(fdv_str))
                current_price_usd = Decimal(str(price_str))
                # Calculate total supply from FDV and price
                total_supply = current_fdv / current_price_usd
            except:
                pass
    
    print(f"\n{Colors.HEADER}Fibonacci Analysis - {pool_name} ({timeframe}){Colors.RESET}")
    print(f"{Colors.INFO}Analyzed {len(ohlcv_data)} candles{Colors.RESET}")
    print("=" * 80)
    print(f"{Colors.INFO}Period High: {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET}")
    print(f"{Colors.INFO}Period Low:  {Colors.SUPPORT}${period_low:.6f}{Colors.RESET}")
    print(f"{Colors.INFO}Current:     {Colors.CURRENT}${current_price:.6f}{Colors.RESET}")
    print(f"{Colors.INFO}Range:       ${period_high - period_low:.6f}{Colors.RESET}")
    
    if current_fdv and total_supply:
        # Use actual FDV from API
        # Color code market cap based on size
        if current_fdv >= 1_000_000_000:
            mcap_color = Colors.MCAP_HIGH
        elif current_fdv >= 100_000_000:
            mcap_color = Colors.MCAP_MID
        else:
            mcap_color = Colors.MCAP_LOW
        
        # Display FDV nicely formatted
        if current_fdv >= 1_000_000_000:
            fdv_display = f"${current_fdv/1_000_000_000:.2f}B"
        elif current_fdv >= 1_000_000:
            fdv_display = f"${current_fdv/1_000_000:.1f}M"
        elif current_fdv >= 1_000:
            fdv_display = f"${current_fdv/1_000:.1f}K"
        else:
            fdv_display = f"${current_fdv:.0f}"
            
        print(f"{Colors.INFO}Current FDV: {mcap_color}{fdv_display}{Colors.RESET}")
        
        if total_supply > 1_000_000_000_000:
            supply_display = f"{total_supply/1_000_000_000_000:.1f}T"
        elif total_supply > 1_000_000_000:
            supply_display = f"{total_supply/1_000_000_000:.1f}B"
        elif total_supply > 1_000_000:
            supply_display = f"{total_supply/1_000_000:.1f}M"
        else:
            supply_display = f"{total_supply:,.0f}"
        print(f"{Colors.INFO}Total Supply: {supply_display}{Colors.RESET}")
    else:
        print(f"{Colors.WARNING}FDV data unavailable{Colors.RESET}")
    
    # Determine trend based on analysis type
    if analysis_type == 'support':
        trend = "support_hunt"  # Always draw from low to high for bounces
        trend_display = "Support Levels (Bounce Zones)"
    elif analysis_type == 'resistance':
        trend = "resistance_hunt"  # Always draw from high to low for targets
        trend_display = "Resistance Levels (Breakout Targets)"
    else:
        # Auto-detect based on current position
        mid_point = (period_high + period_low) / 2
        if current_price > mid_point:
            trend = "uptrend"
            trend_display = "Uptrend Analysis"
        else:
            trend = "downtrend" 
            trend_display = "Downtrend Analysis"
    
    # Color code based on analysis type
    if trend == "support_hunt":
        trend_color = Colors.SUPPORT
    elif trend == "resistance_hunt":
        trend_color = Colors.RESISTANCE
    else:
        trend_color = Colors.SUPPORT if trend == "downtrend" else Colors.RESISTANCE
    
    print(f"\n{Colors.HEADER}Fibonacci Analysis - {trend_color}{trend_display}{Colors.RESET}")

    # Show proper direction for drawing
    if trend == "support_hunt":
        print(f"{Colors.INFO}Drawing from: {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET} {Colors.INFO}down to{Colors.RESET} {Colors.SUPPORT}${period_low:.6f}{Colors.RESET}")
    elif trend == "resistance_hunt":
        print(f"{Colors.INFO}Drawing from: {Colors.SUPPORT}${period_low:.6f}{Colors.RESET} {Colors.INFO}up to{Colors.RESET} {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET}")
    elif trend == "uptrend":
        print(f"{Colors.INFO}Uptrend - Drawing retracements from: {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET} {Colors.INFO}down to{Colors.RESET} {Colors.SUPPORT}${period_low:.6f}{Colors.RESET}")
    elif trend == "downtrend":
        print(f"{Colors.INFO}Downtrend - Drawing bounces from: {Colors.SUPPORT}${period_low:.6f}{Colors.RESET} {Colors.INFO}up to{Colors.RESET} {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET}")
    else:
        print(f"{Colors.INFO}Drawing from: {Colors.SUPPORT}${period_low:.6f}{Colors.RESET} {Colors.INFO}to{Colors.RESET} {Colors.RESISTANCE}${period_high:.6f}{Colors.RESET}")

    if total_supply:
        print("-" * 80)
        print(f"{Colors.HEADER}Level      Price         Market Cap          Direction{Colors.RESET}")
        print("-" * 80)
    else:
        print("-" * 40)

    # Calculate levels based on analysis type
    if trend == "support_hunt":
        # For support analysis: draw from HIGH and subtract to find support levels below
        fib_levels = analyzer.calculate_fibonacci_levels(period_high, period_low, "uptrend")
    elif trend == "resistance_hunt":
        # For resistance analysis: draw from LOW and add to find resistance levels above
        fib_levels = analyzer.calculate_fibonacci_levels(period_high, period_low, "downtrend")
    elif trend == "uptrend":
        # Uptrend: show retracement levels from high (where price might pull back to)
        fib_levels = analyzer.calculate_fibonacci_levels(period_high, period_low, "uptrend")
    elif trend == "downtrend":
        # Downtrend: show bounce levels from low (where price might bounce to)
        fib_levels = analyzer.calculate_fibonacci_levels(period_high, period_low, "downtrend")
    else:
        fib_levels = analyzer.calculate_fibonacci_levels(period_high, period_low, trend)
    
    for level, price in fib_levels.items():
        distance = abs(current_price - price)
        distance_pct = (distance / current_price) * 100
        
        # Determine color based on analysis type and price relationship
        if distance_pct < 1:
            price_color = Colors.CURRENT
            marker = f"{Colors.CURRENT} <- NEAR{Colors.RESET}"
        elif trend == "support_hunt":
            # All levels are potential bounces (green)
            if price > current_price:
                price_color = Colors.SUPPORT
                marker = f"{Colors.SUPPORT} ^ TARGET{Colors.RESET}"
            else:
                price_color = Colors.SUPPORT
                marker = f"{Colors.SUPPORT} v SUPPORT{Colors.RESET}"
        elif trend == "resistance_hunt":
            # All levels are potential resistance (red)
            if price > current_price:
                price_color = Colors.RESISTANCE
                marker = f"{Colors.RESISTANCE} ^ RESISTANCE{Colors.RESET}"
            else:
                price_color = Colors.RESISTANCE
                marker = f"{Colors.RESISTANCE} v PULLBACK{Colors.RESET}"
        else:
            # Auto mode - traditional colors
            if price > current_price:
                price_color = Colors.RESISTANCE
                marker = f"{Colors.RESISTANCE} ^{Colors.RESET}"
            else:
                price_color = Colors.SUPPORT
                marker = f"{Colors.SUPPORT} v{Colors.RESET}"
        
        if current_fdv and current_price_usd:
            # Calculate FDV at this price level
            price_ratio = price / current_price
            projected_fdv = current_fdv * price_ratio
            
            # Color code FDV
            if projected_fdv >= 1_000_000_000:
                fdv_display = f"{Colors.MCAP_HIGH}${projected_fdv/1_000_000_000:.2f}B{Colors.RESET}"
            elif projected_fdv >= 1_000_000:
                fdv_display = f"{Colors.MCAP_MID}${projected_fdv/1_000_000:.1f}M{Colors.RESET}"
            elif projected_fdv >= 1_000:
                fdv_display = f"{Colors.MCAP_LOW}${projected_fdv/1_000:.1f}K{Colors.RESET}"
            else:
                fdv_display = f"{Colors.MCAP_LOW}${projected_fdv:.0f}{Colors.RESET}"
            print(f"{Colors.HEADER}{level:>6}{Colors.RESET} {price_color}${price:.6f}{Colors.RESET}    {fdv_display:>20}    {marker}")
        else:
            print(f"{Colors.HEADER}{level:>6}{Colors.RESET} {price_color}${price:.6f}{Colors.RESET}{marker}")
    
    # Extension levels
    print(f"\n{Colors.HEADER}Fibonacci Extension Levels:{Colors.RESET}")
    if current_fdv and current_price_usd:
        print("-" * 80)
        print(f"{Colors.HEADER}Level      Price         FDV                 % Change{Colors.RESET}")
        print("-" * 80)
    else:
        print("-" * 40)
    
    extensions = analyzer.calculate_extensions(period_high, period_low, current_price)
    
    for level, price in extensions.items():
        distance_pct = ((price - current_price) / current_price) * 100
        
        if current_fdv and current_price_usd:
            # Calculate projected FDV at this price level
            price_ratio = price / current_price
            projected_fdv = current_fdv * price_ratio
            
            if projected_fdv >= 1_000_000_000:
                fdv_display = f"{Colors.MCAP_HIGH}${projected_fdv/1_000_000_000:.2f}B{Colors.RESET}"
            elif projected_fdv >= 1_000_000:
                fdv_display = f"{Colors.MCAP_MID}${projected_fdv/1_000_000:.1f}M{Colors.RESET}"
            elif projected_fdv >= 1_000:
                fdv_display = f"{Colors.MCAP_LOW}${projected_fdv/1_000:.1f}K{Colors.RESET}"
            else:
                fdv_display = f"{Colors.MCAP_LOW}${projected_fdv:.0f}{Colors.RESET}"
            print(f"{Colors.HEADER}{level:>6}{Colors.RESET} {Colors.RESISTANCE}${price:.6f}{Colors.RESET}    {fdv_display:>20}    {Colors.INFO}(+{distance_pct:.1f}%){Colors.RESET}")
        else:
            print(f"{Colors.HEADER}{level:>6}{Colors.RESET} {Colors.RESISTANCE}${price:.6f}{Colors.RESET} {Colors.INFO}(+{distance_pct:.1f}%){Colors.RESET}")

def main():
    """Main CLI function"""
    try:
        token_input, timeframe, aggregate, analysis_type, candle_count = get_user_input()
        
        analyzer = FibonacciAnalyzer()
        
        print(f"\nSearching for pools...")
        pools, token_address = analyzer.search_pools(token_input)
        
        pool_address = display_pool_options(pools)
        if not pool_address:
            sys.exit(1)
        
        # Get pool info for display
        selected_pool = next((p for p in pools if p['id'] == pool_address), None)
        pool_name = selected_pool.get('attributes', {}).get('name', 'Unknown') if selected_pool else 'Unknown'

        # Determine if target token is base or quote in this pool
        target_is_quote = False
        if selected_pool and token_address:
            base_token_id = selected_pool.get('relationships', {}).get('base_token', {}).get('data', {}).get('id', '')
            quote_token_id = selected_pool.get('relationships', {}).get('quote_token', {}).get('data', {}).get('id', '')

            # Check if our target token is the quote token (need to invert analysis)
            if token_address in quote_token_id:
                target_is_quote = True
                print(f"{Colors.INFO}Target token is quote token - inverting analysis to show correct price perspective{Colors.RESET}")
        
        # Get token info for market cap calculations
        token_info = None
        if token_address:
            print(f"Fetching token info...")
            token_info = analyzer.get_token_info(token_address)
        
        # Create display name for timeframe
        timeframe_display = f"{aggregate}{timeframe[0]}" if aggregate > 1 else timeframe
        print(f"\nFetching {timeframe_display} data ({candle_count} candles)...")
        ohlcv_data = analyzer.get_ohlcv_data(pool_address, timeframe, aggregate, candle_count, target_is_quote)
        
        display_fibonacci_analysis(ohlcv_data, pool_name, timeframe_display, token_info, analysis_type)
        
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()