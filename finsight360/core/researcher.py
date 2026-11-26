"""
FinSight360 - Pillar 2: Autonomous Research Agent & Qualitative Input Module
Coordinates MCA21, e-Courts/NJDG, News Sentiment, Sector Outlook, and Field Notes.
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

from typing import Dict, Any, List

class MultiAgentResearchEngine:
    def __init__(self):
        pass

    def evaluate_external_intelligence(self, external_data: Dict[str, Any], qualitative_notes: Dict[str, Any]) -> Dict[str, Any]:
        findings: List[Dict[str, Any]] = []
        character_penalty_pts = 0.0
        condition_penalty_pts = 0.0

        # --- 1. MCA21 Corporate Registry Agent ---
        mca = external_data.get("mca21", {})
        mca_status = mca.get("status", "Unknown")
        unsatisfied_charges = mca.get("unsatisfied_charges_count", 0)
        sudden_exits = mca.get("sudden_director_exits", 0)
        roc_uptodate = mca.get("roc_filings_up_to_date", True)

        if not roc_uptodate or unsatisfied_charges > 0 or sudden_exits > 0:
            details = []
            if not roc_uptodate:
                details.append("Delayed annual ROC filings")
                character_penalty_pts += 5.0
            if unsatisfied_charges > 0:
                details.append(f"{unsatisfied_charges} overdue/unsatisfied charge(s) on asset register")
                character_penalty_pts += 12.0
            if sudden_exits > 0:
                details.append(f"{sudden_exits} abrupt director/independent auditor resignation(s)")
                character_penalty_pts += 10.0

            findings.append({
                "agent": "MCA21 Registry Agent",
                "severity": "HIGH" if unsatisfied_charges > 0 or sudden_exits > 0 else "WARNING",
                "headline": "MCA21 Governance & Charge Flags",
                "detail": "; ".join(details) + ". Reflects encumbrance friction or board instability.",
                "source": "Ministry of Corporate Affairs (mca.gov.in)"
            })
        else:
            findings.append({
                "agent": "MCA21 Registry Agent",
                "severity": "CLEAN",
                "headline": "Clean Corporate Registry Standing",
                "detail": f"Status: {mca_status}. All statutory returns up to date. Existing charges regular.",
                "source": "Ministry of Corporate Affairs (mca.gov.in)"
            })

        # --- 2. e-Courts / NJDG Judicial Agent ---
        ecourts = external_data.get("ecourts_njdg", {})
        active_suits = ecourts.get("active_lawsuits", 0)
        sec_138 = ecourts.get("sec_138_cheque_bounce_cases", 0)
        nclt = ecourts.get("nclt_insolvency_petitions", 0)
        dispute_amt = ecourts.get("tax_dispute_amount_cr", 0.0)

        if active_suits > 0 or sec_138 > 0 or nclt > 0:
            court_details = []
            if sec_138 > 0:
                court_details.append(f"{sec_138} criminal complaints under Section 138 NI Act")
                character_penalty_pts += sec_138 * 8.0
            if nclt > 0:
                court_details.append(f"{nclt} corporate insolvency petition(s) admitted/pending before NCLT")
                character_penalty_pts += 25.0
            if active_suits > 0:
                court_details.append(f"{active_suits} civil/commercial disputes (Disputed claim: ₹{dispute_amt:.2f} Cr)")
                character_penalty_pts += active_suits * 3.0

            findings.append({
                "agent": "e-Courts / NJDG Judicial Agent",
                "severity": "CRITICAL" if nclt > 0 or sec_138 >= 2 else "HIGH",
                "headline": f"Litigation Discovered ({active_suits} Suits / {sec_138} Cheque Bounce)",
                "detail": "; ".join(court_details) + ". Significant contingent liability risk.",
                "source": "National Judicial Data Grid (njdg.ecourts.gov.in)"
            })
        else:
            findings.append({
                "agent": "e-Courts / NJDG Judicial Agent",
                "severity": "CLEAN",
                "headline": "Clean Judicial Record",
                "detail": "Zero active lawsuits, Section 138 complaints, or IBC proceedings found against entity and promoters.",
                "source": "National Judicial Data Grid (njdg.ecourts.gov.in)"
            })

        # --- 3. Adverse News Sentiment Agent ---
        news = external_data.get("adverse_news", {})
        adverse_detected = news.get("adverse_flags_detected", False)
        sentiment_score = news.get("sentiment_score", 0.5)
        headlines = news.get("headlines", [])

        if adverse_detected or sentiment_score < 0.35:
            character_penalty_pts += 15.0
            findings.append({
                "agent": "Adverse News Agent",
                "severity": "HIGH",
                "headline": "Adverse Public Media & Regulatory Scrutiny",
                "detail": f"Sentiment score: {sentiment_score:.2f}/1.00. Key items: {'; '.join(headlines[:2])}",
                "source": "Aggregated Regulatory Portals & National Media"
            })
        else:
            findings.append({
                "agent": "Adverse News Agent",
                "severity": "CLEAN",
                "headline": "Neutral / Positive Media Coverage",
                "detail": f"Sentiment score: {sentiment_score:.2f}/1.00. No negative regulatory or default mentions.",
                "source": "Aggregated Public Media"
            })

        # --- 4. Sector & Regulatory Agent ---
        sector = external_data.get("sector_outlook", {})
        sector_risk = sector.get("risk_rating", "Moderate")
        sector_desc = sector.get("description", "")
        if sector_risk == "High":
            condition_penalty_pts += 12.0
            findings.append({
                "agent": "Sector & Regulatory Agent",
                "severity": "WARNING",
                "headline": "Sectoral Headwinds Identified",
                "detail": f"Sector Risk: {sector_risk}. {sector_desc}",
                "source": "RBI / SEBI Sectoral Bulletins"
            })
        else:
            findings.append({
                "agent": "Sector & Regulatory Agent",
                "severity": "CLEAN",
                "headline": "Favorable Industry Outlook",
                "detail": f"Sector Risk: {sector_risk}. {sector_desc}",
                "source": "RBI / SEBI Sectoral Bulletins"
            })

        # --- 5. Qualitative Credit Officer Field Inspection ---
        capacity_utilization = float(qualitative_notes.get("capacity_utilization_pct", 75.0))
        mgmt_assessment = qualitative_notes.get("management_assessment", "")
        officer_name = qualitative_notes.get("officer_name", "Credit Officer")
        visit_loc = qualitative_notes.get("inspection_location", "Premises")

        qualitative_adjustment_pts = 0.0
        if capacity_utilization < 50.0:
            qualitative_adjustment_pts -= 14.0
            findings.append({
                "agent": "Qualitative Field Officer Portal",
                "severity": "HIGH",
                "headline": f"Severe Plant Under-utilization ({capacity_utilization}%)",
                "detail": f"Inspection by {officer_name} at {visit_loc}: Plant operating at {capacity_utilization}%. Observation: {mgmt_assessment}",
                "source": "Credit Officer Physical Verification"
            })
        elif capacity_utilization >= 75.0:
            qualitative_adjustment_pts += 5.0
            findings.append({
                "agent": "Qualitative Field Officer Portal",
                "severity": "CLEAN",
                "headline": f"Robust On-ground Utilization ({capacity_utilization}%)",
                "detail": f"Verified by {officer_name}: Operations healthy. {mgmt_assessment}",
                "source": "Credit Officer Physical Verification"
            })
        else:
            findings.append({
                "agent": "Qualitative Field Officer Portal",
                "severity": "NEUTRAL",
                "headline": f"Moderate Operational Capacity ({capacity_utilization}%)",
                "detail": f"Verified by {officer_name}: Normal operations. {mgmt_assessment}",
                "source": "Credit Officer Physical Verification"
            })

        return {
            "findings": findings,
            "character_penalty_pts": min(character_penalty_pts, 40.0),
            "condition_penalty_pts": min(condition_penalty_pts, 20.0),
            "qualitative_adjustment_pts": qualitative_adjustment_pts,
            "capacity_utilization_pct": capacity_utilization,
            "officer_notes_summary": f"Inspected by {officer_name} at {visit_loc} (Capacity: {capacity_utilization}%). {mgmt_assessment}"
        }
