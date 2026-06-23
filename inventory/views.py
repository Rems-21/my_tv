import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model
from django.db.models import Count
from django.contrib import messages
from django.utils import timezone
from .models import Equipment, Assignment, Maintenance, Category, Supplier
from .forms import EquipmentForm, AssignmentForm, MaintenanceForm, UserCreationFormCustom, CategoryForm, SupplierForm, UserProfileUpdateForm
from .decorators import role_required

User = get_user_model()

@login_required
def dashboard(request):
    if request.user.role == 'STANDARD':
        active_assignments = Assignment.objects.filter(user=request.user, return_date__isnull=True).order_by('-assignment_date')
        my_maintenances = Maintenance.objects.filter(equipment__assignment__user=request.user).order_by('-date_planned')[:5]
        
        return render(request, 'inventory/employee_dashboard.html', {
            'active_assignments': active_assignments,
            'my_maintenances': my_maintenances,
            'total_equipments': active_assignments.count(),
            'total_maintenances': Maintenance.objects.filter(equipment__assignment__user=request.user).count(),
        })
    elif request.user.role == 'TECHNICIAN':
        pending_maintenances = Maintenance.objects.filter(date_executed__isnull=True).order_by('-id')
        my_completed = Maintenance.objects.filter(responsible=request.user, date_executed__isnull=False).order_by('-date_executed')[:5]
        
        return render(request, 'inventory/technician_dashboard.html', {
            'pending_maintenances': pending_maintenances,
            'my_completed': my_completed,
            'total_pending': pending_maintenances.count(),
            'total_completed': Maintenance.objects.filter(responsible=request.user, date_executed__isnull=False).count(),
        })
        
    total_equipments = Equipment.objects.count()
    total_assignments = Assignment.objects.count()
    total_maintenances = Maintenance.objects.count()
    total_users = User.objects.filter(is_active=True).count()

    today = timezone.now().date()
    months_labels = []
    equipments_data = []
    maintenances_data = []
    
    month_names = {
        1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
        5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
        9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
    }

    for i in range(5, -1, -1):
        target_month = today.month - i
        target_year = today.year
        if target_month <= 0:
            target_month += 12
            target_year -= 1
            
        months_labels.append(f"{month_names[target_month]} {target_year}")
        
        equip_count = Equipment.objects.filter(
            acquisition_date__year=target_year,
            acquisition_date__month=target_month
        ).count()
        equipments_data.append(equip_count)
        
        maint_count = Maintenance.objects.filter(
            date_planned__year=target_year,
            date_planned__month=target_month
        ).count()
        maintenances_data.append(maint_count)

    import json
    return render(request, 'inventory/dashboard.html', {
        'total_equipments': total_equipments,
        'total_assignments': total_assignments,
        'total_maintenances': total_maintenances,
        'total_users': total_users,
        'months_labels_json': json.dumps(months_labels),
        'equipments_data_json': json.dumps(equipments_data),
        'maintenances_data_json': json.dumps(maintenances_data),
    })

# --- EQUIPMENTS ---
@login_required
def equipment_list(request):
    if request.user.role in ['STANDARD', 'TECHNICIAN']:
        equipments = Equipment.objects.filter(assignment__user=request.user, assignment__return_date__isnull=True).order_by('-id').distinct()
        available_equipments = Equipment.objects.filter(status='GOOD', allocation_type='AFFECTABLE').order_by('-id')
    else:
        equipments = Equipment.objects.all().order_by('-id')
        available_equipments = None
        
    form = EquipmentForm()
    show_modal = False
    
    if request.method == 'POST':
        if request.user.role not in ['ADMIN', 'TECH_MANAGER']:
            raise PermissionDenied
        form = EquipmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('equipment_list')
        else:
            show_modal = True

    return render(request, 'inventory/equipment_list.html', {
        'equipments': equipments, 
        'available_equipments': available_equipments,
        'form': form,
        'show_modal': show_modal
    })

