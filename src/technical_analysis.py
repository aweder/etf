import pandas as pd

def calculate_smas(df: pd.DataFrame, windows: list[int] = [5, 10, 20, 60]) -> pd.DataFrame:
    """
    Calculates Simple Moving Averages (SMAs) for given window sizes.

    Args:
        df: DataFrame with a 'Close' column.
        windows: A list of integers representing the window sizes.

    Returns:
        DataFrame with new columns for each SMA.
    """
    for window in windows:
        df[f'SMA_{window}'] = df['Close'].rolling(window=window).mean()
    return df

def calculate_macd(df: pd.DataFrame, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9) -> pd.DataFrame:
    """
    Calculates the Moving Average Convergence Divergence (MACD).

    Args:
        df: DataFrame with a 'Close' column.
        fast_period: The short-term period for the EMA.
        slow_period: The long-term period for the EMA.
        signal_period: The period for the signal line EMA.

    Returns:
        DataFrame with MACD, MACD Signal, and MACD Histogram columns.
    """
    exp1 = df['Close'].ewm(span=fast_period, adjust=False).mean()
    exp2 = df['Close'].ewm(span=slow_period, adjust=False).mean()
    df['MACD'] = exp1 - exp2
    df['MACD_Signal'] = df['MACD'].ewm(span=signal_period, adjust=False).mean()
    df['MACD_Hist'] = df['MACD'] - df['MACD_Signal']
    return df

def calculate_volume_sma(df: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """
    Calculates the Simple Moving Average for Volume.

    Args:
        df: DataFrame with a 'Volume' column.
        window: The window size for the moving average.

    Returns:
        DataFrame with a 'Volume_SMA_5' column.
    """
    df[f'Volume_SMA_{window}'] = df['Volume'].rolling(window=window).mean()
    return df

def calculate_rs(df: pd.DataFrame, benchmark_df: pd.DataFrame, window: int = 20) -> pd.DataFrame:
    """
    Calculates the Relative Strength (RS) of a stock against a benchmark.
    RS is calculated as (Stock Price / Benchmark Price) and then smoothed.
    A common way to implement the RS indicator is to calculate the ratio
    and then calculate a percentile rank of that ratio over a period.
    For simplicity here, we will calculate the ratio and a simple moving average of it.
    The manual asks for RS > 70, implying a 0-100 scale, so we'll use a percentile rank.

    Args:
        df: DataFrame for the stock, must have a 'Close' column.
        benchmark_df: DataFrame for the benchmark, must have a 'Close' column.
        window: The window for calculating the percentile rank.

    Returns:
        DataFrame with an 'RS' column (scaled 0-100).
    """
    # Ensure data is aligned by date
    merged_df = pd.merge(df, benchmark_df, on='Date', suffixes=('_stock', '_benchmark'))

    # Calculate the price ratio
    price_ratio = merged_df['Close_stock'] / merged_df['Close_benchmark']

    # Calculate the percentile rank of the ratio over the window
    # This gives a value from 0 to 1, which we can scale to 0-100
    rs_percentile = price_ratio.rolling(window=window).apply(lambda x: pd.Series(x).rank(pct=True).iloc[-1], raw=False)

    # Add the RS value back to the original dataframe
    df['RS'] = (rs_percentile * 100).round(2)

    return df
