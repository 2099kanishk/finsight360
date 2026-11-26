"""
FinSight360 - Pillar 1: Data Ingestor & GST x Bank Cross-Reconciliation Engine
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

from typing import Dict, Any, List

class DataIngestionEngine:
    def __init__(self, tolerance_turnover_gap_pct: float = 15.0, tolerance_itc_mismatch_pct: float = 10.0):
        self.tolerance_turnover_gap_pct = tolerance_turnover_gap_pct
        self.tolerance_itc_mismatch_pct = tolerance_itc_mismatch_pct

    def reconcile_gst_and_banking(self, gst_data: Dict[str, Any], bank_data: Dict[str, Any]) -> Dict[str, Any]:
        sales_3b = float(gst_data.get("gstr3b_annual_sales_cr", 0.0))
        purchases_2a = float(gst_data.get("gstr2a_annual_purchases_cr", 0.0))
        # Support bank_total_credits_cr in either bank_data or gst_data
        bank_credits = float(bank_data.get("bank_total_credits_cr", gst_data.get("bank_total_credits_cr", 0.0)))
        itc_mismatch = float(gst_data.get("itc_mismatch_pct", 0.0))
        cash_deposit_ratio = float(bank_data.get("cash_deposit_ratio_pct", 0.0))
        cheque_bounces_outward = int(bank_data.get("cheque_bounces_outward", 0))

        flags: List[Dict[str, Any]] = []

        # 1. Turnover vs Bank Inflow Variance
        if sales_3b > 0:
            turnover_divergence_pct = abs(sales_3b - bank_credits) / sales_3b * 100.0
        else:
            turnover_divergence_pct = 0.0

        if turnover_divergence_pct > self.tolerance_turnover_gap_pct:
            flags.append({
                "code": "FLAG_TURNOVER_INFLATION",
                "severity": "CRITICAL",
                "category": "GST x Banking Discrepancy",
                "title": "Severe Turnover Divergence Detected",
                "detail": f"GSTR-3B declared sales (₹{sales_3b:.2f} Cr) diverge from verified bank credits (₹{bank_credits:.2f} Cr) by {turnover_divergence_pct:.1f}% (Tolerance: {self.tolerance_turnover_gap_pct}%). Indicates potential revenue inflation or unrouted cash transactions.",
                "statutory_reference": "RBI Master Direction on Fraud Monitoring (RBI/DBS.CO.CFMC.BC.No.1/23.04.001/2016-17)"
            })
        else:
            flags.append({
                "code": "FLAG_TURNOVER_VERIFIED",
                "severity": "CLEAN",
                "category": "GST x Banking Concordance",
                "title": "Sales Confirmed by Banking Inflows",
                "detail": f"GSTR-3B declared sales (₹{sales_3b:.2f} Cr) and bank credits (₹{bank_credits:.2f} Cr) match within {turnover_divergence_pct:.1f}%.",
                "statutory_reference": "Concordant under Section 39 of CGST Act, 2017"
            })

        # 2. Purchase to Sales Ratio (Circular Trading & Fake Invoice Detector)
        purchase_ratio_pct = (purchases_2a / sales_3b * 100.0) if sales_3b > 0 else 0.0
        if purchase_ratio_pct < 25.0:
            flags.append({
                "code": "FLAG_CIRCULAR_TRADING_SUSPECTED",
                "severity": "CRITICAL",
                "category": "Circular Trading Anomaly",
                "title": "Abnormally Low GSTR-2A Purchase Ratio",
                "detail": f"Verified GSTR-2A inward purchases (₹{purchases_2a:.2f} Cr) account for only {purchase_ratio_pct:.1f}% of sales (Benchmark for manufacturing/fabrication is 55-80%). High probability of circular accommodation billing / shell vendor network.",
                "statutory_reference": "Section 132(1)(b) & (c) of CGST Act, 2017 (Invoicing without actual supply)"
            })
        elif purchase_ratio_pct > 95.0:
            flags.append({
                "code": "FLAG_MARGIN_EROSION_WARNING",
                "severity": "WARNING",
                "category": "Gross Margin Warning",
                "title": "Subdued Gross Value Addition",
                "detail": f"Purchases account for {purchase_ratio_pct:.1f}% of sales, signaling wafer-thin operating margins.",
                "statutory_reference": "Credit Prudence Norms"
            })

        # 3. ITC Mismatch (GSTR-3B claimed vs GSTR-2A reflected)
        if itc_mismatch > self.tolerance_itc_mismatch_pct:
            flags.append({
                "code": "FLAG_ITC_MISMATCH",
                "severity": "HIGH",
                "category": "Input Tax Credit Discrepancy",
                "title": "Disproportionate Unmatched ITC Claimed",
                "detail": f"ITC claim in GSTR-3B exceeds GSTR-2A auto-populated supplier credits by {itc_mismatch:.1f}%. Borrower liable for statutory clawback with 18% p.a. interest.",
                "statutory_reference": "Rule 36(4) of CGST Rules & Section 16(2)(aa)"
            })

        # 4. Cheque Bounces (Liquidity Stress)
        if cheque_bounces_outward > 3:
            flags.append({
                "code": "FLAG_OUTWARD_CHEQUE_BOUNCE",
                "severity": "HIGH",
                "category": "Operational Cash Flow Crisis",
                "title": f"Frequent Outward Cheque Returns ({cheque_bounces_outward} Instances)",
                "detail": f"{cheque_bounces_outward} outward cheques returned due to insufficient funds in trailing 6 months. High default propensity.",
                "statutory_reference": "Section 138 of Negotiable Instruments Act, 1881"
            })

        # 5. Cash Injections
        if cash_deposit_ratio > 10.0:
            flags.append({
                "code": "FLAG_SUSPICIOUS_CASH_INJECTION",
                "severity": "WARNING",
                "category": "Anti-Money Laundering (AML)",
                "title": f"Elevated Cash Deposit Volume ({cash_deposit_ratio:.1f}%)",
                "detail": f"Cash deposits represent {cash_deposit_ratio:.1f}% of total banking credits. Requires provenance audit.",
                "statutory_reference": "PMLA 2002 & RBI KYC/AML Directions"
            })

        # Calculate Overall Health Status
        critical_count = sum(1 for f in flags if f["severity"] == "CRITICAL")
        high_count = sum(1 for f in flags if f["severity"] == "HIGH")

        if critical_count > 0:
            overall_status = "CRITICAL_ALERT"
            status_text = "Severe Fraud / Circular Trading Anomaly Flagged"
        elif high_count > 0:
            overall_status = "ELEVATED_RISK"
            status_text = "Elevated Operational / Tax Risk Observed"
        else:
            overall_status = "CONCORDANT"
            status_text = "Clean Triangulation - No Significant Anomalies"

        return {
            "overall_status": overall_status,
            "status_text": status_text,
            "metrics": {
                "sales_3b_cr": sales_3b,
                "purchases_2a_cr": purchases_2a,
                "bank_credits_cr": bank_credits,
                "turnover_divergence_pct": round(turnover_divergence_pct, 2),
                "purchase_ratio_pct": round(purchase_ratio_pct, 2),
                "itc_mismatch_pct": round(itc_mismatch, 2),
                "cash_deposit_ratio_pct": round(cash_deposit_ratio, 2),
                "cheque_bounces_outward": cheque_bounces_outward
            },
            "flags": flags
        }
