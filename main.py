import json
from input_handle.raw_source import RawDataFactory
from modelling.unlever_dcf import UnleverDCF

def main():
    with open("config.json", "r") as f:
        config = json.load(f)
    
    raw_data = RawDataFactory.get_raw_data(config)
    dcf_model = UnleverDCF(raw_data, config["dcf_config"])
    result = dcf_model.run()
    print("Valuation: ", result["valuation"])
    print("Discounted Future Cash Flows: ", result["discounted_future_cash_flows"])
    print("Future Cash Flows: ", result["future_cash_flows"])
    print("Discount Rate: ", result["discount_rate"])
    print("Terminal Value: ", result["terminal_value"])
    print("Market Equity: ", result["market_equity"])

if __name__ == "__main__":
    main()