from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Category, Supplier, Equipment, Assignment, Maintenance

admin.site.register(User, UserAdmin)
admin.site.register(Category)
admin.site.register(Supplier)

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ('reference', 'designation', 'category', 'status', 'supplier')
    list_filter = ('status', 'category')
    search_fields = ('reference', 'designation', 'serial_number')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('equipment', 'user', 'department', 'assignment_date', 'return_date')
    list_filter = ('department', 'assignment_date')

@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ('equipment', 'maintenance_type', 'date_planned', 'date_executed', 'cost')
    list_filter = ('maintenance_type', 'date_planned')
