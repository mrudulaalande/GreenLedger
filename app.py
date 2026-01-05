import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from datetime import datetime
from PIL import Image
from database_models import get_session, User, Company, Invoice, Supplier, hash_password, check_password
from ai_engine import InvoiceAI
from carbon_engine import CarbonEngine
from sqlalchemy import func

# Page Config
st.set_page_config(page_title="GreenLedger Enterprise", page_icon="🌿", layout="wide")

import base64

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def set_png_as_page_bg(bin_file):
    bin_str = get_base64_of_bin_file(bin_file)
    page_bg_img = f'''
    <style>
    .stApp {{
        background-image: url("data:image/png;base64,{bin_str}");
        background-size: cover;
        background-attachment: fixed;
    }}
    
    /* Overlay to ensure readability */
    .stApp::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(0, 0, 0, 0.4); /* Darken for contrast */
        z-index: -1;
    }}

    /* Hide Streamlit Header and Footer */
    [data-testid="stHeader"], .stAppHeader, footer {{
        display: none !important;
    }}

    /* Force ALL main content text to be White */
    .main, .stApp, .stMarkdown, p, h1, h2, h3, h4, h5, h6, span, label, .stTabs [data-baseweb="tab"] p {{
        color: #ffffff !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.8);
    }}

    /* Sidebar Glassmorphism */
    [data-testid="stSidebar"] {{ 
        background-color: rgba(0, 0, 0, 0.3) !important; 
        backdrop-filter: blur(15px);
        border-right: 1px solid rgba(255, 255, 255, 0.1); 
    }}
    
    [data-testid="stSidebar"] * {{ 
        color: #ffffff !important; 
    }}

    .kpi-card {{ 
        background: rgba(255, 255, 255, 0.1); 
        backdrop-filter: blur(10px);
        padding: 24px; 
        border-radius: 12px; 
        border: 1px solid rgba(255, 255, 255, 0.2); 
        text-align: center; 
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
    }}
    
    .kpi-card h3, .kpi-card p, .kpi-card div {{
        color: #ffffff !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.5) !important;
    }}
    
    .kpi-value {{ 
        font-size: 2.4rem; 
        font-weight: 800; 
        color: #63ff8d !important; /* Bright green for translucent background */
    }}

    .stApp {{
        padding-top: 2rem !important;
    }}

    .sidebar-logo {{
        display: flex;
        flex-direction: column;
        align-items: center;
        margin-bottom: 2rem;
    }}

    .sidebar-logo img {{
        width: 120px;
        margin-bottom: 0.5rem;
    }}

    .sidebar-logo h3 {{
        font-size: 1.8rem !important;
        font-weight: 800 !important;
        color: #63ff8d !important;
        margin-top: 0 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5) !important;
    }}
    </style>
    '''
    st.markdown(page_bg_img, unsafe_allow_html=True)

set_png_as_page_bg('bg.png')

st.markdown("""
<script>
    const cursor = { x: 0, y: 0 };
    let isHovering = false;
    
    document.addEventListener('mousemove', (e) => {
        cursor.x = e.clientX;
        cursor.y = e.clientY;
        
        const target = e.target;
        isHovering = (target.tagName === 'BUTTON' || target.tagName === 'A' || target.closest('.stButton') || target.closest('[data-baseweb="tab"]'));
        
        if (Math.random() > 0.7) {
            const p = document.createElement('div');
            p.className = 'cursor-leaf' + (isHovering ? ' cursor-hover' : '');
            p.style.left = (cursor.x - 6) + 'px';
            p.style.top = (cursor.y - 6) + 'px';
            document.body.appendChild(p);
            
            setTimeout(() => {
                p.style.opacity = '0';
                p.style.transform = `translateY(${isHovering ? -30 : 20}px) rotate(${isHovering ? 90 : 45}deg)`;
                setTimeout(() => p.remove(), 600);
            }, 50);
        }
    });
</script>
""", unsafe_allow_html=True)

