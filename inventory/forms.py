from django import forms
from .models import Equipment, Assignment, Maintenance, Category, Supplier

class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = '__all__'
        widgets = {
            'acquisition_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = '__all__'
        widgets = {
            'return_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }
        labels = {
            'equipment': 'Matériel',
            'user': 'Utilisateur',
            'department': 'Service',
            'return_date': 'Date de retour (À remplir lors du retour du matériel)',
            'notes': 'Remarques'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ne pas afficher la date de retour lors de la création d'une affectation
        if not self.instance.pk and 'return_date' in self.fields:
            del self.fields['return_date']
            
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = ['equipment', 'maintenance_type', 'date_planned', 'date_executed', 'description', 'cost', 'duration_hours']
        widgets = {
            'date_planned': forms.DateInput(attrs={'type': 'date'}),
            'date_executed': forms.DateInput(attrs={'type': 'date'}),
            'equipment': forms.Select(attrs={'class': 'form-control'}),
            'maintenance_type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'cost': forms.NumberInput(attrs={'class': 'form-control'}),
            'duration_hours': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()

class UserCreationFormCustom(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

from .models import Category

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

class BreakdownReportForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        fields = ['description']
        labels = {'description': 'Description du problème'}
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Décrivez la panne ou le problème rencontré avec cet équipement...'}),
        }

class UserProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'profile_picture']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }

class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = '__all__'
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
