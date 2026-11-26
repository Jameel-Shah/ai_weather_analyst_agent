import os
import re
from datetime import datetime
from xml.sax.saxutils import escape # makes text safe for reportlab

from langchain.tools import tool
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem)
from pathlib import Path

REPORT_DIR= Path(__file__).resolve().parent.parent/ 'reports'

@tool
def save_analysis_pdf(city: str, headline: str, summary: str, key_points: list[str], risk_level: str= 'N/A')-> str:
    '''Save a weather/storm/rain analysis as a news-style PDF report.
    headline: short news-style title. summary: 2-4 sentence overview.
    key_points: 3-6 short bullet facts with numbers and times.
    risk_level: e.g. Low/Moderate/High or Rain Likely/Unlikely.
    Returns the file path of the saved PDF.'''

    try:
        REPORT_DIR.makedir(parents= True, exist_ok=True)
        stamp= datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_city= re.sub(r'[^A-Za-z0-9]+', '_', city).strip('_') or 'city'
        path= str(REPORT_DIR / f'{safe_city}_{stamp}.pdf')

        styles= getSampleStyleSheet()
        doc= SimpleDocTemplate(path, pagesize= A4, leftMargin= 2 * cm, rightMargin= 2 * cm,
                               topMargin=2 * cm, bottomMargin= 2 * cm)

        story=[
            Paragraph(escape(headline), styles['Title']),
            Paragraph(f'City: {escape(city)} &nbsp;| &nbsp; Outlook: {escape(risk_level)}', styles['Heading3']),
            Paragraph(f'Generated: {datetime.now(): %Y-%m-%d %H:%M}', styles['Normal']),
            Spacer(1, 12),
            Paragraph(f'Summary', styles['Heading2']),
            Paragraph(escape(summary), styles['BodyText']),
            Spacer(1,12),
            ListFlowable(
                [ListItem(Paragraph(escape(p), styles['BodyText'])) for p in key_points],
                bulletType= 'bullet',
            ),
            Spacer(1, 18),
            Paragraph('This is a forecast-based analysis, not an official warning.'
                      'Follow local authorities for severe weather.', styles['Italic']),
        ]
        doc.build(story)
        return path # The UI will look for this path

    except Exception as e:
        return f'Could not save PDF: {type(e).__name__}: {e}'