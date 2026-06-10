import io
from datetime import date, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from backend.models.domain import AnalyticsSnapshot, DailyReview, WorkspaceSnapshot, Workspace

def get_base_styles():
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    title_style.alignment = 1 # Center
    
    subtitle_style = styles['Heading2']
    subtitle_style.textColor = colors.HexColor("#4F46E5") # Primary color roughly
    
    normal_style = styles['Normal']
    normal_style.fontSize = 10
    
    return styles, title_style, subtitle_style, normal_style

def generate_daily_pdf(db: Session, target_date: date) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles, title_style, subtitle_style, normal_style = get_base_styles()
    
    elements = []
    
    # Header
    elements.append(Paragraph(f"TaskFlow AI - Daily Report", title_style))
    elements.append(Paragraph(f"Date: {target_date.strftime('%B %d, %Y')}", styles['Heading3']))
    elements.append(Spacer(1, 20))
    
    # Fetch Data
    snapshot = db.query(AnalyticsSnapshot).filter(AnalyticsSnapshot.date == target_date).first()
    review = db.query(DailyReview).filter(DailyReview.date == target_date).first()
    
    if not snapshot:
        elements.append(Paragraph("No analytics data found for this date.", normal_style))
        doc.build(elements)
        buffer.seek(0)
        return buffer
        
    # Productivity Metrics
    elements.append(Paragraph("Productivity Metrics", subtitle_style))
    metrics_data = [
        ["Metric", "Value"],
        ["Productivity Score", f"{snapshot.productivity_score:.1f}%"],
        ["Task Efficiency", f"{snapshot.task_efficiency:.1f}%"],
        ["Habit Efficiency", f"{snapshot.habit_efficiency:.1f}%"],
        ["Completed Tasks", str(snapshot.completed_tasks)],
        ["Missed Tasks", str(snapshot.missed_tasks)],
        ["Completed Habits", str(snapshot.completed_habits)],
        ["Current Streak", str(snapshot.active_streaks)],
    ]
    
    t = Table(metrics_data, colWidths=[200, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F8FAFC")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0"))
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Review Data
    if review:
        elements.append(Paragraph("Daily Review", subtitle_style))
        review_data = [
            ["Subjective Metric", "Rating"],
            ["Perceived Productivity", f"{review.productivity_rating}/10" if review.productivity_rating else "N/A"],
            ["Mood", f"{review.mood}/5" if review.mood else "N/A"],
            ["Energy Level", f"{review.energy_level}/5" if review.energy_level else "N/A"],
            ["Stress Level", f"{review.stress_level}/5" if review.stress_level else "N/A"],
        ]
        rt = Table(review_data, colWidths=[200, 100])
        rt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F8FAFC")),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0"))
        ]))
        elements.append(rt)
        elements.append(Spacer(1, 20))
        
        if review.notes:
            elements.append(Paragraph("Notes & Reflections", subtitle_style))
            elements.append(Paragraph(review.notes, normal_style))
            
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generate_period_pdf(db: Session, title: str, start_date: date, end_date: date) -> io.BytesIO:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles, title_style, subtitle_style, normal_style = get_base_styles()
    
    elements = []
    
    # Header
    elements.append(Paragraph(f"TaskFlow AI - {title}", title_style))
    elements.append(Paragraph(f"Period: {start_date.strftime('%b %d, %Y')} to {end_date.strftime('%b %d, %Y')}", styles['Heading3']))
    elements.append(Spacer(1, 20))
    
    # Fetch Snapshots
    snapshots = db.query(AnalyticsSnapshot).filter(
        AnalyticsSnapshot.date >= start_date,
        AnalyticsSnapshot.date <= end_date
    ).all()
    
    if not snapshots:
        elements.append(Paragraph("No analytics data found for this period.", normal_style))
        doc.build(elements)
        buffer.seek(0)
        return buffer
        
    # Aggregate Metrics
    avg_score = sum(s.productivity_score for s in snapshots) / len(snapshots)
    avg_task_eff = sum(s.task_efficiency for s in snapshots) / len(snapshots)
    avg_habit_eff = sum(s.habit_efficiency for s in snapshots) / len(snapshots)
    
    best_day = max(snapshots, key=lambda s: s.productivity_score)
    worst_day = min(snapshots, key=lambda s: s.productivity_score)
    
    elements.append(Paragraph("Executive Summary", subtitle_style))
    
    summary_data = [
        ["Metric", "Value"],
        ["Average Productivity", f"{avg_score:.1f}%"],
        ["Average Task Efficiency", f"{avg_task_eff:.1f}%"],
        ["Average Habit Efficiency", f"{avg_habit_eff:.1f}%"],
        ["Best Day", f"{best_day.date.strftime('%b %d')} ({best_day.productivity_score:.1f}%)"],
        ["Worst Day", f"{worst_day.date.strftime('%b %d')} ({worst_day.productivity_score:.1f}%)"],
    ]
    
    t = Table(summary_data, colWidths=[200, 150])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F8FAFC")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0"))
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Workspace Rankings
    elements.append(Paragraph("Workspace Rankings", subtitle_style))
    
    ws_snapshots = db.query(WorkspaceSnapshot).filter(
        WorkspaceSnapshot.date >= start_date,
        WorkspaceSnapshot.date <= end_date
    ).all()
    
    ws_scores = {}
    ws_counts = {}
    
    for ws in ws_snapshots:
        ws_scores[ws.workspace_id] = ws_scores.get(ws.workspace_id, 0) + ws.overall_score
        ws_counts[ws.workspace_id] = ws_counts.get(ws.workspace_id, 0) + 1
        
    rankings = []
    for wid, total in ws_scores.items():
        avg = total / ws_counts[wid]
        ws_obj = db.query(Workspace).filter(Workspace.id == wid).first()
        name = ws_obj.name if ws_obj else f"ID: {wid}"
        rankings.append((name, avg))
        
    rankings.sort(key=lambda x: x[1], reverse=True)
    
    if rankings:
        rank_data = [["Rank", "Workspace", "Average Score"]]
        for idx, r in enumerate(rankings):
            rank_data.append([str(idx+1), r[0], f"{r[1]:.1f}%"])
            
        rt = Table(rank_data, colWidths=[50, 150, 100])
        rt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1E293B")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#F8FAFC")),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#E2E8F0"))
        ]))
        elements.append(rt)
    else:
        elements.append(Paragraph("No workspace data available.", normal_style))
        
    doc.build(elements)
    buffer.seek(0)
    return buffer

def generate_weekly_pdf(db: Session, end_date: date) -> io.BytesIO:
    start_date = end_date - timedelta(days=6)
    return generate_period_pdf(db, "Weekly Report", start_date, end_date)

def generate_monthly_pdf(db: Session, end_date: date) -> io.BytesIO:
    start_date = end_date - timedelta(days=29)
    return generate_period_pdf(db, "Monthly Report", start_date, end_date)
