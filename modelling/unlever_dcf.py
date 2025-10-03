from .cash_flows import FreeCashFlowModelFactory
from input_handle.raw_source import DataSource

class UnleverDCF:
    def __init__(self, raw_data: DataSource, dcf_config: dict):
        self.raw_data = raw_data
        self.dcf_config = dcf_config
        self.cash_flow = FreeCashFlowModelFactory.create_model(raw_data, dcf_config)
        self.future_cash_flows = self.cash_flow.calculate_free_cash_flow()
    
    def _get_market_equity(self):
    # prefer explicit overrides
        if self.raw_data.share_price is not None and self.raw_data.shares_outstanding is not None:
            market_equity = float(self.raw_data.share_price) * float(self.raw_data.shares_outstanding)
        elif self.raw_data.market_cap is not None:
            market_equity = float(self.raw_data.market_cap)
        else:
            raise ValueError("Missing market capitalization / share price / shares outstanding.")
        return market_equity

    
    def _get_wacc(self):
        market_equity = self._get_market_equity()
        total_debt = self.cash_flow.statement_financials.get_last_year_summary().get("total_debt", 0.0)
        
        tax_rate = self.cash_flow.statement_financials.get_last_year_summary().get("tax_rate", 0.0)

        # Cost of equity via CAPM
        beta = self.raw_data.beta if self.raw_data.beta is not None else 1.0
        cost_of_equity = self.raw_data.risk_free_rate + beta * self.raw_data.market_risk_premium

        if total_debt > 0:
            interest_expense = self.cash_flow.statement_financials.get_last_year_summary().get("interest_expense", None)
            if interest_expense and interest_expense > 0:
                kd = float(interest_expense) / float(total_debt)
            else:
                # synthetic spread: risk-free + credit spread (e.g., 2%)
                kd = self.raw_data.risk_free_rate + 0.02
        else:
            kd = 0.0

        kd_after_tax = kd * (1 - tax_rate)

        total_capital = market_equity + total_debt
        if total_capital == 0:
            raise ValueError("Total capital is zero in WACC calculation.")
        wacc = (market_equity / total_capital) * cost_of_equity + (total_debt / total_capital) * kd_after_tax
        return wacc

    def _get_discount_rate(self):
        if self.dcf_config["discount_rate_type"] == "WACC":
            return self._get_wacc()
        else:
            raise ValueError("Unsupported discount rate type")
    
    def _get_gordon_growth_terminal_value(self):
        final_year_cash_flow = self.future_cash_flows[-1]
        perpetuity_growth_rate = self.dcf_config["perpetuity_growth_rate"]
        discount_rate = self._get_discount_rate()
        terminal_value = final_year_cash_flow * (1 + perpetuity_growth_rate) / (discount_rate - perpetuity_growth_rate)
        return terminal_value
    
    def _get_terminal_value(self):
        if self.dcf_config["terminal_value_type"] == "perpetuity":
            return self._get_gordon_growth_terminal_value()
        else:
            raise ValueError("Unsupported terminal value type")
    
    def _calculate_dcf(self, discount_rate, terminal_value):

        dcf_values = []
        for fwd, cash_flow in enumerate(self.future_cash_flows):
            discounted_cash_flow = cash_flow / ((1 + discount_rate) ** (fwd + 1))
            dcf_values.append(discounted_cash_flow)

        discounted_terminal_value = terminal_value / ((1 + discount_rate) ** (len(self.future_cash_flows)))
        valuation = sum(dcf_values) + discounted_terminal_value
        return valuation, dcf_values
    
    def run(self):
        discount_rate = self._get_discount_rate()
        terminal_value = self._get_terminal_value()
        future_cash_flows = self.future_cash_flows
        valuation, discounted_future_cash_flows = self._calculate_dcf(discount_rate, terminal_value)

        return {
            "valuation": valuation,
            "market_equity": self._get_market_equity(),
            "discounted_future_cash_flows": discounted_future_cash_flows,
            "future_cash_flows": future_cash_flows,
            "discount_rate": discount_rate,
            "terminal_value": terminal_value
        }
