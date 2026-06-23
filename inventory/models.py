from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Administrateur'),
        ('TECH_MANAGER', 'Responsable Technique'),
        ('TECHNICIAN', 'Technicien'),
        ('STANDARD', 'Employé Standard'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STANDARD')
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True, verbose_name="Photo de profil")

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Libellé")
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=255, verbose_name="Nom")
    address = models.TextField(blank=True, null=True, verbose_name="Adresse")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Téléphone")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    material_type = models.CharField(max_length=255, blank=True, null=True, verbose_name="Type de matériel fourni")

    def __str__(self):
        return self.name

class Equipment(models.Model):
    STATUS_CHOICES = (
        ('GOOD', 'En bon état'),
        ('DEFECTIVE', 'En panne / Défectueux'),
        ('IN_MAINTENANCE', 'En maintenance'),
        ('OUT_OF_SERVICE', 'Hors service'),
    )
    
    ALLOCATION_CHOICES = (
        ('AFFECTABLE', 'Affectable'),
        ('AFFECTE', 'Affecté'),
        ('LOUE', 'Loué'),
    )

    reference = models.CharField(max_length=100, unique=True, verbose_name="Référence")
    designation = models.CharField(max_length=255, verbose_name="Désignation")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, verbose_name="Catégorie")
    brand = models.CharField(max_length=100, blank=True, null=True, verbose_name="Marque")
    model_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="Modèle")
    serial_number = models.CharField(max_length=255, blank=True, null=True, verbose_name="Numéro de série")
    acquisition_date = models.DateField(blank=True, null=True, verbose_name="Date d'acquisition")
    acquisition_value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Valeur d'acquisition")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='GOOD', verbose_name="État")
    allocation_type = models.CharField(max_length=20, choices=ALLOCATION_CHOICES, default='AFFECTABLE', verbose_name="Disponibilité")
    location = models.CharField(max_length=255, blank=True, null=True, verbose_name="Localisation")
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, verbose_name="Fournisseur")
    specifications = models.TextField(blank=True, null=True, verbose_name="Caractéristiques Techniques (Résolution, Débit, etc.)")

    def __str__(self):
        return f"{self.reference} - {self.designation}"

class Assignment(models.Model):
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name="Matériel")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur")
    department = models.CharField(max_length=255, verbose_name="Service")
    assignment_date = models.DateTimeField(auto_now_add=True, verbose_name="Date d'affectation")
    return_date = models.DateTimeField(blank=True, null=True, verbose_name="Date de retour")
    is_definitive = models.BooleanField(default=False, verbose_name="Affectation définitive")

    def __str__(self):
        return f"{self.equipment} affecté à {self.user}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.return_date:
            self.equipment.allocation_type = 'AFFECTE'
        else:
            has_active = Assignment.objects.filter(equipment=self.equipment, return_date__isnull=True).exclude(pk=self.pk).exists()
            if not has_active:
                self.equipment.allocation_type = 'AFFECTABLE'
        self.equipment.save()

    def delete(self, *args, **kwargs):
        eq = self.equipment
        super().delete(*args, **kwargs)
        has_active = Assignment.objects.filter(equipment=eq, return_date__isnull=True).exists()
        if not has_active:
            eq.allocation_type = 'AFFECTABLE'
            eq.save()

class Maintenance(models.Model):
    TYPE_CHOICES = (
        ('PREVENTIVE', 'Préventive'),
        ('CORRECTIVE', 'Corrective'),
    )
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name="Matériel")
    maintenance_type = models.CharField(max_length=20, choices=TYPE_CHOICES, verbose_name="Type")
    date_planned = models.DateField(blank=True, null=True, verbose_name="Date prévue")
    date_executed = models.DateField(blank=True, null=True, verbose_name="Date d'exécution")
    description = models.TextField(verbose_name="Description / Nature de la panne")
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Coût")
    duration_hours = models.PositiveIntegerField(blank=True, null=True, verbose_name="Durée (en heures)")
    responsible = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name="Responsable")

    def __str__(self):
        return f"Maintenance {self.get_maintenance_type_display()} - {self.equipment}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.date_executed:
            self.equipment.status = 'IN_MAINTENANCE'
        else:
            self.equipment.status = 'GOOD'
        self.equipment.save()

    def delete(self, *args, **kwargs):
        eq = self.equipment
        super().delete(*args, **kwargs)
        has_active_maint = Maintenance.objects.filter(equipment=eq, date_executed__isnull=True).exists()
        if not has_active_maint:
            eq.status = 'GOOD'
            eq.save()

