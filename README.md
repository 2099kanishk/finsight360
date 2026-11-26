# FinSight360: Explainable Multi-Agent AI Credit Appraisal System for Corporate Lending

**Department of Information Technology, G. L. Bajaj Institute of Technology & Management**  
*Course Code: BIT-753 (B.Tech Major Project)*

---

## 🏛️ Executive Summary

**FinSight360** transforms corporate credit appraisal for Indian mid-corporates (₹50 Lakhs to ₹500 Crores), compressing conventional 45-day manual underwriting cycles into ~45 minutes.

It automates multi-format financial document ingestion, cross-reconciles GST returns against bank statements to detect **circular trading** and **inflated revenue**, coordinates autonomous background checks across Indian statutory sources (**MCA21**, **e-Courts / NJDG**, **Adverse Media**, and **Sector Headwinds**), incorporates qualitative credit officer site inspection notes, scores borrower creditworthiness across the **5 Cs of Credit**, and generates an interpretable **Credit Appraisal Memo (CAM)** with **SHAP Waterfall Attribution**.

---

## 🎨 Visual Design Palette (Minimalist Warm Neutral)

Per banking editorial design standards, the interface avoids generic blue/neon AI gradients and adheres to a warm, minimalist palette:
- **Background**: Warm Cream / Bone (`#F7F4EC`, `#FDFCF9`)
- **Containers & Cards**: Warm Sandstone (`#FAF7F2`, `#FFFFFF`) with soft borders (`#E8E1D1`)
- **Typography & Accents**: Rich Roast Espresso (`#2E2016`, `#1F1912`) and Cognac Amber (`#875128`)
- **Risk Indicators**: Muted Sage Green (`#225530`) for Approved and Terracotta Crimson (`#8E2822`) for Anomalies

---

## 🚀 Quick Start: Launch the Prototype

To launch the web interface, run the following command in PowerShell / Terminal:

```powershell
python run_portal.py
```

Then open your browser at:
👉 **[http://127.0.0.1:8000](http://127.0.0.1:8000)**

---

## 🧪 Demonstration Cases Built into the Prototype

### Case 1: Apex Infra Projects Private Limited (Healthy Corporate)
- **Requested Facility**: ₹15.00 Crore Term Loan @ 36 Months for heavy machinery
- **Turnover**: ₹84.50 Cr | EBITDA: ₹15.20 Cr | Tangible Net Worth: ₹34.20 Cr
- **Triangulation**: GSTR-3B (₹84.50 Cr) vs Bank Inflows (₹83.10 Cr) — **1.6% variance (Concordant)**
- **Coverage**: $DSCR = 1.62x$, $ICR = 3.28x$, Collateral Coverage = $1.90x$
- **External Checks**: Clean MCA21 filings, 0 e-Courts lawsuits, positive NHAI news
- **Credit Officer Site Visit**: 82% operational plant utilization verified in Sonipat
- **Outcome**: **APPROVED** (Score: **100.0/100** @ 10.85% p.a.)

### Case 2: Maya Steels & Tubes Limited (Circular Trading & Litigation)
- **Requested Facility**: ₹25.00 Crore Working Capital Facility
- **Claimed Turnover**: ₹72.00 Cr | EBITDA: ₹5.40 Cr | Stressed Debt: ₹44.00 Cr
- **Pillar 1 Red Flags**:
  - GSTR-3B Sales (₹72.00 Cr) vs Bank Credits (₹26.50 Cr) — **63.2% Unexplained Gap (Turnover Inflation)**
  - GSTR-2A Inward Purchases: ₹9.20 Cr (12.8% of sales — **Circular Trading Anomaly flagged**)
  - 14 Outward Cheque Bounces due to insufficient funds (Section 138 NI Act risk)
- **External Checks**: 3 active Section 138 complaints in Mumbai courts, 1 NCLT insolvency notice, overdue unsatisfied PNB charge
- **Credit Officer Site Visit**: Surprise plant visit revealed **35% capacity**, idle furnaces, delayed wages
- **Outcome**: **REJECTED** (Score: **7.0/100** with explicit fraud citations)

---

## 📂 Project Architecture & Directory Layout

```
major project/
├── finsight360/
│   ├── app.py                     # FastAPI Web Application & REST Endpoints
│   ├── core/
│   │   ├── ingestor.py            # Pillar 1: Ingestion & GST x Bank Triangulation Engine
│   │   ├── researcher.py          # Pillar 2: MCA21, e-Courts, News & Field Notes Agent
│   │   ├── engine.py              # Pillar 3: 5 Cs Feature Scoring & SHAP Explainer
│   │   ├── visualizer.py          # Minimalist SHAP Waterfall Chart Generator
│   │   └── cam_generator.py       # Bank-Compliant Credit Appraisal Memo (PDF) Generator
│   ├── data/
│   │   └── synthetic_cases.json   # Two Indian corporate credit profiles
│   ├── reports/                   # Generated Credit Appraisal Memos (PDFs)
│   │   ├── CAM_APEX_INFRA.pdf
│   │   └── CAM_MAYA_STEELS.pdf
│   ├── static/                    # Generated SHAP Waterfall Charts
│   │   ├── apex_infra_shap_waterfall.png
│   │   └── maya_steels_shap_waterfall.png
│   └── templates/
│       └── index.html             # Minimalist Beige & Espresso Web Portal
├── run_portal.py                  # One-click web app launcher
├── FinSight360_updated.pptx       # 14-Slide Presentation Deck
├── Project-I__BIT-753__Progress__Report (2).docx # Progress Report
└── WhatsApp Image 2026-11-21 at 19.44.28.jpeg    # Project Write-Up Summary Sheet
```

---

## 📑 Core Mathematical Formulas

1. **Debt Service Coverage Ratio (DSCR)**:
   $$\text{DSCR} = \frac{\text{PAT} + \text{Depreciation} + \text{Interest}}{\text{Principal Repayment} + \text{Interest}} \quad (\text{Benchmark} \ge 1.25)$$

2. **Interest Coverage Ratio (ICR)**:
   $$\text{ICR} = \frac{\text{EBIT}}{\text{Interest Expense}} \quad (\text{Benchmark} \ge 1.50)$$

3. **GST Turnover Concordance Variance**:
   $$\Delta_{\text{turnover}} = \frac{|\text{Sales}_{\text{GSTR-3B}} - \text{Inflows}_{\text{Bank}}|}{\text{Sales}_{\text{GSTR-3B}}} \times 100\%$$

4. **Shapley Additive Attribution (SHAP)**:
   $$\text{Score} = \text{Baseline Score (52.0)} + \sum_{i=1}^{M} \phi_i$$
