"""
FinSight360 - Institutional Credit Appraisal Memo (CAM) PDF Generator
Generates bank-compliant executive appraisal memos using ReportLab.
Author: FinSight360 Team (GL Bajaj IT / AKTU)
"""

import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from typing import Dict, Any

class CAMReportGenerator:
    def __init__(self, output_dir: str = "finsight360/reports"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def generate_pdf_cam(self, case_data: Dict[str, Any], appraisal_result: Dict[str, Any], chart_image_path: str) -> str:
        case_id = case_data.get("id", "case_cam")
        pdf_path = os.path.join(self.output_dir, f"CAM_{case_id.upper()}.pdf")

        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )

        styles = getSampleStyleSheet()

        # Custom Palette: Minimalist Warm Neutral (Espresso, Warm Beige, Charcoal)
        c_espresso = colors.HexColor("#2B1D14")
        c_warm_brown = colors.HexColor("#734423")
        c_charcoal = colors.HexColor("#221F1D")
        c_muted = colors.HexColor("#615A52")
        c_beige_bg = colors.HexColor("#F6F2EB")
        c_sand_border = colors.HexColor("#DDD5C7")
        c_alert_red = colors.HexColor("#8C2A24")
        c_approved_green = colors.HexColor("#265732")

        # Typography Styles
        title_style = ParagraphStyle(
            'CAMTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=16,
            leading=20,
            textColor=c_espresso,
            alignment=0
        )
        subtitle_style = ParagraphStyle(
            'CAMSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=12,
            textColor=c_muted
        )
        sec_heading = ParagraphStyle(
            'CAMSection',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=11,
            leading=15,
            textColor=c_warm_brown,
            spaceBefore=10,
            spaceAfter=4
        )
        body_style = ParagraphStyle(
            'CAMBody',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=12,
            textColor=c_charcoal
        )
        bold_style = ParagraphStyle(
            'CAMBold',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=8.5,
            leading=12,
            textColor=c_charcoal
        )

        story = []

        # --- HEADER ---
        header_data = [
            [
                Paragraph("<b>FINSIGHT360 | CORPORATE CREDIT APPRAISAL ENGINE</b>", title_style),
                Paragraph("<b>CONFIDENTIAL</b><br/>Credit Committee Memo", ParagraphStyle('RAlign', parent=subtitle_style, alignment=2))
            ],
            [
                Paragraph(f"Borrower: <b>{case_data.get('name')}</b> | CIN: {case_data.get('cin')}", subtitle_style),
                Paragraph(f"Date: 26-Nov-2026 | Case ID: {case_id.upper()}", ParagraphStyle('RAlign2', parent=subtitle_style, alignment=2))
            ]
        ]
        t_header = Table(header_data, colWidths=[4.2 * inch, 3.1 * inch])
        t_header.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 2),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(t_header)
        story.append(HRFlowable(width="100%", thickness=1.5, color=c_espresso, spaceAfter=8, spaceBefore=4))

        # --- DECISION BADGE & EXECUTIVE SUMMARY ---
        decision = appraisal_result.get("decision", "PENDING")
        score = appraisal_result.get("credit_score", 0.0)
        rec_amount = appraisal_result.get("sanction_amount_cr", 0.0)
        rec_rate = appraisal_result.get("interest_rate_pct", 0.0)

        badge_color = c_approved_green if decision == "APPROVED" else (c_alert_red if decision == "REJECTED" else c_warm_brown)
        badge_text = f"DECISION: {decision.replace('_', ' ')} (SCORE: {score}/100)"

        exec_summary_data = [
            [
                Paragraph(f"<font color='{badge_color.hexval()}'><b>{badge_text}</b></font>", bold_style),
                Paragraph(f"<b>Recommended Limit:</b> ₹{rec_amount:.2f} Cr @ {rec_rate}% p.a.", bold_style)
            ],
            [
                Paragraph(f"<b>Appraisal Rationale:</b> {appraisal_result.get('decision_summary')}", body_style),
                Paragraph(f"<b>Facility Requested:</b> ₹{case_data.get('facility_requested', {}).get('amount_cr', 0.0):.2f} Cr ({case_data.get('facility_requested', {}).get('type')})", body_style)
            ]
        ]
        t_exec = Table(exec_summary_data, colWidths=[4.8 * inch, 2.5 * inch])
        t_exec.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), c_beige_bg),
            ('BOX', (0,0), (-1,-1), 0.8, c_sand_border),
            ('INNERGRID', (0,0), (-1,-1), 0.5, c_sand_border),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(t_exec)
        story.append(Spacer(1, 8))

        # --- SECTION 1: 5 Cs SCORECARD & FINANCIAL RATIOS ---
        story.append(Paragraph("1. The 5 Cs of Credit & Financial Health Scorecard", sec_heading))
        ratios = appraisal_result.get("ratios", {})
        five_cs = appraisal_result.get("five_cs_scores", {})
        five_max = appraisal_result.get("five_cs_max", {})

        score_table_data = [
            [
                Paragraph("<b>Credit 'C' Pillar</b>", bold_style),
                Paragraph("<b>Score / Max</b>", bold_style),
                Paragraph("<b>Key Financial Ratio / Signal</b>", bold_style),
                Paragraph("<b>Observed Value</b>", bold_style),
                Paragraph("<b>Prudential Benchmark</b>", bold_style)
            ],
            [
                Paragraph("<b>Character</b>", body_style),
                Paragraph(f"<b>{five_cs.get('character')}/{five_max.get('character')}</b>", body_style),
                Paragraph("CIBIL CMR / Repayment DPD", body_style),
                Paragraph(f"Rank {case_data.get('financials', {}).get('cibil_cmr_rank')} (DPD {case_data.get('financials', {}).get('dpd_max')}d)", body_style),
                Paragraph("CMR 1-3 | 0 DPD", body_style)
            ],
            [
                Paragraph("<b>Capacity</b>", body_style),
                Paragraph(f"<b>{five_cs.get('capacity')}/{five_max.get('capacity')}</b>", body_style),
                Paragraph("Debt Service Coverage (DSCR)", body_style),
                Paragraph(f"<b>{ratios.get('dscr')}x</b>", body_style),
                Paragraph(">= 1.25x", body_style)
            ],
            [
                Paragraph("<b>Capital</b>", body_style),
                Paragraph(f"<b>{five_cs.get('capital')}/{five_max.get('capital')}</b>", body_style),
                Paragraph("Leverage (Debt-to-Equity)", body_style),
                Paragraph(f"<b>{ratios.get('de_ratio')}x</b>", body_style),
                Paragraph("<= 2.0x", body_style)
            ],
            [
                Paragraph("<b>Collateral</b>", body_style),
                Paragraph(f"<b>{five_cs.get('collateral')}/{five_max.get('collateral')}</b>", body_style),
                Paragraph("Asset Coverage Ratio (ACR)", body_style),
                Paragraph(f"<b>{ratios.get('acr')}x</b>", body_style),
                Paragraph(">= 1.33x", body_style)
            ],
            [
                Paragraph("<b>Conditions</b>", body_style),
                Paragraph(f"<b>{five_cs.get('conditions')}/{five_max.get('conditions')}</b>", body_style),
                Paragraph("On-site Plant Capacity Util.", body_style),
                Paragraph(f"<b>{case_data.get('qualitative_notes', {}).get('capacity_utilization_pct')}%</b>", body_style),
                Paragraph(">= 70%", body_style)
            ],
            [
                Paragraph("<b>AGGREGATE CREDIT SCORE</b>", bold_style),
                Paragraph(f"<b>{score} / 100</b>", bold_style),
                Paragraph("Operating Profit (ICR) / EBITDA", bold_style),
                Paragraph(f"ICR {ratios.get('icr')}x | {ratios.get('ebitda_margin_pct')}%", bold_style),
                Paragraph("Threshold: 60/100", bold_style)
            ]
        ]
        t_score = Table(score_table_data, colWidths=[1.4*inch, 1.1*inch, 2.1*inch, 1.5*inch, 1.2*inch])
        t_score.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_beige_bg),
            ('BOX', (0,0), (-1,-1), 0.6, c_sand_border),
            ('INNERGRID', (0,0), (-1,-1), 0.5, c_sand_border),
            ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#EAE3D5")),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 5),
            ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t_score)
        story.append(Spacer(1, 6))

        # --- SECTION 2: PILLAR 1 GST x BANKING FRAUD TRIANGULATION ---
        story.append(Paragraph("2. Pillar 1: GST Return vs. Banking Inflow Cross-Validation", sec_heading))
        gst = case_data.get("gst_records", {})
        bank = case_data.get("bank_records", {})
        ing_metrics = appraisal_result.get("ingestion_metrics", {})

        gst_data = [
            [
                Paragraph("<b>GSTR-3B Declared Sales</b>", bold_style),
                Paragraph("<b>GSTR-2A Auto Inward</b>", bold_style),
                Paragraph("<b>SBI/PNB Verified Credits</b>", bold_style),
                Paragraph("<b>Turnover Gap %</b>", bold_style),
                Paragraph("<b>Cheque Bounces</b>", bold_style),
                Paragraph("<b>Circular Invoicing Risk</b>", bold_style)
            ],
            [
                Paragraph(f"₹{gst.get('gstr3b_annual_sales_cr', 0.0):.2f} Cr", body_style),
                Paragraph(f"₹{gst.get('gstr2a_annual_purchases_cr', 0.0):.2f} Cr", body_style),
                Paragraph(f"₹{bank.get('bank_total_credits_cr', 0.0):.2f} Cr", body_style),
                Paragraph(f"{ing_metrics.get('turnover_divergence_pct', 0.0)}%", body_style),
                Paragraph(f"{bank.get('cheque_bounces_outward', 0)} outward", body_style),
                Paragraph(f"{'CRITICAL MISMATCH' if ing_metrics.get('purchase_ratio_pct', 100) < 25 else 'Low / Concordant'}", bold_style)
            ]
        ]
        t_gst = Table(gst_data, colWidths=[1.3*inch, 1.3*inch, 1.4*inch, 1.0*inch, 1.0*inch, 1.3*inch])
        t_gst.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), c_beige_bg),
            ('BOX', (0,0), (-1,-1), 0.6, c_sand_border),
            ('INNERGRID', (0,0), (-1,-1), 0.5, c_sand_border),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 5),
            ('RIGHTPADDING', (0,0), (-1,-1), 5),
        ]))
        story.append(t_gst)
        story.append(Spacer(1, 6))

        # --- SECTION 3: EMBEDDED SHAP WATERFALL PLOT ---
        if os.path.exists(chart_image_path):
            story.append(Paragraph("3. Pillar 3: Explainable Machine Learning (SHAP Waterfall Attribution)", sec_heading))
            story.append(Paragraph("Every point addition or deduction from the baseline risk score (52.0) is mathematically traceable to verifiable documents:", subtitle_style))
            story.append(Spacer(1, 4))
            img = Image(chart_image_path, width=7.1 * inch, height=3.6 * inch)
            story.append(img)
            story.append(Spacer(1, 6))

        # --- SECTION 4: QUALITATIVE NOTES & SIGNATURES ---
        story.append(Paragraph("4. Credit Officer Qualitative On-site Observation & Covenants", sec_heading))
        notes = case_data.get("qualitative_notes", {})
        notes_text = f"<b>Inspected by {notes.get('officer_name')} on {notes.get('site_visit_date')} at {notes.get('inspection_location')}:</b> " \
                     f"Operational utilization observed at {notes.get('capacity_utilization_pct')}%. " \
                     f"Assessment: {notes.get('management_assessment')} Inventory Status: {notes.get('raw_materials_observed')}"
        story.append(Paragraph(notes_text, body_style))
        story.append(Spacer(1, 8))

        # Signatures
        sig_data = [
            [
                Paragraph("<b>Prepared by:</b><br/><br/>_______________________<br/>Lead Credit Underwriter", subtitle_style),
                Paragraph("<b>Verified by:</b><br/><br/>_______________________<br/>Risk & Fraud Monitoring Cell", subtitle_style),
                Paragraph("<b>Sanction Approval:</b><br/><br/>_______________________<br/>Credit Committee Authority", subtitle_style)
            ]
        ]
        t_sig = Table(sig_data, colWidths=[2.4*inch, 2.4*inch, 2.5*inch])
        t_sig.setStyle(TableStyle([
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(t_sig)

        doc.build(story)
        return pdf_path
