import pandas as pd

def screen_stock(stock_df: pd.DataFrame) -> bool:
    """
    Screens a single stock based on the technical confirmation checklist.
    This function assumes the input DataFrame has all necessary technical
    indicators pre-calculated and is sorted by date.

    Args:
        stock_df: A pandas DataFrame for a single stock, with columns for
                  Close, SMAs, Volume, Volume_SMA_5, MACD, MACD_Signal, and RS.

    Returns:
        True if the stock passes the screening criteria on the most recent day,
        False otherwise.
    """
    if len(stock_df) < 2:
        # Not enough data to perform checks
        return False

    # Get the latest two rows of data
    latest = stock_df.iloc[-1]
    previous = stock_df.iloc[-2]

    # --- Rule 1: Moving Averages ---
    # Check for bullish alignment (5 > 10 > 20) OR a breakout above a key MA (60)
    ma_bullish_alignment = (
        latest.get('SMA_5', 0) > latest.get('SMA_10', 0) and
        latest.get('SMA_10', 0) > latest.get('SMA_20', 0)
    )
    ma_breakout = (
        latest['Close'] > latest.get('SMA_60', float('inf')) and
        previous['Close'] < previous.get('SMA_60', float('inf'))
    )
    ma_ok = ma_bullish_alignment or ma_breakout
    if pd.isna(ma_ok): ma_ok = False


    # --- Rule 2: Volume ---
    # Volume is at least 1.5x the 5-day average volume
    volume_ok = latest['Volume'] > 1.5 * latest.get('Volume_SMA_5', float('inf'))
    if pd.isna(volume_ok): volume_ok = False


    # --- Rule 3: MACD ---
    # MACD is above the zero line OR a golden cross just occurred
    macd_above_zero = latest['MACD'] > 0
    macd_golden_cross = (
        latest['MACD'] > latest['MACD_Signal'] and
        previous['MACD'] < previous['MACD_Signal']
    )
    macd_ok = macd_above_zero or macd_golden_cross
    if pd.isna(macd_ok): macd_ok = False


    # --- Rule 4: Relative Strength (RS) ---
    # RS indicator is greater than 70
    rs_ok = latest['RS'] > 70
    if pd.isna(rs_ok): rs_ok = False


    # All criteria must be met
    return ma_ok and volume_ok and macd_ok and rs_ok
