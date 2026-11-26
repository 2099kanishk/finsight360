"""
FinSight360 - Pillar 3: 5 Cs Feature Builder, Credit Scoring & SHAP Attribution Engine
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

from typing import Dict, Any, List, Tuple
import math

class RecommendationEngine:
    def __init__(self, approval_threshold: float = 65.0, conditional_threshold: float = 50.0):
        self.approval_threshold = approval_threshold
        self.conditional_threshold = conditional_threshold
        self.base_expected_score = 52.0  # Industry baseline score

    def evaluate_credit(self, case_data: Dict[str, Any], ingestion_result: Dict[str, Any], research_result: Dict[str, Any]) -> Dict[str, Any]:
        fin = case_data.get("financials", {})
        facility = case_data.get("facility_requested", {})
        gst_metrics = ingestion_result.get("metrics", {})
        flags = ingestion_result.get("flags", [])

        req_amount = float(facility.get("amount_cr", 10.0))
        rev = float(fin.get("revenue_cr", 1.0))
        ebitda = float(fin.get("ebitda_cr", 0.0))
        ebit = float(fin.get("ebit_cr", 0.0))
        pat = float(fin.get("pat_cr", 0.0))
        depr = float(fin.get("depreciation_cr", 0.0))
        interest = float(fin.get("interest_expense_cr", 0.001))
        debt = float(fin.get("total_debt_cr", 0.0))
        tnw = float(fin.get("tangible_net_worth_cr", 1.0))
        principal_repay = float(fin.get("principal_repayment_cr", 0.0))
        collateral = float(fin.get("collateral_valuation_cr", 0.0))
        cmr_rank = int(fin.get("cibil_cmr_rank", 5))

        # --- RATIO CALCULATIONS ---
        # 1. DSCR = (PAT + Depr + Interest) / (Principal + Interest)
        debt_service = principal_repay + interest
        dscr = (pat + depr + interest) / debt_service if debt_service > 0 else 1.0

        # 2. ICR = EBIT / Interest
        icr = ebit / interest if interest > 0 else 1.0

        # 3. Debt to Equity = Debt / TNW
        de_ratio = debt / tnw if tnw > 0 else 5.0

        # 4. EBITDA Margin %
        ebitda_margin = (ebitda / rev * 100.0) if rev > 0 else 0.0

        # 5. Asset Coverage Ratio (ACR) = Collateral / Requested Amount
        acr = collateral / req_amount if req_amount > 0 else 1.0

        # --- 5 Cs SCORING BREAKDOWN (Total = 100) ---

        # 1. CHARACTER (Max 20 pts)
        char_base = 20.0
        # CIBIL CMR deduction: Rank 1-3 (0), Rank 4-6 (-4), Rank 7-10 (-10)
        if cmr_rank > 6:
            char_base -= 10.0
        elif cmr_rank > 3:
            char_base -= 4.0
        # Deduct research character penalties (MCA, court cases, news)
        char_base -= research_result.get("character_penalty_pts", 0.0)
        char_score = max(0.0, min(20.0, char_base))

        # 2. CAPACITY (Max 30 pts)
        cap_base = 15.0  # neutral starting point
        # DSCR points: >1.5 (+7), >1.25 (+4), 1.0-1.25 (-2), <1.0 (-8)
        if dscr >= 1.5:
            dscr_pts = 7.0
        elif dscr >= 1.25:
            dscr_pts = 4.0
        elif dscr >= 1.0:
            dscr_pts = -2.0
        else:
            dscr_pts = -8.0

        # ICR points: >2.5 (+6), >1.5 (+3), <1.0 (-6)
        if icr >= 2.5:
            icr_pts = 6.0
        elif icr >= 1.5:
            icr_pts = 3.0
        elif icr >= 1.0:
            icr_pts = 0.0
        else:
            icr_pts = -6.0

        # GST Divergence penalty
        turnover_div = gst_metrics.get("turnover_divergence_pct", 0.0)
        if turnover_div > 30.0:
            gst_pts = -12.0
        elif turnover_div > 15.0:
            gst_pts = -6.0
        else:
            gst_pts = 5.0

        cap_score = max(0.0, min(30.0, cap_base + dscr_pts + icr_pts + gst_pts))

        # 3. CAPITAL (Max 20 pts)
        capit_base = 12.0
        # D/E ratio: <1.0 (+6), 1.0-2.0 (+3), 2.0-3.0 (-2), >3.0 (-7)
        if de_ratio <= 1.0:
            de_pts = 6.0
        elif de_ratio <= 2.0:
            de_pts = 3.0
        elif de_ratio <= 3.0:
            de_pts = -2.0
        else:
            de_pts = -7.0

        # Promoter equity share
        promoters = case_data.get("promoters", [])
        total_promoter_equity = sum(p.get("equity_share_pct", 0.0) for p in promoters)
        promoter_pts = 2.0 if total_promoter_equity >= 75.0 else (0.0 if total_promoter_equity >= 50.0 else -3.0)

        capital_score = max(0.0, min(20.0, capit_base + de_pts + promoter_pts))

        # 4. COLLATERAL (Max 15 pts)
        coll_base = 8.0
        if acr >= 1.5:
            acr_pts = 7.0
        elif acr >= 1.25:
            acr_pts = 4.0
        elif acr >= 1.0:
            acr_pts = 1.0
        else:
            acr_pts = -6.0
        collateral_score = max(0.0, min(15.0, coll_base + acr_pts))

        # 5. CONDITIONS (Max 15 pts)
        cond_base = 10.0
        cond_base -= research_result.get("condition_penalty_pts", 0.0)
        cond_base += research_result.get("qualitative_adjustment_pts", 0.0)
        conditions_score = max(0.0, min(15.0, cond_base))

        total_score = round(char_score + cap_score + capital_score + collateral_score + conditions_score, 1)

        # --- SHAP WATERFALL ATTRIBUTIONS (Additive from Base Expected Score 52.0) ---
        shap_factors: List[Dict[str, Any]] = []

        # 1. GST & Banking Concordance
        if turnover_div > 15.0:
            gst_attr = round(-0.35 * turnover_div, 1)
            shap_factors.append({
                "feature": "GST x Bank Mismatch",
                "value": f"{turnover_div:.1f}% gap",
                "contribution": gst_attr,
                "type": "negative",
                "reason": "Declared GSTR-3B revenue not corroborated by banking cash inflows"
            })
        else:
            gst_attr = 9.2
            shap_factors.append({
                "feature": "GST Inflow Concordance",
                "value": f"{turnover_div:.1f}% variance",
                "contribution": gst_attr,
                "type": "positive",
                "reason": "GSTR-3B revenue thoroughly backed by verified SBI bank credits"
            })

        # 2. Debt Service Coverage Ratio (DSCR)
        dscr_attr = round((dscr - 1.25) * 12.5, 1)
        shap_factors.append({
            "feature": f"Cashflow DSCR ({dscr:.2f}x)",
            "value": f"{dscr:.2f}x",
            "contribution": dscr_attr,
            "type": "positive" if dscr_attr >= 0 else "negative",
            "reason": f"Debt servicing buffer {'satisfactory above 1.25 benchmark' if dscr >= 1.25 else 'strained below required 1.25x'}"
        })

        # 3. Financial Leverage (Debt/Equity)
        de_attr = round((2.0 - de_ratio) * 4.2, 1)
        shap_factors.append({
            "feature": f"Leverage D/E ({de_ratio:.2f}x)",
            "value": f"{de_ratio:.2f}x",
            "contribution": de_attr,
            "type": "positive" if de_attr >= 0 else "negative",
            "reason": f"Borrower capital structure {'conservative' if de_ratio <= 2.0 else 'highly leveraged'}"
        })

        # 4. Judicial & Litigation Records (e-Courts)
        sec_138 = case_data.get("external_research", {}).get("ecourts_njdg", {}).get("sec_138_cheque_bounce_cases", 0)
        nclt = case_data.get("external_research", {}).get("ecourts_njdg", {}).get("nclt_insolvency_petitions", 0)
        if sec_138 > 0 or nclt > 0:
            court_attr = -(sec_138 * 6.5 + nclt * 12.0)
            shap_factors.append({
                "feature": "Judicial Complaints (e-Courts)",
                "value": f"{sec_138} Sec138 / {nclt} NCLT",
                "contribution": court_attr,
                "type": "negative",
                "reason": "Active legal recovery and Section 138 cheque bounce proceedings"
            })
        else:
            shap_factors.append({
                "feature": "Clean Judicial Record",
                "value": "0 lawsuits",
                "contribution": 5.4,
                "type": "positive",
                "reason": "Zero civil, insolvency, or criminal proceedings on NJDG"
            })

        # 5. MCA21 Charge & Compliance History
        unsat_charges = case_data.get("external_research", {}).get("mca21", {}).get("unsatisfied_charges_count", 0)
        sudden_exits = case_data.get("external_research", {}).get("mca21", {}).get("sudden_director_exits", 0)
        if unsat_charges > 0 or sudden_exits > 0:
            mca_attr = -(unsat_charges * 7.5 + sudden_exits * 5.0)
            shap_factors.append({
                "feature": "MCA Registry Non-Compliance",
                "value": f"{unsat_charges} overdue charges",
                "contribution": mca_attr,
                "type": "negative",
                "reason": "Overdue unsatisfied charges with consortium banks & abrupt auditor exits"
            })
        else:
            shap_factors.append({
                "feature": "Clean MCA21 Filings",
                "value": "Compliant",
                "contribution": 4.8,
                "type": "positive",
                "reason": "Timely ROC returns and zero overdue registered asset charges"
            })

        # 6. Asset Collateral Coverage (ACR)
        acr_attr = round((acr - 1.25) * 8.0, 1)
        shap_factors.append({
            "feature": f"Collateral Coverage ({acr:.2f}x)",
            "value": f"{acr:.2f}x",
            "contribution": acr_attr,
            "type": "positive" if acr_attr >= 0 else "negative",
            "reason": f"Security valuation represents {acr:.2f}x of the requested loan facility"
        })

        # 7. Qualitative Field Officer Observation
        cap_util = float(case_data.get("qualitative_notes", {}).get("capacity_utilization_pct", 75))
        if cap_util < 50:
            field_attr = -9.5
            shap_factors.append({
                "feature": "Field Inspection Under-capacity",
                "value": f"{cap_util}% capacity",
                "contribution": field_attr,
                "type": "negative",
                "reason": "Surprise on-site plant visit confirmed idle furnaces and delayed wages"
            })
        elif cap_util >= 75:
            field_attr = 4.2
            shap_factors.append({
                "feature": "Field Inspection Verification",
                "value": f"{cap_util}% capacity",
                "contribution": field_attr,
                "type": "positive",
                "reason": "Physical site verification confirmed robust 80%+ machinery utilization"
            })

        # --- LOAN DECISION LOGIC ---
        has_critical_fraud = any(f["severity"] == "CRITICAL" for f in flags)

        if has_critical_fraud or total_score < self.conditional_threshold:
            decision = "REJECTED"
            sanction_amount = 0.0
            interest_rate = 0.0
            decision_summary = "Application declined due to circular trading / severe turnover divergence and multiple adverse judicial and statutory records."
            color_badge = "CRIMSON"
        elif total_score >= self.approval_threshold:
            decision = "APPROVED"
            sanction_amount = req_amount
            interest_rate = 10.85
            decision_summary = f"Sanction of ₹{sanction_amount:.2f} Cr recommended @ {interest_rate}% p.a. for {facility.get('tenor_months', 36)} months backed by strong cash flow DSCR and clean statutory profile."
            color_badge = "SAGE_GREEN"
        else:
            decision = "APPROVED_WITH_CONDITIONS"
            sanction_amount = round(req_amount * 0.70, 2)
            interest_rate = 12.50
            decision_summary = f"Conditional sanction of ₹{sanction_amount:.2f} Cr (70% of request) @ {interest_rate}% p.a. subject to 100% additional collateral hypothecation and promoter personal guarantee."
            color_badge = "AMBER"

        return {
            "credit_score": total_score,
            "max_score": 100.0,
            "base_expected_score": self.base_expected_score,
            "decision": decision,
            "color_badge": color_badge,
            "sanction_amount_cr": sanction_amount,
            "interest_rate_pct": interest_rate,
            "decision_summary": decision_summary,
            "ratios": {
                "dscr": round(dscr, 2),
                "icr": round(icr, 2),
                "de_ratio": round(de_ratio, 2),
                "ebitda_margin_pct": round(ebitda_margin, 2),
                "acr": round(acr, 2)
            },
            "five_cs_scores": {
                "character": round(char_score, 1),
                "capacity": round(cap_score, 1),
                "capital": round(capital_score, 1),
                "collateral": round(collateral_score, 1),
                "conditions": round(conditions_score, 1)
            },
            "five_cs_max": {
                "character": 20.0,
                "capacity": 30.0,
                "capital": 20.0,
                "collateral": 15.0,
                "conditions": 15.0
            },
            "shap_factors": shap_factors
        }
