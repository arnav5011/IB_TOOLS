from .statement_financials import StatementFinancials
from input_handle.raw_source import RawDataFactory
import pandas as pd
import numpy as np
from abc import ABC, abstractmethod

class BaseCashFlowModel:
    def __init__(self, raw_data, dcf_config):
        self.raw_data = raw_data
        self.statement_financials = StatementFinancials(self.raw_data)
        self.dcf_config = dcf_config
        self.four_year_summary = self.statement_financials.get_last_4_years_summary()
        self.projected_years = self.dcf_config["projection_years"]
    
    @abstractmethod
    def calculate_free_cash_flow(self):
        pass

class FreeCashFlowFirmModel(BaseCashFlowModel):
    def __init__(self, raw_data, dcf_config):
        super().__init__(raw_data, dcf_config)
    
    def _clean_series(self, series: pd.Series):
        series = series.replace(-1, np.nan).interpolate().sort_index()
        return series
    
    def _align_series(self, series_1: pd.Series, series_2: pd.Series):
        combined_index = series_1.index.union(series_2.index)
        series_1 = series_1.reindex(combined_index)
        series_2 = series_2.reindex(combined_index)

        series_1, series_2 = self._clean_series(series_1), self._clean_series(series_2)
        return series_1, series_2
    
    def _get_CAGR(self,revenue_list, years):
        cagr = (revenue_list[-1] / revenue_list[0]) ** (1/(years - 1)) - 1
        print("CAGR: ", cagr)
        return cagr

    def _get_projected_revenue(self):
        four_year_revenue = self.four_year_summary["revenue"]
        four_year_revenue = self._clean_series(four_year_revenue)
        print("Four Year Revenue: ", four_year_revenue)
        if self.dcf_config["revenue_projection_method"] == "CAGR":
            revenue_cagr = self._get_CAGR(four_year_revenue, 4)
            projected_revenue = four_year_revenue.iloc[-1] * (1 + revenue_cagr) ** np.arange(1, self.projected_years + 1)
            print("Projected Revenue (CAGR): ", projected_revenue)
            return projected_revenue
        else:
            raise ValueError("Unsupported revenue projection method")
             
    def _get_projected_depreciation_and_amortization(self, projected_revenue):
        if self.dcf_config["depreciation_amortization_projection_method"] == "Average":
            d_n_a = self.four_year_summary["depreciation_and_amortization"]
            d_n_a = self._clean_series(d_n_a)
            d_n_a, _ = self._align_series(d_n_a, self.four_year_summary["revenue"])
            print("D&A: ", d_n_a)
            d_n_a_mean = d_n_a.mean()
            d_n_a_margin = d_n_a_mean / self.four_year_summary["revenue"].mean()
            print("D&A Margin: ", d_n_a_margin)
            projected_d_n_a = projected_revenue * d_n_a_margin
            print("Projected D&A: ", projected_d_n_a)
            return projected_d_n_a
        else:
            raise ValueError("Unsupported depreciation & amortization projection method")

    def _get_projected_capex(self, projected_revenue):
        if self.dcf_config["capex_projection_method"] == "Average":
            capex = self.four_year_summary["capex"]
            capex = self._clean_series(capex)
            capex, _ = self._align_series(capex, self.four_year_summary["revenue"])
            print("CapEx: ", capex)
            capex_mean = capex.mean()
            capex_margin = capex_mean / self.four_year_summary["revenue"].mean()
            print("CapEx Margin: ", capex_margin)
            projected_capex = projected_revenue * capex_margin
            print("Projected CapEx: ", projected_capex)
            return projected_capex
        else:
            raise ValueError("Unsupported capital expenditure projection method")

    def _get_net_working_capital_change(self, projected_revenue):
        if self.dcf_config["nwc_change_projection_method"] == "Average":
            accounts_receivable = self.four_year_summary["accounts_receivable"]
            accounts_payable_and_accrued_expenses = self.four_year_summary["payables_and_accrued_expenses"]
            inventory = self.four_year_summary["inventory"]

            accounts_receivable = self._clean_series(accounts_receivable)
            accounts_payable_and_accrued_expenses = self._clean_series(accounts_payable_and_accrued_expenses)
            inventory = self._clean_series(inventory)

            accounts_receivable, _ = self._align_series(accounts_receivable, self.four_year_summary["revenue"])
            accounts_payable_and_accrued_expenses, _ = self._align_series(accounts_payable_and_accrued_expenses, self.four_year_summary["revenue"])
            inventory, _ = self._align_series(inventory, self.four_year_summary["revenue"])

            print("Accounts Receivable: ", accounts_receivable)
            print("Accounts Payable and Accrued Expenses: ", accounts_payable_and_accrued_expenses)
            print("Inventory: ", inventory)

            accounts_receivable_mean = accounts_receivable.mean()
            accounts_payable_mean = accounts_payable_and_accrued_expenses.mean()
            inventory_mean = inventory.mean()

            projected_accounts_receivable = projected_revenue * (accounts_receivable_mean / self.four_year_summary["revenue"][-1])
            projected_payable = projected_revenue * (accounts_payable_mean / self.four_year_summary["revenue"][-1])
            projected_inventory = projected_revenue * (inventory_mean / self.four_year_summary["revenue"][-1])

            projected_nwc = projected_accounts_receivable + projected_inventory - projected_payable

            nwc = accounts_receivable + inventory - accounts_payable_and_accrued_expenses
            nwc_change = np.diff(np.insert(projected_nwc, 0, nwc.iloc[-1]))
            return nwc_change
        else:
            raise ValueError("Unsupported net working capital change projection method")

    def _get_tax_rate(self):
        tax_rate = self.four_year_summary["tax_rate"]
        tax_rate = tax_rate.interpolate()   
        print("Tax Rate: ", tax_rate.mean())

        return tax_rate.mean()

    def calculate_free_cash_flow(self):
        # Implement the logic to calculate free cash flow
        projected_revenue = self._get_projected_revenue()
        
        present_ebit = self.four_year_summary["EBIT"][-1]
        ebit_margin = present_ebit / self.four_year_summary["revenue"].mean()
        print("EBIT Margin: ", ebit_margin)
        projected_ebit = projected_revenue * ebit_margin
        print("Projected EBIT: ", projected_ebit)

        projected_d_n_a = self._get_projected_depreciation_and_amortization(projected_revenue)
        projected_capex = self._get_projected_capex(projected_revenue)
        projected_net_nwc = self._get_net_working_capital_change(projected_revenue)
        tax_rate = self._get_tax_rate()

        free_cash_flow = (projected_ebit * (1 - tax_rate) + projected_d_n_a - projected_capex - projected_net_nwc)
        return free_cash_flow

class FreeCashFlowEquityModel(BaseCashFlowModel):
    def __init__(self, raw_data, dcf_config):
        super().__init__(raw_data, dcf_config)

    def calculate_free_cash_flow(self):
        # Implement the logic to calculate free cash flow to equity
        pass

class FreeCashFlowModelFactory:
    @staticmethod
    def create_model(raw_data, dcf_config):
        model_type = dcf_config.get("free_cash_flow_model", "FCFF")
        if model_type == "FCFF":
            return FreeCashFlowFirmModel(raw_data, dcf_config)
        elif model_type == "FCFE":
            return FreeCashFlowEquityModel(raw_data, dcf_config)
        else:
            raise ValueError("Unsupported free cash flow model type")