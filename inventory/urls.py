from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    path('equipments/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:pk>/', views.equipment_detail, name='equipment_detail'),
    path('equipment/<int:pk>/update/', views.equipment_update, name='equipment_update'),
    path('equipment/<int:pk>/delete/', views.equipment_delete, name='equipment_delete'),
    path('equipment/<int:pk>/report-breakdown/', views.report_breakdown, name='report_breakdown'),
    
    path('profile/', views.user_profile, name='profile'),
    
    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/<int:pk>/edit/', views.assignment_update, name='assignment_update'),
    path('assignments/<int:pk>/delete/', views.assignment_delete, name='assignment_delete'),
    path('assignments/<int:pk>/return/', views.assignment_return, name='assignment_return'),
    
    path('maintenances/', views.maintenance_list, name='maintenance_list'),
    path('maintenances/<int:pk>/edit/', views.maintenance_update, name='maintenance_update'),
    path('maintenances/<int:pk>/delete/', views.maintenance_delete, name='maintenance_delete'),
    path('maintenances/<int:pk>/complete/', views.maintenance_complete, name='maintenance_complete'),
    
    path('users/', views.user_list, name='user_list'),
    path('users/<int:pk>/', views.user_detail, name='user_detail'),
    path('users/<int:pk>/edit/', views.user_update, name='user_update'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),
    path('users/<int:pk>/toggle-active/', views.user_toggle_active, name='user_toggle_active'),
    
    path('categories/', views.category_list, name='category_list'),
    path('categories/<int:pk>/edit/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/<int:pk>/edit/', views.supplier_update, name='supplier_update'),
    path('suppliers/<int:pk>/delete/', views.supplier_delete, name='supplier_delete'),
    
    path('reports/', views.reports_dashboard, name='reports_dashboard'),
    path('reports/export/<str:report_type>/<str:format>/', views.export_report, name='export_report'),
]
