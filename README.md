# GreenLedger Enterprise 🌿

A full-stack Scope 3 Carbon Intelligence platform for hackathons and enterprises.

## 🚀 Enterprise Features

1.  **Multi-Tenant Auth**: Direct company registration and user login with password hashing (Bcrypt).
2.  **Persistent SQLite DB**: Stores companies, users, invoices, line items, and supplier scores.
3.  **AI Data Pipeline**: Gemini-1.5-Flash extraction with enterprise JSON normalization.
4.  **Carbon Engine v2**:
    *   **Benchmarking**: Intensity-based scoring (Emissions / Spend).
    *   **ROI Calculator**: Financial modeling of carbon reductions.
    *   **Forecasting**: Predictive analysis of future emissions trends.
5.  **Smart Dashboard**: Real-time KPI cards, interactive Trend Lines, and Supplier Heatmaps.

## 🛠 Tech Stack
-   **Streamlit**: UI & Routing.
-   **SQLAlchemy**: Database ORM (SQLite).
-   **Google Gemini**: AI Extraction & Categorization.
-   **Plotly**: Interactive visual analytics.
-   **Bcrypt**: Secure authentication.

## 🏃 Run the App

### 1. Configure
Create a `.env` file and add:
```
GOOGLE_API_KEY=your_key_here
```

### 2. Install
```powershell
pip install -r requirements.txt
```

### 3. Launch
```powershell
streamlit run app.py
```

## 🧠 System Flow
1. **Register/Login**: Secure access controls.
2. **Ingest**: Upload an invoice. AI extracts data ➔ Carbon engine maps intensity ➔ DB persists all entries.
3. **Analyze**: Dashboard pulls DB data for historic trends & supplier benchmarking.
4. **Predict**: Forecast module identifies future risks based on growth trends.
