import os
import django

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mytv_project.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def seed_users():
    print("Création de 10 utilisateurs de test...")

    users_data = [
        {"username": "directeur_admin", "role": "ADMIN", "first_name": "Jean", "last_name": "Directeur"},
        {"username": "responsable_tech", "role": "TECH_MANAGER", "first_name": "Marc", "last_name": "Responsable"},
        {"username": "technicien_1", "role": "TECHNICIAN", "first_name": "Luc", "last_name": "Tech"},
        {"username": "technicien_2", "role": "TECHNICIAN", "first_name": "Sophie", "last_name": "Tech"},
        {"username": "technicien_3", "role": "TECHNICIAN", "first_name": "Paul", "last_name": "Tech"},
        {"username": "employe_1", "role": "STANDARD", "first_name": "Alice", "last_name": "Standard"},
        {"username": "employe_2", "role": "STANDARD", "first_name": "Bob", "last_name": "Standard"},
        {"username": "employe_3", "role": "STANDARD", "first_name": "Claire", "last_name": "Standard"},
        {"username": "employe_4", "role": "STANDARD", "first_name": "David", "last_name": "Standard"},
        {"username": "employe_5", "role": "STANDARD", "first_name": "Emma", "last_name": "Standard"},
    ]

    created_count = 0
    for data in users_data:
        username = data["username"]
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                password="password123", # Mot de passe par défaut pour tous
                first_name=data["first_name"],
                last_name=data["last_name"],
                role=data["role"]
            )
            created_count += 1
            print(f"Créé: {username} (Rôle: {data['role']})")
        else:
            print(f"Ignoré: {username} existe déjà.")

    print(f"\nOpération terminée. {created_count} utilisateurs ajoutés.")
    print("Le mot de passe pour tous ces comptes est : password123")

if __name__ == '__main__':
    seed_users()
