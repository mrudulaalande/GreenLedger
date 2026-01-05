import google.generativeai as genai
import os
import json
import time
from dotenv import load_dotenv

load_dotenv()

class InvoiceAI:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

    def analyze_invoice(self, file_content, mime_type):
        if not self.model:
            return self._get_fallback_data()

        prompt = """
        You are an expert climate-tech data scientist. Extract data from this invoice.
        Normalize product names and categorize into: Electronics, Steel, Plastic, Logistics, Energy, Services.
        
        Output ONLY valid JSON:
        {
          "supplier_name": "...",
          "invoice_date": "YYYY-MM-DD",
          "total_amount": 0.0,
          "line_items": [
            {
              "product_or_service": "...",
              "category": "...",
              "quantity": 0.0,
              "unit": "kg/Unit/kWh/km/Hour",
              "price": 0.0
            }
          ]
        }
        
        Rules:
        - If quantity missing, use 1.0.
        - Ensure category is one of the 6 listed.
        - Product name should be concise.
        """
        
        for attempt in range(2):
            try:
                response = self.model.generate_content([
                    prompt,
                    {"mime_type": mime_type, "data": file_content}
                ])
                text = response.text
                if "```json" in text:
                    text = text.split("```json")[1].split("```")[0].strip()
                elif "```" in text:
                    text = text.split("```")[1].split("```")[0].strip()
                return json.loads(text)
            except Exception as e:
                if attempt == 1: return self._get_fallback_data()
                time.sleep(1)

    def _get_fallback_data(self):
        return {
            "supplier_name": "Mock Supplier Ltd",
            "invoice_date": "2024-05-20",
            "total_amount": 1250.0,
            "line_items": [
                {"product_or_service": "Carbon Steel Pipes", "category": "Steel", "quantity": 100.0, "unit": "kg", "price": 800.0},
                {"product_or_service": "Truck Logistics", "category": "Logistics", "quantity": 50.0, "unit": "km", "price": 450.0}
            ]
        }
