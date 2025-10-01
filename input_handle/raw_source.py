import yfinance as yf
from abc import ABC, abstractmethod

class DataSource(ABC):

    @abstractmethod
    def __init__(self, input_config: dict):
        pass

    @property
    @abstractmethod
    def balance_sheet(self):
        pass

    @property
    @abstractmethod
    def cash_flow_statement(self):
        pass

    @property
    @abstractmethod
    def income_statement(self):
        pass

    @property
    @abstractmethod
    def quarterly_balance_sheet(self):
        pass

    @property
    @abstractmethod
    def quarterly_cash_flow(self):
        pass

    @property
    @abstractmethod
    def quarterly_income_statement(self):
        pass

    @property
    @abstractmethod
    def market_cap(self):
        pass

    @property
    @abstractmethod
    def share_price(self):
        pass

    @property
    @abstractmethod
    def shares_outstanding(self):
        pass

    @property
    @abstractmethod
    def beta(self):
        pass

    @property
    @abstractmethod
    def interest_rate(self):
        pass

    @property
    @abstractmethod
    def risk_free_rate(self):
        pass

    @property
    @abstractmethod
    def market_risk_premium(self):
        pass
        
class YfData(DataSource):
    """
    Fetches and stores raw financial and market data from yfinance.
    
    Required in config:
    - company: ticker symbol
    Optional overrides:
    - interest_rate, risk_free_rate, market_risk_premium, market_cap, share_price, shares_outstanding, beta
    """
    def __init__(self, input_config: dict):
        if "company" not in input_config:
            raise ValueError("Missing required config: company")
        self.input_config = input_config

        # Config parameters
        overrides = input_config["yfinance_override"] if "yfinance_override" in input_config else {}
        company = input_config["company"]
        
        # Company Ticker
        self.company = yf.Ticker(company)
        
        # Financial Statements
        self._balance_sheet = self.company.balance_sheet
        self._cash_flow_statement = self.company.cash_flow
        self._income_statement = self.company.income_stmt

        # Quarterly Financial Statements
        self._quarterly_balance_sheet = self.company.quarterly_balance_sheet
        self._quarterly_cash_flow = self.company.quarterly_cash_flow
        self._quarterly_income_statement = self.company.quarterly_income_stmt

        # yfinance info
        info = self.company.info
        print(info["marketCap"])
        # Market data - try to get from yfinance, else from overrides        
        market_cap = overrides["market_cap"] if overrides["market_cap"] is not None else info.get("marketCap", None)
        
        if market_cap is None:
            raise ValueError("Market Cap not found in yfinance data or overrides")
        self._market_cap = market_cap

        share_price = overrides["share_price"] if overrides["share_price"] is not None else info.get("currentPrice", None)
        if share_price is None:
            raise ValueError("Share Price not found in yfinance data or overrides")
        self._share_price = share_price

        shares_outstanding = overrides["shares_outstanding"] if overrides["shares_outstanding"] is not None else info.get("sharesOutstanding", None)
        if shares_outstanding is None:
            raise ValueError("Shares Outstanding not found in yfinance data or overrides")
        self._shares_outstanding = shares_outstanding

        beta = overrides["beta"] if overrides["beta"] is not None else info.get("beta", None)
        if beta is None:
            raise ValueError("Beta not found in yfinance data or overrides")
        self._beta = beta

        # These parameters must be provided in overrides
        interest_rate = overrides["interest_rate"] if overrides["interest_rate"] is not None else None
        if interest_rate is None:
            raise ValueError("Interest Rate not found in overrides")
        self._interest_rate = interest_rate

        risk_free_rate = overrides["risk_free_rate"] if overrides["risk_free_rate"] is not None else None
        if risk_free_rate is None:
            raise ValueError("Risk Free Rate not found in overrides")
        self._risk_free_rate = risk_free_rate

        market_risk_premium = overrides["market_risk_premium"] if overrides["market_risk_premium"] is not None else None
        if market_risk_premium is None:
            raise ValueError("Market Risk Premium not found in overrides")
        self._market_risk_premium = market_risk_premium

    @property
    def balance_sheet(self):
        return self._balance_sheet
    
    @property
    def cash_flow_statement(self):
        return self._cash_flow_statement
    
    @property
    def income_statement(self):
        return self._income_statement
    
    @property
    def quarterly_balance_sheet(self):
        return self._quarterly_balance_sheet
    
    @property
    def quarterly_cash_flow(self):
        return self._quarterly_cash_flow
    
    @property
    def quarterly_income_statement(self):
        return self._quarterly_income_statement
    
    @property
    def market_cap(self):
        return self._market_cap
    
    @property
    def share_price(self):
        return self._share_price
    
    @property
    def shares_outstanding(self):
        return self._shares_outstanding
    
    @property
    def beta(self):
        return self._beta
    
    @property
    def interest_rate(self):
        return self._interest_rate
    
    @property
    def risk_free_rate(self):
        return self._risk_free_rate
    
    @property
    def market_risk_premium(self):
        return self._market_risk_premium


class RawDataFactory:
    valid_data_sources = {
        "yfinance": YfData
    }
    @staticmethod
    def get_raw_data(config):
        data_source = config["input_config"]["data_source"]
        if data_source not in RawDataFactory.valid_data_sources:
            raise ValueError(f"Invalid data source: {data_source}. Valid options are: {list(RawDataFactory.valid_data_sources.keys())}")
        return RawDataFactory.valid_data_sources[data_source](config["input_config"])
    

