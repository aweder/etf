def calculate_sentiment_score(
    limit_up_count: int,
    failure_rate: float,
    leader_performance: int,
    follower_count: int
) -> int:
    """
    Calculates the daily market sentiment score based on the provided metrics.
    The rules are based on the "Chao Gu Yang Jia" trading manual, Section 2.2.

    Args:
        limit_up_count: The number of stocks that reached their upper limit price.
        failure_rate: The percentage of stocks that hit the limit but didn't close there.
        leader_performance: An integer representing the main leader's performance.
                            2: Consecutive limit-up.
                            1: Opened from limit-up but closed positive.
                           -2: Major negative day (>5% loss).
                            0: Other cases.
        follower_count: The number of follower stocks that also hit their limit-up.

    Returns:
        An integer score representing the daily market sentiment.
    """
    score = 0

    # 1. Score from Limit-Up Count (涨停家数)
    if limit_up_count > 100:
        score += 2
    elif 50 <= limit_up_count <= 100:
        score += 1
    else: # < 50
        score -= 1

    # 2. Score from Limit-Up Failure Rate (炸板率)
    if failure_rate < 0.20: # < 20%
        score += 2
    elif 0.20 <= failure_rate <= 0.40: # 20% - 40%
        score += 1
    else: # > 40%
        score -= 2

    # 3. Score from Leader Performance (龙头表现)
    score += leader_performance

    # 4. Score from Follower Effect (跟风效应)
    if follower_count > 5:
        score += 1
    elif 2 <= follower_count <= 5:
        score += 0
    else: # < 2
        score -= 1

    return score

def get_trading_action(score: int) -> tuple[str, float]:
    """
    Translates the sentiment score into a trading action and position size advice.
    Based on the "Chao Gu Yang Jia" trading manual, Section 2.2.

    Args:
        score: The daily market sentiment score.

    Returns:
        A tuple containing a string for the recommended action and a float for
        the suggested maximum position size (e.g., ('Aggressive', 1.0)).
    """
    if score >= 8:
        return ("Aggressive", 1.0) # Manual says "full", we can interpret as 100%
    elif 6 <= score <= 7:
        return ("Normal", 0.7) # Not specified, using a reasonable value
    elif 4 <= score <= 5:
        return ("Cautious", 0.5)
    elif 1 <= score <= 3:
        return ("Light", 0.2) # From manual's 0-20% range for retreat period
    else: # <= 0
        return ("Stay Out", 0.0)
