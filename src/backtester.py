import pandas as pd
from src.technical_analysis import calculate_smas, calculate_macd, calculate_volume_sma, calculate_rs
from src.sentiment import calculate_sentiment_score, get_trading_action
from src.screener import screen_stock

class Backtester:
    """
    A class to run a backtest of the 'Chao Gu Yang Jia' trading strategy.
    """
    def __init__(self, data_path: str, initial_capital: float = 100000.0, benchmark_ticker: str = 'MOCK_300'):
        self.data_path = data_path
        self.initial_capital = initial_capital
        self.benchmark_ticker = benchmark_ticker
        self.cash = initial_capital
        self.positions = {}  # {'TICKER': {'shares': float, 'buy_price': float, 'stop_loss': float}}
        self.portfolio_history = []
        self.trade_log = []
        self.all_data = self._preprocess_data()

    def _preprocess_data(self) -> pd.DataFrame:
        """Loads and calculates all necessary indicators for the data."""
        df = pd.read_csv(self.data_path)
        df['Date'] = pd.to_datetime(df['Date'])

        tickers = [t for t in df['Ticker'].unique() if t != self.benchmark_ticker]
        benchmark_df = df[df['Ticker'] == self.benchmark_ticker].copy()

        processed_dfs = []
        for ticker in tickers:
            stock_df = df[df['Ticker'] == ticker].copy().sort_values('Date').reset_index(drop=True)
            stock_df = calculate_smas(stock_df)
            stock_df = calculate_volume_sma(stock_df)
            stock_df = calculate_macd(stock_df)
            stock_df = calculate_rs(stock_df, benchmark_df)
            processed_dfs.append(stock_df)

        return pd.concat(processed_dfs).sort_values('Date').reset_index(drop=True)

    def _get_sentiment_for_day(self, current_day_data: pd.DataFrame, leader_ticker='MOCK_B'):
        """Simulates and calculates the market sentiment for the current day."""
        # Simulate limit-up count
        daily_returns = current_day_data.set_index('Ticker')['Close'] / current_day_data.set_index('Ticker')['Open'] - 1
        limit_up_count = (daily_returns > 0.095).sum()

        # Simulate failure rate (hardcoded for simplicity)
        failure_rate = 0.25

        # Simulate leader performance
        leader_return = daily_returns.get(leader_ticker, 0)
        if leader_return > 0.095:
            leader_performance = 2 # Consecutive limit-up (simplified)
        elif leader_return > -0.05:
            leader_performance = 1 # Opened from limit but closed positive (simplified)
        else:
            leader_performance = -2 # Major negative day

        # Simulate follower count
        follower_count = limit_up_count - 1 if leader_return > 0.095 and leader_ticker in daily_returns.index else limit_up_count

        score = calculate_sentiment_score(limit_up_count, failure_rate, leader_performance, follower_count)
        return get_trading_action(score)

    def run(self):
        """Runs the backtest from start to finish."""
        dates = self.all_data['Date'].unique()

        for date in dates:
            current_day_data = self.all_data[self.all_data['Date'] == date]
            if current_day_data.empty:
                continue

            # 1. Update portfolio value and apply risk management (sell)
            portfolio_value = self.cash
            positions_to_sell = []
            for ticker, pos in self.positions.items():
                current_price = current_day_data[current_day_data['Ticker'] == ticker]['Close'].iloc[0]
                portfolio_value += pos['shares'] * current_price

                # Risk Management: Check stop loss
                if current_price < pos['stop_loss']:
                    positions_to_sell.append(ticker)
                    self.trade_log.append(f"{date.date()}: SELL {ticker} at {current_price:.2f} (Stop Loss triggered)")

            self.portfolio_history.append({'Date': date, 'Value': portfolio_value})

            # Execute sells
            for ticker in positions_to_sell:
                current_price = current_day_data[current_day_data['Ticker'] == ticker]['Close'].iloc[0]
                self.cash += self.positions[ticker]['shares'] * current_price
                del self.positions[ticker]

            # 2. Assess market sentiment
            action, max_position_size = self._get_sentiment_for_day(current_day_data)

            # 3. Screen for buys
            if action != "Stay Out":
                available_tickers = [t for t in current_day_data['Ticker'].unique() if t not in self.positions]
                for ticker in available_tickers:
                    # Check if we have enough capital allocated for a new position
                    current_stock_capital = portfolio_value - self.cash
                    if (current_stock_capital / portfolio_value) >= max_position_size:
                        break # Cannot allocate more capital to stocks

                    history_df = self.all_data[
                        (self.all_data['Ticker'] == ticker) &
                        (self.all_data['Date'] <= date)
                    ]

                    if screen_stock(history_df):
                        # B-grade certainty buy: 25% of total capital, 5% stop-loss
                        capital_for_trade = self.initial_capital * 0.25
                        current_price = history_df.iloc[-1]['Close']

                        if self.cash >= capital_for_trade:
                            shares_to_buy = capital_for_trade / current_price
                            self.cash -= capital_for_trade
                            self.positions[ticker] = {
                                'shares': shares_to_buy,
                                'buy_price': current_price,
                                'stop_loss': current_price * 0.95 # -5% stop loss for B-grade
                            }
                            self.trade_log.append(f"{date.date()}: BUY {ticker} at {current_price:.2f}")

        self.print_results()
        return self.portfolio_history

    def print_results(self):
        """Prints a summary of the backtest results."""
        final_value = self.portfolio_history[-1]['Value']
        total_return = (final_value / self.initial_capital - 1) * 100

        print("\n--- Backtest Results ---")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")
        print(f"Final Portfolio Value: ${final_value:,.2f}")
        print(f"Total Return: {total_return:.2f}%")
        print(f"Total Trades: {len(self.trade_log)}")
        print("\n--- Trade Log ---")
        for trade in self.trade_log:
            print(trade)
        print("----------------------\n")

if __name__ == '__main__':
    # This allows running the backtester directly for a quick test
    backtester = Backtester(data_path='data/sample_a_share_data.csv')
    backtester.run()
