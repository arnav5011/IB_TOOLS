from statement_financials import StatementFinancials
from ..input_handle.raw_source import RawDataFactory
import numpy as np

class UnleveredDCFModel:
    def __init__(self, config):
        self.raw_data = RawDataFactory.get_raw_data(config)
        self.statement_financials = StatementFinancials(self.raw_data)
        self.dcf_config = config["dcf_config"]
        self.four_year_summary = self.statement_financials.get_last_4_years_summary()

        self.projected_years = self.dcf_config["projection_years"]
    
    def calculate_free_cash_flow(self):
        # Implement the logic to calculate free cash flow
         
        self.four_year_revenue = self.four_year_summary["Total Revenue"]
        self.present_ebit = self.four_year_summary["EBIT"][-1]
        
        self.four_year_revenue.interpolate()

        
        if self.dcf_config["revenue_projection_method"] == "CAGR":
            self.revenue_cagr = (self.four_year_revenue.iloc[-1] / self.four_year_revenue.iloc[0]) ** (1/3) - 1
            self.projected_revenue = self.four_year_revenue.iloc[-1] * (1 + self.revenue_cagr) ** np.arange(1, self.projected_years + 1)
        else:
            raise ValueError("Unsupported revenue projection method")
        
        ebit_margin = self.present_ebit / self.four_year_revenue.iloc[-1]
        self.projected_ebit = self.projected_revenue * ebit_margin
        
