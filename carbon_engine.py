import pandas as pd
import numpy as np

class CarbonEngine:
    def __init__(self):
        # Sample factor data
        self.factors = {
            "Electronics": 250.0, # per unit avg
            "Steel": 1.85,       # per kg
            "Plastic": 2.1,      # per kg
            "Logistics": 0.8,    # per km
            "Energy": 0.45,      # per kWh
            "Services": 5.0      # per hour
        }
        
    def calculate(self, line_items):
        results = []
        total = 0
        for item in line_items:
            cat = item.get('category', 'Services')
            factor = self.factors.get(cat, 2.0)
            qty = float(item.get('quantity', 1.0))
            emissions = qty * factor
            total += emissions
            results.append({**item, "emissions": round(emissions, 2), "factor": factor})
        return results, round(total, 2)

    def get_score(self, emissions, total_cost):
        """Simple benchmarking logic: intensity = emissions / cost"""
        if total_cost <= 0: return "C"
        intensity = emissions / total_cost
        if intensity < 0.1: return "A"
        if intensity < 0.3: return "B"
        if intensity < 0.6: return "C"
        if intensity < 1.0: return "D"
        return "E"

    def get_roi_insight(self, emissions, current_score):
        """Calculates potential savings if upgraded to 'A' score"""
        if current_score == "A": return 0, "Already highly efficient."
        # Hypothetical 40% reduction impact
        reduction = emissions * 0.4
        savings = reduction * 0.05 # Mocked $0.05 saving per kg CO2e in tags/offsets
        return round(savings, 2), f"Potential to save ${round(savings, 2)} in carbon offset costs by switching to low-carbon alternatives."

    def forecast_emissions(self, historical_data):
        """forecast next month based on simple moving average"""
        if len(historical_data) < 2:
            return historical_data[-1] * 1.05 if historical_data else 0
        return np.mean(historical_data[-3:]) * 1.1 # 10% trend growth
