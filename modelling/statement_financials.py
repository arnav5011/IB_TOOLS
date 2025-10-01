from ..input_handle.raw_source import DataSource
from numpy import nan
import numpy as np
from pandas import DataFrame

class BaseFinancials:
    def __init__(self, raw_data: DataSource):
        self.raw_data = raw_data

    def _get_statements_data(self, statement: DataFrame, parameter: str, look_back_period: int = 1):
        if look_back_period < 1:
            raise ValueError("look_back_period must be at least 1")
        
        if statement is None or statement.empty:
            raise ValueError("Data is unavailable.")
        
        if parameter not in statement.index:
            raise ValueError(f"Parameter '{parameter}' not found in statement.")
        
        cols = statement.columns
        data_slice_index = - look_back_period
        try:
            data = statement.loc[parameter, cols[data_slice_index:]]
        except ValueError:
            raise ValueError(f"look_back_period {look_back_period} exceeds available data range.")
        # Replace NaNs with -1
        data = data.replace(np.nan, -1)
        return data

class IncomeStatementFinancials(BaseFinancials):
    def __init__(self, raw_data: DataSource):
        super().__init__(raw_data)
        self.income_statement = self.raw_data.income_statement
        self.quarterly_income_statement = self.raw_data.quarterly_income_statement

    def _get_latest_yearly_revenue(self):
        return self._get_statements_data(self.income_statement, "Total Revenue", look_back_period=1)[0]
    
    def _get_latest_quarterly_revenue(self):
        return self._get_statements_data(self.quarterly_income_statement, "Total Revenue", look_back_period=1)[0]

    def _get_last_4_year_revenue(self):
        return self._get_statements_data(self.income_statement, "Total Revenue", look_back_period=4)
    
    def _get_last_4_quarter_revenue(self):
        return self._get_statements_data(self.quarterly_income_statement, "Total Revenue", look_back_period=4)

    def _get_latest_yearly_EBITDA(self):
        return self._get_statements_data(self.income_statement, "EBITDA", look_back_period=1)[0]

    def _get_latest_quarterly_EBITDA(self):
        return self._get_statements_data(self.quarterly_income_statement, "EBITDA", look_back_period=1)[0]

    def _get_last_4_year_EBITDA(self):
        return self._get_statements_data(self.income_statement, "EBITDA", look_back_period=4)
    
    def _get_last_4_quarter_EBITDA(self):
        return self._get_statements_data(self.quarterly_income_statement, "EBITDA", look_back_period=4)

    def _get_latest_yearly_EBIT(self):
        return self._get_statements_data(self.income_statement, "EBIT", look_back_period=1)[0]

    def _get_latest_quarterly_EBIT(self):
        return self._get_statements_data(self.quarterly_income_statement, "EBIT", look_back_period=1)[0]

    def _get_last_4_year_EBIT(self):
        return self._get_statements_data(self.income_statement, "EBIT", look_back_period=4)

    def _get_last_4_quarter_EBIT(self):
        return self._get_statements_data(self.quarterly_income_statement, "EBIT", look_back_period=4)

    def _get_latest_yearly_net_income(self):
        return self._get_statements_data(self.income_statement, "Net Income", look_back_period=1)[0]
    
    def _get_latest_quarterly_net_income(self):
        return self._get_statements_data(self.quarterly_income_statement, "Net Income", look_back_period=1)[0]
    
    def _get_last_4_year_net_income(self):
        return self._get_statements_data(self.income_statement, "Net Income", look_back_period=4)
    
    def _get_last_4_quarter_net_income(self):
        return self._get_statements_data(self.quarterly_income_statement, "Net Income", look_back_period=4)
    
    def _get_latest_yearly_tax_rate(self):
        tax_provision_latest = self._get_statements_data(self.income_statement, "Tax Provision", look_back_period=1)[0]
        ebt_latest = self._get_statements_data(self.income_statement, "Pretax Income", look_back_period=1)[0]
        return tax_provision_latest / ebt_latest if ebt_latest != 0 else -1
    
    def _get_latest_quarterly_tax_rate(self):
        tax_provision_latest = self._get_statements_data(self.quarterly_income_statement, "Tax Provision", look_back_period=1)[0]
        ebt_latest = self._get_statements_data(self.quarterly_income_statement, "Pretax Income", look_back_period=1)[0]
        return tax_provision_latest / ebt_latest if ebt_latest != 0 else -1
    
    def _get_last_4_year_tax_rate(self):
        tax_provisions = self._get_statements_data(self.income_statement, "Tax Provision", look_back_period=4)
        ebts = self._get_statements_data(self.income_statement, "Pretax Income", look_back_period=4)
        tax_rates = []
        for tax, ebt in zip(tax_provisions, ebts):
            tax_rates.append(tax / ebt if ebt != 0 else -1)
        return tax_rates
    
    def _get_last_4_quarter_tax_rate(self):
        tax_provisions = self._get_statements_data(self.quarterly_income_statement, "Tax Provision", look_back_period=4)
        ebts = self._get_statements_data(self.quarterly_income_statement, "Pretax Income", look_back_period=4)
        tax_rates = []
        for tax, ebt in zip(tax_provisions, ebts):
            tax_rates.append(tax / ebt if ebt != 0 else -1)
        return tax_rates
    
    def get_income_statement_summary(self):
        summary = {
            "revenue": {
                "latest_yearly": self._get_latest_yearly_revenue(),
                "latest_quarterly": self._get_latest_quarterly_revenue(),
                "last_4_years": self._get_last_4_year_revenue(),
                "last_4_quarters": self._get_last_4_quarter_revenue()
            },
            "EBITDA": {
                "latest_yearly": self._get_latest_yearly_EBITDA(),
                "latest_quarterly": self._get_latest_quarterly_EBITDA(),
                "last_4_years": self._get_last_4_year_EBITDA(),
                "last_4_quarters": self._get_last_4_quarter_EBITDA()
            },
            "EBIT": {
                "latest_yearly": self._get_latest_yearly_EBIT(),
                "latest_quarterly": self._get_latest_quarterly_EBIT(),
                "last_4_years": self._get_last_4_year_EBIT(),
                "last_4_quarters": self._get_last_4_quarter_EBIT()
            },
            "net_income": {
                "latest_yearly": self._get_latest_yearly_net_income(),
                "latest_quarterly": self._get_latest_quarterly_net_income(),
                "last_4_years": self._get_last_4_year_net_income(),
                "last_4_quarters": self._get_last_4_quarter_net_income()
            },
            "tax_rate": {
                "latest_yearly": self._get_latest_yearly_tax_rate(),
                "latest_quarterly": self._get_latest_quarterly_tax_rate(),
                "last_4_years": self._get_last_4_year_tax_rate(),
                "last_4_quarters": self._get_last_4_quarter_tax_rate()
            }
        }
        return summary

