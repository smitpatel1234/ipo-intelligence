from ipo_intelligence.finance import calculate_ratios


def test_calculate_available_ratios():
    ratios = calculate_ratios({"revenue_current": 150, "revenue_prior": 100,
                               "net_profit": 15, "total_debt": 40, "total_equity": 80,
                               "operating_cash_flow": 20, "market_cap": 300,
                               "annual_net_profit": 15})
    assert ratios["revenue_growth"] == 0.5
    assert ratios["net_margin"] == 0.1
    assert ratios["debt_to_equity"] == 0.5
    assert ratios["operating_cash_flow_to_net_profit"] == 20 / 15
    assert ratios["price_to_earnings"] == 20
    assert ratios["price_to_sales"] == 2


def test_missing_or_zero_denominators_are_not_fabricated():
    ratios = calculate_ratios({"revenue_current": 5, "revenue_prior": 0, "net_profit": 2})
    assert ratios["revenue_growth"] is None
    assert ratios["net_margin"] == 0.4
    assert ratios["price_to_earnings"] is None