# Initialize Session
if 'authenticated' not in st.session_state: st.session_state.authenticated = False
if 'user_id' not in st.session_state: st.session_state.user_id = None
if 'company_id' not in st.session_state: st.session_state.company_id = None

db = get_session()
ai = InvoiceAI()
carbon = CarbonEngine()

def login_page():
    st.markdown("<h1 style='text-align: center;'>🌿 GreenLedger Enterprise</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #666;'>Scope 3 Emissions Decoded. Instantly.</p>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        tab1, tab2 = st.tabs(["Login", "Register Company"])
        
        with tab1:
            email = st.text_input("Email")
            pw = st.text_input("Password", type="password")
            if st.button("Login"):
                user = db.query(User).filter(User.email == email).first()
                if user and check_password(pw, user.password_hash):
                    st.session_state.authenticated = True
                    st.session_state.user_id = user.id
                    st.session_state.company_id = user.company_id
                    st.rerun()
                else:
                    st.error("Invalid credentials")
                    
        with tab2:
            c_name = st.text_input("Company Name")
            c_industry = st.selectbox("Industry", ["Manufacturing", "Tech", "Logistics", "Energy", "Retail"])
            u_name = st.text_input("Admin Name")
            u_email = st.text_input("Admin Email")
            u_pw = st.text_input("Admin Password", type="password")
            if st.button("Register & Get Started"):
                new_company = Company(name=c_name, industry=c_industry)
                db.add(new_company)
                db.commit()
                new_user = User(name=u_name, email=u_email, password_hash=hash_password(u_pw), company_id=new_company.id)
                db.add(new_user)
                db.commit()
                st.success("Company registered! Please login.")

def home_page():
    st.markdown("<h1 style='text-align: center;'>🏠 Welcome to GreenLedger Enterprise</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 1.2rem;'>Your complete Scope 3 carbon intelligence and supplier sustainability engine.</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("""
        <div class='kpi-card'>
            <h3>📤 Smart Upload</h3>
            <p>Our Gemini AI analyzes your invoices (PDF/Images) and automatically extracts every line item, matching them to global emission factors.</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("""
        <div class='kpi-card'>
            <h3>🏢 Vendor Registry</h3>
            <p>Track every supplier's carbon footprint. We rank them with an A-E Green Score based on their historic intensity vs spend.</p>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown("""
        <div class='kpi-card'>
            <h3>🔮 Forecasting</h3>
            <p>Predict your company's future carbon liabilities. Our engine models growth trends to help you hit Net Zero by 2030.</p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    st.subheader("💡 Why Scope 3 Matters")
    st.markdown("""
    <div class='kpi-card' style='text-align: left;'>
        <p>For most enterprises, up to <b>80% of total emissions</b> come from the supply chain (Scope 3). GreenLedger makes this invisible data visible, allowing you to optimize procurement for both cost and climate.</p>
    </div>
    """, unsafe_allow_html=True)

def main_dashboard():
    with st.sidebar:
        logo_b64 = get_base64_of_bin_file('logo.png')
        st.markdown(f"""
            <div class='sidebar-logo'>
                <img src="data:image/png;base64,{logo_b64}">
                <h3>GreenLedger</h3>
            </div>
        """, unsafe_allow_html=True)
        st.markdown("<p style='font-size:0.8rem; opacity:0.8; text-align: center;'>Enterprise Intelligence</p>", unsafe_allow_html=True)
        menu = st.radio("Navigation", ["🏠 Home", "📈 Analysis Hub", "📤 Upload Invoice", "🏢 Supplier Registry", "🔮 Insights & Forecasting", "⚙️ Settings"])
        if st.button("🚪 Logout"):
            st.session_state.authenticated = False
            st.rerun()

    if menu == "🏠 Home":
        home_page()

    elif menu == "📤 Upload Invoice":
        st.header("Upload Invoice")
        st.info("The AI will extract line items, calculate carbon footprint, and sync with your company database.")
        
        file = st.file_uploader("PDF or Image Invoice", type=['pdf', 'png', 'jpg', 'jpeg'])
        if file:
            c1, c2 = st.columns([1, 1])
            with c1:
                st.subheader("Invoice Extract")
                if file.type.startswith("image/"): st.image(file)
                else: st.warning("PDF received. Processing in backend...")
                
            with c2:
                if st.button("🚀 Process & Sync"):
                    with st.spinner("Gemini AI is analyzing emissions..."):
                        res = ai.analyze_invoice(file.getvalue(), file.type)
                        line_items, total_e = carbon.calculate(res['line_items'])
                        score = carbon.get_score(total_e, res['total_amount'])
                        
                        # Save to DB
                        inv = Invoice(
                            company_id=st.session_state.company_id,
                            filename=file.name,
                            supplier_name=res['supplier_name'],
                            invoice_date=datetime.strptime(res['invoice_date'], '%Y-%m-%d'),
                            total_emissions=total_e,
                            total_cost=res['total_amount'],
                            json_data=line_items
                        )
                        db.add(inv)
                        
                        # Update Supplier
                        sup = db.query(Supplier).filter(Supplier.company_id == st.session_state.company_id, Supplier.name == res['supplier_name']).first()
                        if not sup:
                            sup = Supplier(company_id=st.session_state.company_id, name=res['supplier_name'], carbon_score=score)
                            db.add(sup)
                        else:
                            sup.carbon_score = score
                            
                        db.commit()
                        st.success(f"Successfully processed! Total Footprint: {total_e} kg CO2e")
                        st.balloons()

    elif menu == "📈 Analysis Hub":
        st.title("Company Emission Overview")
        # KPIs
        total_e_sum = db.query(func.sum(Invoice.total_emissions)).filter(Invoice.company_id == st.session_state.company_id).scalar() or 0
        total_invoices = db.query(Invoice).filter(Invoice.company_id == st.session_state.company_id).count()
        avg_score = "B" # Mocked for summary
        
        k1, k2, k3, k4 = st.columns(4)
        with k1: st.markdown(f"<div class='kpi-card'><div class='kpi-label'>Total Scope 3</div><div class='kpi-value'>{total_e_sum:,.1f}</div><div class='kpi-label'>kg CO2e</div></div>", unsafe_allow_html=True)
        with k2: st.markdown(f"<div class='kpi-card'><div class='kpi-label'>Invoices Processed</div><div class='kpi-value'>{total_invoices}</div><div class='kpi-label'>Documents</div></div>", unsafe_allow_html=True)
        with k3: st.markdown(f"<div class='kpi-card'><div class='kpi-label'>Avg Supplier Score</div><div class='kpi-value' style='color:#28a745'>{avg_score}</div><div class='kpi-label'>Health Index</div></div>", unsafe_allow_html=True)
        with k4: st.markdown(f"<div class='kpi-card'><div class='kpi-label'>Net Zero Progress</div><div class='kpi-value' style='color:#28a745'>14%</div><div class='sustainability-indicator'>+2% vs Last Month</div></div>", unsafe_allow_html=True)
        
        # Charts
        st.markdown("---")
        c1, c2 = st.columns(2)
        invoices_df = pd.read_sql(db.query(Invoice).filter(Invoice.company_id == st.session_state.company_id).statement, db.bind)
        
        if not invoices_df.empty:
            with c1:
                st.subheader("Emissions Trend")
                fig = px.line(invoices_df, x="invoice_date", y="total_emissions", markers=True, color_discrete_sequence=['#007bff'])
                fig.update_layout(
                    plot_bgcolor='white', 
                    paper_bgcolor='rgba(255,255,255,0.9)',
                    font=dict(color='black'),
                    xaxis=dict(showgrid=True, gridcolor='lightgray'),
                    yaxis=dict(showgrid=True, gridcolor='lightgray')
                )
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                st.subheader("Top Suppliers by Footprint")
                sup_fig = px.bar(invoices_df.groupby("supplier_name")["total_emissions"].sum().reset_index(), x="supplier_name", y="total_emissions", color_discrete_sequence=['#28a745'])
                sup_fig.update_layout(
                    plot_bgcolor='white', 
                    paper_bgcolor='rgba(255,255,255,0.9)',
                    font=dict(color='black'),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor='lightgray')
                )
                st.plotly_chart(sup_fig, use_container_width=True)
        else:
            st.warning("No data available yet. Please upload your first invoice.")

    elif menu == "🔮 Insights & Forecasting":
        st.header("Advanced Carbon Intelligence")
        
        tab_roi, tab_forecast = st.tabs(["💰 Carbon ROI Calculator", "📉 Future Forecasting"])
        
        with tab_roi:
            st.subheader("Financial Impact of Sustainability")
            roi_savings, roi_msg = carbon.get_roi_insight(15000, "C") # Example 
            
            # Translucent Cards for Insights
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Estimated Annual Savings</div>
                    <div class='kpi-value'>${roi_savings:,.1f}</div>
                    <div style='color: #63ff8d;'>↑ Offset Reductions Identified</div>
                </div>
                """, unsafe_allow_html=True)
            
            with c2:
                st.markdown(f"""
                <div class='kpi-card'>
                    <div class='kpi-label'>Efficiency Insight</div>
                    <p style='font-size: 1rem;'>{roi_msg}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class='kpi-card' style='margin-top: 20px;'>
                <div class='kpi-label'>🌱 Optimization Scenario</div>
                <p>If you transition 20% of your current 'High Carbon' logistics to Electric Rail, you could save <b>$4,200/yr</b> in carbon tax liabilities.</p>
            </div>
            """, unsafe_allow_html=True)
            
        with tab_forecast:
            st.subheader("Predictive Emissions Path")
            # Mock historical for demo if DB is small
            hist = [1200, 1500, 1400, 1600, 1550]
            f_val = carbon.forecast_emissions(hist)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(y=hist, name="Historical Emissions", line=dict(color="#007bff", width=4)))
            fig.add_trace(go.Scatter(x=[5, 6], y=[hist[-1], f_val], name="Forecast", line=dict(color="#28a745", dash='dash')))
            fig.update_layout(
                plot_bgcolor='white', 
                paper_bgcolor='rgba(255,255,255,0.9)',
                font=dict(color='black'),
                xaxis=dict(showgrid=True, gridcolor='lightgray'),
                yaxis=dict(showgrid=True, gridcolor='lightgray'),
                title="Historical vs Predicted Emissions"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("""
            <div class='kpi-card' style='border-left: 5px solid #ffc107;'>
                <div class='kpi-label' style='color: #ffc107;'>⚠️ Forecast Alert</div>
                <p>Emissions are projected to increase by <b>10%</b> next month based on current buying patterns. Action is recommended to stay on track for Net Zero goals.</p>
            </div>
            """, unsafe_allow_html=True)

    elif menu == "🏢 Supplier Registry":
        st.header("Vendor Sustainability Scorecard")
        sups = db.query(Supplier).filter(Supplier.company_id == st.session_state.company_id).all()
        if sups:
            for s in sups:
                color = "#28a745" if s.carbon_score in ["A", "B"] else "#ffc107" if s.carbon_score == "C" else "#dc3545"
                with st.expander(f"{s.name} - Score: {s.carbon_score}"):
                    st.markdown(f"Status: <span style='color:{color}; font-weight:bold'>{s.carbon_score}</span>", unsafe_allow_html=True)
                    st.write("---")
                    st.write("💡 Suggested Alternative: **EcoDrive Logistics** (Score: A)")
                    st.button(f"Draft Sustainability Query for {s.name}", key=s.id)
        else:
            st.info("No suppliers tracked yet.")

    elif menu == "⚙️ Settings":
        st.title("Company Settings")
        comp = db.query(Company).filter(Company.id == st.session_state.company_id).first()
        st.write(f"Organization: {comp.name}")
        st.write(f"Industry: {comp.industry}")
        st.button("Export Sustainability Report (PDF)")
        st.button("Reset Database (Demo Mode Only)")

if not st.session_state.authenticated:
    login_page()
else:
    main_dashboard()
