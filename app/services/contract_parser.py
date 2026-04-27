def extract_contract_data(raw_data: dict):
    """
    Simule l'extraction de données depuis un PDF ou JSON structuré.
    """
    return {
        "contract_number": raw_data.get("contract_number", "UNKNOWN"),
        "end_date": raw_data.get("end_date"),
        "amount": raw_data.get("amount", 0.0)
    }