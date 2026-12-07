from pydantic import BaseModel, Field


class Citation(BaseModel):
    company: str
    document: str
    page: int
    quote: str


class MetricAssessment(BaseModel):
    value: str = "Not disclosed in retrieved evidence"
    assessment: str = "Insufficient cited information"
    citations: list[Citation] = Field(default_factory=list)


class FinancialInputs(BaseModel):
    """Fixed fields keep the response schema compatible with Gemini structured output."""
    revenue_current: float | None = None
    revenue_prior: float | None = None
    net_profit: float | None = None
    total_debt: float | None = None
    total_equity: float | None = None
    operating_cash_flow: float | None = None
    market_cap: float | None = None
    annual_net_profit: float | None = None


class FinancialRatios(BaseModel):
    revenue_growth: float | None = None
    net_margin: float | None = None
    debt_to_equity: float | None = None
    operating_cash_flow_to_net_profit: float | None = None
    price_to_earnings: float | None = None
    price_to_sales: float | None = None


class CompanyAssessment(BaseModel):
    company: str
    revenue_growth: MetricAssessment
    profitability: MetricAssessment
    debt_financial_health: MetricAssessment
    cash_flow: MetricAssessment
    valuation: MetricAssessment
    business_potential: MetricAssessment
    risk_factors: MetricAssessment
    ipo_proceeds: MetricAssessment
    # Values must be explicitly disclosed in evidence; Python derives ratios from them.
    financial_inputs: FinancialInputs = Field(default_factory=FinancialInputs)
    financial_input_citations: list[Citation] = Field(default_factory=list)
    # Filled by Python after Gemini returns; the model does not calculate ratios.
    ratios: FinancialRatios = Field(default_factory=FinancialRatios)


class ComparisonReport(BaseModel):
    companies: list[CompanyAssessment]
    comparative_risk_analysis: str
    investment_assessment: str
    limitations: list[str] = Field(default_factory=list)