class CashFlowFinancials(BaseFinancials):
    def __init__(self, raw_data: DataSource):
        super().__init__(raw_data)
        self.cash_flow_statement = self.raw_data.cash_flow_statement
        self.quarterly_cash_flow = self.raw_data.quarterly_cash_flow
    
    def _get_latest_yearly_capex(self):
        return self._get_statements_data(self.cash_flow_statement, "Capital Expenditure", look_back_period=1)[0]
    
    def _get_latest_quarterly_capex(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Capital Expenditure", look_back_period=1)[0]
    
    def _get_last_4_year_capex(self):
        return self._get_statements_data(self.cash_flow_statement, "Capital Expenditure", look_back_period=4)
    
    def _get_last_4_quarter_capex(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Capital Expenditure", look_back_period=4)

    def _get_latest_yearly_depreciation_and_amortization(self):
        return self._get_statements_data(self.cash_flow_statement, "Depreciation And Amortization", look_back_period=1)[0]
    
    def _get_latest_quarterly_depreciation_and_amortization(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Depreciation And Amortization", look_back_period=1)[0]
    
    def _get_last_4_year_depreciation_and_amortization(self):
        return self._get_statements_data(self.cash_flow_statement, "Depreciation And Amortization", look_back_period=4)
    
    def _get_last_4_quarter_depreciation_and_amortization(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Depreciation And Amortization", look_back_period=4)
    
    def _get_latest_yearly_change_in_working_capital(self):
        return self._get_statements_data(self.cash_flow_statement, "Change In Working Capital", look_back_period=1)[0]
    
    def _get_latest_quarterly_change_in_working_capital(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Change In Working Capital", look_back_period=1)[0]
    
    def _get_last_4_year_change_in_working_capital(self):
        return self._get_statements_data(self.cash_flow_statement, "Change In Working Capital", look_back_period=4)
    
    def _get_last_4_quarter_change_in_working_capital(self):
        return self._get_statements_data(self.quarterly_cash_flow, "Change In Working Capital", look_back_period=4)
    
    def get_cash_flow_statement_summary(self):
        summary = {
            "capex": {
                "latest_yearly": self._get_latest_yearly_capex(),
                "latest_quarterly": self._get_latest_quarterly_capex(),
                "last_4_years": self._get_last_4_year_capex(),
                "last_4_quarters": self._get_last_4_quarter_capex()
            },
            "depreciation_and_amortization": {
                "latest_yearly": self._get_latest_yearly_depreciation_and_amortization(),
                "latest_quarterly": self._get_latest_quarterly_depreciation_and_amortization(),
                "last_4_years": self._get_last_4_year_depreciation_and_amortization(),
                "last_4_quarters": self._get_last_4_quarter_depreciation_and_amortization()
            },
            "change_in_working_capital": {
                "latest_yearly": self._get_latest_yearly_change_in_working_capital(),
                "latest_quarterly": self._get_latest_quarterly_change_in_working_capital(),
                "last_4_years": self._get_last_4_year_change_in_working_capital(),
                "last_4_quarters": self._get_last_4_quarter_change_in_working_capital()
            }
        }
        return summary

class BalanceSheetFinancials(BaseFinancials):
    def __init__(self, raw_data: DataSource):
        super().__init__(raw_data)
        self.balance_sheet = self.raw_data.balance_sheet
        self.quarterly_balance_sheet = self.raw_data.quarterly_balance_sheet
    
    def _get_latest_yearly_cash_and_cash_equivalents(self):
        return self._get_statements_data(self.balance_sheet, "Cash And Cash Equivalents", look_back_period=1)[0]
    
    def _get_latest_quarterly_cash_and_cash_equivalents(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Cash And Cash Equivalents", look_back_period=1)[0]

    def _get_last_4_year_cash_and_cash_equivalents(self):
        return self._get_statements_data(self.balance_sheet, "Cash And Cash Equivalents", look_back_period=4)

    def _get_last_4_quarter_cash_and_cash_equivalents(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Cash And Cash Equivalents", look_back_period=4)

    def _get_latest_yearly_total_debt(self):
        return self._get_statements_data(self.balance_sheet, "Total Debt", look_back_period=1)[0]
    
    def _get_latest_quarterly_total_debt(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Total Debt", look_back_period=1)[0]
    
    def _get_last_4_year_total_debt(self):
        return self._get_statements_data(self.balance_sheet, "Total Debt", look_back_period=4)
    
    def _get_last_4_quarter_total_debt(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Total Debt", look_back_period=4)
    
    def _get_latest_yearly_accounts_receivable(self):
        return self._get_statements_data(self.balance_sheet, "Accounts Receivable", look_back_period=1)[0]
    
    def _get_latest_quarterly_accounts_receivable(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Accounts Receivable", look_back_period=1)[0]

    def _get_last_4_year_accounts_receivable(self):
        return self._get_statements_data(self.balance_sheet, "Accounts Receivable", look_back_period=4)

    def _get_last_4_quarter_accounts_receivable(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Accounts Receivable", look_back_period=4)

    def _get_latest_yearly_inventory(self):
        return self._get_statements_data(self.balance_sheet, "Inventory", look_back_period=1)[0]

    def _get_latest_quarterly_inventory(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Inventory", look_back_period=1)[0]

    def _get_last_4_year_inventory(self):
        return self._get_statements_data(self.balance_sheet, "Inventory", look_back_period=4)

    def _get_last_4_quarter_inventory(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Inventory", look_back_period=4)
    
    def _get_latest_yearly_accounts_payable(self):
        return self._get_statements_data(self.balance_sheet, "Accounts Payable", look_back_period=1)[0]

    def _get_latest_quarterly_accounts_payable(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Accounts Payable", look_back_period=1)[0]

    def _get_last_4_year_accounts_payable(self):
        return self._get_statements_data(self.balance_sheet, "Accounts Payable", look_back_period=4)

    def _get_last_4_quarter_accounts_payable(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Accounts Payable", look_back_period=4)

    def _get_latest_yearly_payables_and_accrued_expenses(self):
        return self._get_statements_data(self.balance_sheet, "Payables And Accrued Expenses", look_back_period=1)[0]

    def _get_latest_quarterly_payables_and_accrued_expenses(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Payables And Accrued Expenses", look_back_period=1)[0]

    def _get_last_4_year_payables_and_accrued_expenses(self):
        return self._get_statements_data(self.balance_sheet, "Payables And Accrued Expenses", look_back_period=4)

    def _get_last_4_quarter_payables_and_accrued_expenses(self):
        return self._get_statements_data(self.quarterly_balance_sheet, "Payables And Accrued Expenses", look_back_period=4)

    def get_balance_sheet_summary(self):
        summary = {
            "cash_and_cash_equivalents": {
                "latest_yearly": self._get_latest_yearly_cash_and_cash_equivalents(),
                "latest_quarterly": self._get_latest_quarterly_cash_and_cash_equivalents(),
                "last_4_years": self._get_last_4_year_cash_and_cash_equivalents(),
                "last_4_quarters": self._get_last_4_quarter_cash_and_cash_equivalents()
            },
            "total_debt": {
                "latest_yearly": self._get_latest_yearly_total_debt(),
                "latest_quarterly": self._get_latest_quarterly_total_debt(),
                "last_4_years": self._get_last_4_year_total_debt(),
                "last_4_quarters": self._get_last_4_quarter_total_debt()
            },
            "accounts_receivable": {
                "latest_yearly": self._get_latest_yearly_accounts_receivable(),
                "latest_quarterly": self._get_latest_quarterly_accounts_receivable(),
                "last_4_years": self._get_last_4_year_accounts_receivable(),
                "last_4_quarters": self._get_last_4_quarter_accounts_receivable()
            },
            "inventory": {
                "latest_yearly": self._get_latest_yearly_inventory(),
                "latest_quarterly": self._get_latest_quarterly_inventory(),
                "last_4_years": self._get_last_4_year_inventory(),
                "last_4_quarters": self._get_last_4_quarter_inventory()
            },
            "accounts_payable": {
                "latest_yearly": self._get_latest_yearly_accounts_payable(),
                "latest_quarterly": self._get_latest_quarterly_accounts_payable(),
                "last_4_years": self._get_last_4_year_accounts_payable(),
                "last_4_quarters": self._get_last_4_quarter_accounts_payable()
            },
            "payables_and_accrued_expenses": {
                "latest_yearly": self._get_latest_yearly_payables_and_accrued_expenses(),
                "latest_quarterly": self._get_latest_quarterly_payables_and_accrued_expenses(),
                "last_4_years": self._get_last_4_year_payables_and_accrued_expenses(),
                "last_4_quarters": self._get_last_4_quarter_payables_and_accrued_expenses()
            }
        }
        return summary

class StatementFinancials:
    def __init__(self, raw_data):
        self.raw_data = raw_data
        self.income_statement_financials = IncomeStatementFinancials(self.raw_data)
        self.cash_flow_financials = CashFlowFinancials(self.raw_data)
        self.balance_sheet_financials = BalanceSheetFinancials(self.raw_data)
    
    def get_total_summary(self):
        summary = {}
        summary.update(self.income_statement_financials.get_income_statement_summary())
        summary.update(self.cash_flow_financials.get_cash_flow_statement_summary())
        summary.update(self.balance_sheet_financials.get_balance_sheet_summary())
        return summary

    def get_last_year_summary(self):
        summary = {}
        income_summary = self.income_statement_financials.get_income_statement_summary()
        cash_flow_summary = self.cash_flow_financials.get_cash_flow_statement_summary()
        balance_sheet_summary = self.balance_sheet_financials.get_balance_sheet_summary()
        
        for key, value in income_summary.items():
            summary[key] = value["latest_yearly"]
        
        for key, value in cash_flow_summary.items():
            summary[key] = value["latest_yearly"]
        
        for key, value in balance_sheet_summary.items():
            summary[key] = value["latest_yearly"]
        
        return summary
    
    def get_last_quarter_summary(self):
        summary = {}
        income_summary = self.income_statement_financials.get_income_statement_summary()
        cash_flow_summary = self.cash_flow_financials.get_cash_flow_statement_summary()
        balance_sheet_summary = self.balance_sheet_financials.get_balance_sheet_summary()
        
        for key, value in income_summary.items():
            summary[key] = value["latest_quarterly"]
        
        for key, value in cash_flow_summary.items():
            summary[key] = value["latest_quarterly"]
        
        for key, value in balance_sheet_summary.items():
            summary[key] = value["latest_quarterly"]
        
        return summary
    
    def get_last_4_years_summary(self):
        summary = {}
        income_summary = self.income_statement_financials.get_income_statement_summary()
        cash_flow_summary = self.cash_flow_financials.get_cash_flow_statement_summary()
        balance_sheet_summary = self.balance_sheet_financials.get_balance_sheet_summary()
        
        for key, value in income_summary.items():
            summary[key] = value["last_4_years"]
        
        for key, value in cash_flow_summary.items():
            summary[key] = value["last_4_years"]
        
        for key, value in balance_sheet_summary.items():
            summary[key] = value["last_4_years"]
        
        return summary