from io import BytesIO
import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

def create_pdf(product, personas, feedback, interviews, journeys):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    story = [Paragraph("Virtual Customer Research Report", styles["Title"]),
             Spacer(1, 12),
             Paragraph(f"<b>Product:</b> {product}", styles["Normal"]),
             Paragraph(f"<b>Virtual customers simulated:</b> {len(personas)}", styles["Normal"]),
             Spacer(1, 12),
             Paragraph("Customer Persona Overview", styles["Heading2"])]
    data = [["Name", "Age", "Occupation", "Interests", "Budget"]]
    data += [[p["name"], str(p["age"]), p["occupation"], p.get("interests", "-"), p["budget"]] for p in personas[:35]]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#30245f")),
                               ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("GRID",(0,0),(-1,-1),0.4,colors.grey),
                               ("FONTSIZE",(0,0),(-1,-1),8),("PADDING",(0,0),(-1,-1),5)]))
    story += [table, Spacer(1, 12), Paragraph("Feature Rating Analysis", styles["Heading2"])]
    if feedback:
        df = pd.DataFrame(feedback)
        summary = df.groupby("feature")["rating"].mean().round(2).reset_index()
        tdata = [["Feature", "Average rating"]] + summary.values.tolist()
        t = Table(tdata, repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#5147a8")),
                               ("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("GRID",(0,0),(-1,-1),0.4,colors.grey),("PADDING",(0,0),(-1,-1),5)]))
        story.append(t)
    story += [Spacer(1, 12), Paragraph("Sample Virtual Interviews", styles["Heading2"])]
    for x in interviews[:15]:
        story.append(Paragraph(f"<b>{x['user']}:</b> {x['answer']}", styles["Normal"]))
        story.append(Spacer(1, 5))
    story += [Spacer(1, 10), Paragraph("Simulated Customer Journeys", styles["Heading2"])]
    for j in journeys[:10]:
        story.append(Paragraph(f"<b>{j['user']}:</b> {' → '.join(j['journey'])}", styles["Normal"]))
    story += [Spacer(1, 12), Paragraph(
        "Note: All customers and results in this report are synthetic simulations. "
        "They are useful for early product exploration and do not replace research with real customers.",
        styles["Italic"])]
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
