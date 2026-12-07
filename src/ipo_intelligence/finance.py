try:
    import pandas as pd
except ImportError:  # Enables isolated arithmetic checks in minimal/offline environments.
    pd = None


def calculate_ratios(financials: dict[str, float | None]) -> dict[str, float | None]:
    """Compute only ratios whose required values are present and denominators nonzero."""
    values = pd.Series(financials, dtype="float64") if pd is not None else financials
    def missing(value: float | None) -> bool:
        return value is None or (pd is not None and bool(pd.isna(value)))
    def ratio(numerator: str, denominator: str) -> float | None:
        n, d = values.get(numerator), values.get(denominator)
        if missing(n) or missing(d) or d == 0:
            return None
        return float(n / d)
    revenue_growth = None
    current, prior = values.get("revenue_current"), values.get("revenue_prior")
    if not missing(current) and not missing(prior) and prior != 0:
        revenue_growth = float(current / prior - 1)
    return {
        "revenue_growth": revenue_growth,
        "net_margin": ratio("net_profit", "revenue_current"),
        "debt_to_equity": ratio("total_debt", "total_equity"),
        "operating_cash_flow_to_net_profit": ratio("operating_cash_flow", "net_profit"),
        "price_to_earnings": ratio("market_cap", "annual_net_profit"),
        "price_to_sales": ratio("market_cap", "revenue_current"),
    }

