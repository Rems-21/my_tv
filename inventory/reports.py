import io
import os
from django.utils import timezone
from django.conf import settings
from .models import Equipment, Assignment, Maintenance, Category, Supplier
from django.db.models import Count
import xlsxwriter
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def get_report_data(report_type):
    # Returns title, headers, data
    if report_type == 'inventory':
        title = "Inventaire Global"
        headers = ["Reference", "Designation", "Categorie", "Etat", "Date Acquisition"]
        data = []
        for eq in Equipment.objects.all().select_related('category').order_by('reference'):
            data.append([
                eq.reference, 
                eq.designation, 
                eq.category.name if eq.category else "-", 
                eq.get_status_display(),
                eq.acquisition_date.strftime('%d/%m/%Y') if eq.acquisition_date else "-"
            ])
        return title, headers, data
        
    elif report_type == 'category':
        title = "Materiel par Categorie"
        headers = ["Categorie", "Nombre d'equipements"]
        data = []
        for cat in Category.objects.annotate(num_eq=Count('equipment')).order_by('-num_eq'):
            data.append([cat.name, str(cat.num_eq)])
        return title, headers, data
        
    elif report_type == 'assignment':
        title = "Materiel Affecte"
        headers = ["Utilisateur", "Equipement", "Ref", "Date d'affectation", "Type"]
        data = []
        for assign in Assignment.objects.filter(return_date__isnull=True).select_related('user', 'equipment').order_by('user__username'):
            data.append([
                assign.user.username,
                assign.equipment.designation,
                assign.equipment.reference,
                assign.assignment_date.strftime('%d/%m/%Y') if assign.assignment_date else "-",
                "Definitif" if assign.is_definitive else "Temporaire"
            ])
        return title, headers, data
        
    elif report_type == 'maintenance':
        title = "Historique Maintenance"
        headers = ["Equipement", "Date Prevue", "Date Executee", "Type", "Cout", "Responsable"]
        data = []
        for m in Maintenance.objects.all().select_related('equipment', 'responsible').order_by('-date_planned'):
            data.append([
                m.equipment.designation,
                m.date_planned.strftime('%d/%m/%Y') if m.date_planned else "-",
                m.date_executed.strftime('%d/%m/%Y') if m.date_executed else "En attente",
                m.get_maintenance_type_display(),
                f"{m.cost} FCFA" if m.cost else "-",
                m.responsible.username if m.responsible else "-"
            ])
        return title, headers, data
        
    elif report_type == 'stats':
        title = "Statistiques de Pannes"
        headers = ["Equipement", "Categorie", "Nombre de pannes"]
        data = []
        for eq in Equipment.objects.annotate(num_maint=Count('maintenance')).filter(num_maint__gt=0).order_by('-num_maint')[:5]:
            data.append([
                eq.designation,
                eq.category.name if eq.category else "-",
                str(eq.num_maint)
            ])
        return title, headers, data

    return "Rapport inconnu", [], []

def get_chart_data(report_type):
    chart_info = None
    if report_type == 'inventory':
        statuses = Equipment.objects.values('status').annotate(count=Count('status'))
        status_dict = dict(Equipment.STATUS_CHOICES)
        chart_info = {
            'type': 'pie',
            'labels': [status_dict.get(s['status'], s['status']) for s in statuses],
            'values': [s['count'] for s in statuses],
            'title': 'Repartition par Statut'
        }
    elif report_type == 'category':
        cats = Category.objects.annotate(num_eq=Count('equipment')).filter(num_eq__gt=0).order_by('-num_eq')
        chart_info = {
            'type': 'bar',
            'labels': [c.name for c in cats],
            'values': [c.num_eq for c in cats],
            'title': 'Equipements par Categorie'
        }
    elif report_type == 'assignment':
        counts = Assignment.objects.filter(return_date__isnull=True).values('is_definitive').annotate(c=Count('id'))
        labels = []
        values = []
        for row in counts:
            labels.append('Definitive' if row['is_definitive'] else 'Temporaire')
            values.append(row['c'])
        chart_info = {
            'type': 'pie',
            'labels': labels,
            'values': values,
            'title': 'Type d\'affectation'
        }
    elif report_type == 'maintenance':
        counts = Maintenance.objects.values('maintenance_type').annotate(c=Count('id'))
        labels = []
        values = []
        type_dict = dict(Maintenance.TYPE_CHOICES)
        for row in counts:
            labels.append(type_dict.get(row['maintenance_type'], row['maintenance_type']))
            values.append(row['c'])
        chart_info = {
            'type': 'pie',
            'labels': labels,
            'values': values,
            'title': 'Types de Maintenance'
        }
    elif report_type == 'stats':
        eqs = Equipment.objects.annotate(num_maint=Count('maintenance')).filter(num_maint__gt=0).order_by('-num_maint')[:5]
        chart_info = {
            'type': 'bar',
            'labels': [e.designation[:15] for e in eqs],
            'values': [e.num_maint for e in eqs],
            'title': 'Top 5 Pannes par Equipement'
        }
    return chart_info