@login_required
def equipment_detail(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    if request.user.role == 'STANDARD':
        is_assigned = equipment.assignment_set.filter(user=request.user, return_date__isnull=True).exists()
        is_available = equipment.status == 'GOOD' and equipment.allocation_type == 'AFFECTABLE'
        if not (is_assigned or is_available):
            raise PermissionDenied

    assignments = equipment.assignment_set.all().order_by('-assignment_date')
    
    maintenances_chrono = equipment.maintenance_set.all().order_by('date_planned', 'id')
    chart_labels = []
    chart_costs = []
    
    for m in maintenances_chrono:
        d = m.date_executed or m.date_planned
        if d:
            chart_labels.append(d.strftime('%d/%m/%Y'))
            chart_costs.append(float(m.cost))
            
    chart_data = {
        'labels': chart_labels,
        'data': chart_costs
    }

    maintenances = equipment.maintenance_set.all().order_by('-date_planned', '-id')
    return render(request, 'inventory/equipment_detail.html', {
        'equipment': equipment,
        'assignments': assignments,
        'maintenances': maintenances,
        'chart_data': json.dumps(chart_data)
    })

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def equipment_update(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    if request.method == 'POST':
        form = EquipmentForm(request.POST, instance=equipment)
        if form.is_valid():
            form.save()
            return redirect('equipment_list')
    else:
        form = EquipmentForm(instance=equipment)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Équipement', 'back_url': 'equipment_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def equipment_delete(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    if request.method == 'POST':
        equipment.delete()
        messages.success(request, 'Équipement supprimé avec succès.')
        return redirect('equipment_list')
    return render(request, 'inventory/equipment_confirm_delete.html', {'equipment': equipment})

@login_required
def report_breakdown(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    # Vérifier que l'utilisateur a bien cet équipement affecté
    if request.user.role == 'STANDARD':
        is_assigned = equipment.assignment_set.filter(user=request.user, return_date__isnull=True).exists()
        if not is_assigned:
            raise PermissionDenied
            
    from .forms import BreakdownReportForm
    if request.method == 'POST':
        form = BreakdownReportForm(request.POST)
        if form.is_valid():
            maintenance = form.save(commit=False)
            maintenance.equipment = equipment
            maintenance.maintenance_type = 'CORRECTIVE'
            # Par défaut, pas de date_planned, on vient juste de la signaler
            maintenance.save()
            messages.success(request, 'Panne signalée avec succès. L\'équipe technique a été informée.')
            return redirect('equipment_list')
    else:
        form = BreakdownReportForm()
        
    return render(request, 'inventory/report_breakdown.html', {'form': form, 'equipment': equipment})

# --- ASSIGNMENTS ---
@login_required
def assignment_list(request):
    if request.user.role == 'STANDARD':
        assignments = Assignment.objects.filter(user=request.user).order_by('-assignment_date')
    elif request.user.role == 'TECHNICIAN':
        return redirect('dashboard')
    else:
        assignments = Assignment.objects.all().order_by('-assignment_date')
        
    form = AssignmentForm()
    show_modal = False
    
    if request.method == 'POST':
        if request.user.role not in ['ADMIN', 'TECH_MANAGER', 'TECHNICIAN']:
            raise PermissionDenied
        form = AssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('assignment_list')
        else:
            show_modal = True

    return render(request, 'inventory/assignment_list.html', {
        'assignments': assignments,
        'form': form,
        'show_modal': show_modal
    })

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def assignment_update(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.method == 'POST':
        form = AssignmentForm(request.POST, instance=assignment)
        if form.is_valid():
            form.save()
            return redirect('assignment_list')
    else:
        form = AssignmentForm(instance=assignment)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Affectation', 'back_url': 'assignment_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def assignment_delete(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.method == 'POST':
        assignment.delete()
        return redirect('assignment_list')
    return render(request, 'inventory/generic_confirm_delete.html', {'object_name': f"Affectation de {assignment.equipment.designation}", 'back_url': 'assignment_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def assignment_return(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    if request.method == 'POST':
        assignment.return_date = timezone.now()
        assignment.save()
        messages.success(request, 'Matériel marqué comme retourné.')
    return redirect('assignment_list')

# --- MAINTENANCES ---
@login_required
@role_required('ADMIN', 'TECH_MANAGER', 'TECHNICIAN')
def maintenance_list(request):
    maintenances = Maintenance.objects.all().order_by('-id')
    form = MaintenanceForm()
    show_modal = False
    
    if request.method == 'POST':
        if request.user.role == 'TECH_MANAGER':
            raise PermissionDenied
        form = MaintenanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('maintenance_list')
        else:
            show_modal = True

    return render(request, 'inventory/maintenance_list.html', {
        'maintenances': maintenances,
        'form': form,
        'show_modal': show_modal
    })

@login_required
@role_required('ADMIN', 'TECH_MANAGER', 'TECHNICIAN')
def maintenance_update(request, pk):
    maintenance = get_object_or_404(Maintenance, pk=pk)
    if maintenance.date_executed:
        messages.error(request, "Impossible de modifier une maintenance terminée.")
        return redirect('maintenance_list')
    if request.method == 'POST':
        form = MaintenanceForm(request.POST, instance=maintenance)
        if form.is_valid():
            form.save()
            return redirect('maintenance_list')
    else:
        form = MaintenanceForm(instance=maintenance)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Maintenance', 'back_url': 'maintenance_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER', 'TECHNICIAN')
def maintenance_delete(request, pk):
    maintenance = get_object_or_404(Maintenance, pk=pk)
    if maintenance.date_executed:
        messages.error(request, "Impossible de supprimer une maintenance terminée.")
        return redirect('maintenance_list')
    if request.method == 'POST':
        maintenance.delete()
        return redirect('maintenance_list')
    return render(request, 'inventory/generic_confirm_delete.html', {'object_name': f"Maintenance de {maintenance.equipment.designation}", 'back_url': 'maintenance_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER', 'TECHNICIAN')
def maintenance_complete(request, pk):
    maintenance = get_object_or_404(Maintenance, pk=pk)
    if request.method == 'POST':
        date_exec = request.POST.get('date_executed')
        duration = request.POST.get('duration_hours')
        cost = request.POST.get('cost')
        
        if date_exec:
            maintenance.date_executed = date_exec
        else:
            maintenance.date_executed = timezone.now().date()
            
        if duration:
            maintenance.duration_hours = int(duration)
            
        if cost:
            maintenance.cost = float(cost)
            
        maintenance.responsible = request.user
        maintenance.save()
        messages.success(request, 'Intervention clôturée avec succès (informations mises à jour).')
    return redirect('maintenance_list')

# --- USERS ---
@login_required
@role_required('ADMIN')
def user_list(request):
    users = User.objects.all().order_by('username')
    form = UserCreationFormCustom()
    show_modal = False
    
    if request.method == 'POST':
        form = UserCreationFormCustom(request.POST)
        if form.is_valid():
            form.save()
            return redirect('user_list')
        else:
            show_modal = True

    return render(request, 'inventory/user_list.html', {
        'users': users,
        'form': form,
        'show_modal': show_modal
    })

@login_required
@role_required('ADMIN')
def user_detail(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    assignments = user_obj.assignment_set.all().order_by('-assignment_date')
    return render(request, 'inventory/user_detail.html', {
        'user_obj': user_obj,
        'assignments': assignments
    })

@login_required
@role_required('ADMIN')
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserCreationFormCustom(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('user_list')
    else:
        form = UserCreationFormCustom(instance=user)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Utilisateur', 'back_url': 'user_list'})

@login_required
@role_required('ADMIN')
def user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        return redirect('user_list')
    return render(request, 'inventory/generic_confirm_delete.html', {'object_name': f"Utilisateur {user.username}", 'back_url': 'user_list'})

@login_required
@role_required('ADMIN')
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.is_active = not user.is_active
        user.save()
        status = "activé" if user.is_active else "désactivé"
        messages.success(request, f"L'utilisateur {user.username} a été {status}.")
    return redirect('user_list')

@login_required
def user_profile(request):
    assignments = request.user.assignment_set.all().order_by('-assignment_date')
    maintenances = Maintenance.objects.filter(equipment__assignment__user=request.user).order_by('-id')
    
    from .forms import UserProfileUpdateForm
    from django.contrib.auth.forms import PasswordChangeForm
    from django.contrib.auth import update_session_auth_hash
    
    info_form = UserProfileUpdateForm(instance=request.user)
    password_form = PasswordChangeForm(request.user)
    
    if request.method == 'POST':
        if 'update_info' in request.POST:
            info_form = UserProfileUpdateForm(request.POST, request.FILES, instance=request.user)
            if info_form.is_valid():
                info_form.save()
                messages.success(request, 'Vos informations ont été mises à jour avec succès.')
                return redirect('profile')
        elif 'update_password' in request.POST:
            password_form = PasswordChangeForm(request.user, request.POST)
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)  # Empêcher la déconnexion
                messages.success(request, 'Votre mot de passe a été mis à jour avec succès.')
                return redirect('profile')
                
    return render(request, 'inventory/profile.html', {
        'assignments': assignments,
        'maintenances': maintenances,
        'info_form': info_form,
        'password_form': password_form
    })


# --- CATEGORIES ---
@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def category_list(request):
    categories = Category.objects.all().order_by('name')
    form = CategoryForm()
    show_modal = False
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('category_list')
        else:
            show_modal = True

    return render(request, 'inventory/category_list.html', {
        'categories': categories,
        'form': form,
        'show_modal': show_modal
    })

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Catégorie', 'back_url': 'category_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == 'POST':
        category.delete()
        return redirect('category_list')
    return render(request, 'inventory/generic_confirm_delete.html', {'object_name': f"Catégorie {category.name}", 'back_url': 'category_list'})

# --- SUPPLIERS ---
@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def supplier_list(request):
    suppliers = Supplier.objects.all().order_by('name')
    form = SupplierForm()
    show_modal = False
    
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('supplier_list')
        else:
            show_modal = True

    return render(request, 'inventory/supplier_list.html', {
        'suppliers': suppliers,
        'form': form,
        'show_modal': show_modal
    })

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def supplier_update(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            return redirect('supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    return render(request, 'inventory/generic_form.html', {'form': form, 'action': 'Modifier', 'title': 'Fournisseur', 'back_url': 'supplier_list'})

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def supplier_delete(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        supplier.delete()
        return redirect('supplier_list')
    return render(request, 'inventory/generic_confirm_delete.html', {'object_name': f"Fournisseur {supplier.name}", 'back_url': 'supplier_list'})

# --- RAPPORTS ---
import json
from .reports import generate_excel, generate_pdf, get_chart_data

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def reports_dashboard(request):
    reports_config = [
        {'id': 'inventory', 'title': 'Inventaire Global', 'desc': 'Liste de tous les équipements', 'icon': 'fa-laptop'},
        {'id': 'category', 'title': 'Matériel par Catégorie', 'desc': 'Regroupement des équipements par catégorie', 'icon': 'fa-tags'},
        {'id': 'assignment', 'title': 'Matériel Affecté', 'desc': 'Liste des affectations en cours avec l\'utilisateur', 'icon': 'fa-users'},
        {'id': 'maintenance', 'title': 'Historique Maintenance', 'desc': 'Toutes les interventions effectuées ou planifiées', 'icon': 'fa-wrench'},
        {'id': 'stats', 'title': 'Statistiques de Pannes', 'desc': 'Nombre de pannes par équipement ou catégorie', 'icon': 'fa-bar-chart'}
    ]
    
    charts_json = {}
    for r in reports_config:
        info = get_chart_data(r['id'])
        if info:
            charts_json[r['id']] = info
            
    return render(request, 'inventory/reports_dashboard.html', {
        'reports_config': reports_config,
        'charts_json': json.dumps(charts_json)
    })

from django.http import HttpResponse

@login_required
@role_required('ADMIN', 'TECH_MANAGER')
def export_report(request, report_type, format):
    if format == 'excel':
        output, filename = generate_excel(report_type)
        response = HttpResponse(output.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    elif format == 'pdf':
        output, filename = generate_pdf(report_type)
        response = HttpResponse(output.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
    return redirect('reports_dashboard')