def generate_excel(report_type):
    title, headers, data = get_report_data(report_type)
    chart_info = get_chart_data(report_type)
    
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    worksheet = workbook.add_worksheet(title[:31])
    
    header_format = workbook.add_format({'bold': True, 'font_color': 'white', 'bg_color': '#4e73df', 'border': 1})
    cell_format = workbook.add_format({'border': 1})
    title_format = workbook.add_format({'bold': True, 'font_size': 16})
    
    worksheet.write(0, 0, title, title_format)
    worksheet.write(1, 0, f"Genere le {timezone.now().strftime('%d/%m/%Y %H:%M')}")
    
    for col_num, header in enumerate(headers):
        worksheet.write(3, col_num, header, header_format)
        worksheet.set_column(col_num, col_num, max(len(header) + 5, 15))
        
    for row_num, row_data in enumerate(data, 4):
        for col_num, cell_data in enumerate(row_data):
            worksheet.write(row_num, col_num, cell_data, cell_format)
            
    if chart_info and chart_info['values']:
        chart_sheet = workbook.add_worksheet('ChartData')
        chart_sheet.hide()
        chart_sheet.write_column('A1', chart_info['labels'])
        chart_sheet.write_column('B1', chart_info['values'])
        
        chart_type = 'pie' if chart_info['type'] == 'pie' else 'column'
        chart = workbook.add_chart({'type': chart_type})
        
        n = len(chart_info['labels'])
        chart.add_series({
            'name': chart_info['title'],
            'categories': ['ChartData', 0, 0, n-1, 0],
            'values':     ['ChartData', 0, 1, n-1, 1],
        })
        chart.set_title({'name': chart_info['title']})
        
        insert_row = len(data) + 6
        worksheet.insert_chart(insert_row, 1, chart)
            
    workbook.close()
    output.seek(0)
    return output, f"{title.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d')}.xlsx"

def generate_pdf(report_type):
    title, headers, data = get_report_data(report_type)
    chart_info = get_chart_data(report_type)
    
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4)
    elements = []
    
    logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'logo.png')
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=150, height=75)
        logo.hAlign = 'CENTER'
        elements.append(logo)
        elements.append(Spacer(1, 10))
    
    styles = getSampleStyleSheet()
    title_style = styles['Heading1']
    title_style.alignment = 1 
    
    elements.append(Paragraph(title, title_style))
    elements.append(Paragraph(f"Genere le {timezone.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 20))
    
    if chart_info and chart_info['values']:
        # Plus d'espace pour la légende à droite
        fig, ax = plt.subplots(figsize=(6, 3))
        if chart_info['type'] == 'pie':
            wedges, texts, autotexts = ax.pie(chart_info['values'], autopct='%1.1f%%', startangle=90)
            ax.legend(wedges, chart_info['labels'], title="Légende", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
            ax.axis('equal')
        elif chart_info['type'] == 'bar':
            ax.bar(chart_info['labels'], chart_info['values'], color='#4e73df')
            plt.xticks(rotation=15, ha="right")
        
        plt.title(chart_info['title'])
        plt.tight_layout()
        
        imgdata = io.BytesIO()
        fig.savefig(imgdata, format='png', dpi=100)
        imgdata.seek(0)
        plt.close(fig)
        
        chart_img = Image(imgdata, width=350, height=210)
        chart_img.hAlign = 'CENTER'
        elements.append(chart_img)
        elements.append(Spacer(1, 20))
    
    table_data = [headers] + data
    t = Table(table_data)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#4e73df')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 10),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f8f9fc')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e3e6f0')),
        ('FONTSIZE', (0,1), (-1,-1), 8),
    ]))
    
    elements.append(t)
    doc.build(elements)
    
    output.seek(0)
    return output, f"{title.replace(' ', '_')}_{timezone.now().strftime('%Y%m%d')}.pdf"
