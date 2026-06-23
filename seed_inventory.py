import os
import django
import uuid

# Configuration de l'environnement Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mytv_project.settings')
django.setup()

from inventory.models import Equipment, Category

def get_or_create_cat(name):
    cat, _ = Category.objects.get_or_create(name=name)
    return cat

def create_item(cat_name, designation, brand, qty, specs_dict):
    cat = get_or_create_cat(cat_name)
    
    # Formatage des spécifications
    specs = "\n".join([f"{k}: {v}" for k, v in specs_dict.items()])
    
    for _ in range(qty):
        ref = f"{cat_name[:3].upper()}-{str(uuid.uuid4())[:6].upper()}"
        Equipment.objects.create(
            reference=ref,
            designation=designation,
            category=cat,
            brand=brand,
            specifications=specs,
            status='AVAILABLE'
        )

def seed_data():
    print("Nettoyage de la base de données...")
    # Optionnel: on peut vider les anciens équipements générés si on veut un clean start
    # Equipment.objects.all().delete()
    
    print("Insertion des données MyTV Channel...")

    # 1. Caméras professionnelles
    cam_specs = {
        "Fonction": "Captation vidéo",
        "Résolution": "Full HD (1920x1080) ou 4K",
        "Type de capteur": "CMOS",
        "Zoom optique": "20x à 40x",
        "Support d'enregistrement": "Carte SD/SSD",
        "Connectivité": "HDMI, SDI, USB",
        "Alimentation": "Batterie rechargeable"
    }
    create_item("Caméra", "Sony PXW-Z190", "Sony", 1, cam_specs)
    create_item("Caméra", "Panasonic AG-CX350", "Panasonic", 1, cam_specs)
    create_item("Caméra", "Canon XA75", "Canon", 1, cam_specs)

    # 2. Microphones
    create_item("Microphone", "Rode Wireless GO", "Rode", 10, {
        "Type": "Filaire",
        "Réponse en fréquence": "50 Hz à 18 kHz",
        "Sensibilité": "Haute",
        "Portée": "Jusqu'à 100 m (sans fil)",
        "Connectique": "Jack"
    })
    create_item("Microphone", "Shure SM58", "Shure", 10, {
        "Type": "Sans fil",
        "Réponse en fréquence": "51 Hz à 18 kHz",
        "Sensibilité": "Haute",
        "Portée": "Jusqu'à 100 m (sans fil)",
        "Connectique": "XLR"
    })

    # 3. Consoles de mixage
    create_item("Console Audio", "Yamaha MG20XU", "Yamaha", 2, {
        "Nombre d'entrées": "32 canaux",
        "Sorties audio": "XLR",
        "Égaliseur": "Intégré",
        "Effets audio": "Réverbération, compression",
        "Connectivité": "USB, Ethernet"
    })
    create_item("Console Audio", "Behringer X32", "Behringer", 1, {
        "Nombre d'entrées": "16 canaux",
        "Sorties audio": "XLR",
        "Égaliseur": "Intégré",
        "Effets audio": "Réverbération, compression",
        "Connectivité": "USB, Ethernet"
    })

    # 4. Ordinateurs de montage
    create_item("Montage", "Station HP i7/Ryzen7", "HP", 1, {
        "Processeur": "Intel Core i7/i9 ou AMD Ryzen 7",
        "Mémoire RAM": "64 Go",
        "Stockage": "SSD 2 To",
        "Carte graphique": "NVIDIA RTX",
        "Système d'exploitation": "Windows 11 Pro"
    })
    create_item("Montage", "Station HP i7/Ryzen8", "HP", 1, {
        "Processeur": "Intel Core i7/i9 ou AMD Ryzen 8",
        "Mémoire RAM": "32 Go",
        "Stockage": "SSD 2 To",
        "Carte graphique": "NVIDIA RTX",
        "Système d'exploitation": "Windows 11 Pro"
    })
    create_item("Montage", "Station DELL i7/Ryzen9", "DELL", 1, {
        "Processeur": "Intel Core i7/i9 ou AMD Ryzen 9",
        "Mémoire RAM": "32 Go",
        "Stockage": "SSD 2 To",
        "Carte graphique": "NVIDIA RTX",
        "Système d'exploitation": "Windows 11 Pro"
    })
    create_item("Montage", "Station HP i7/Ryzen10", "HP", 1, {
        "Processeur": "Intel Core i7/i9 ou AMD Ryzen 10",
        "Mémoire RAM": "16 Go",
        "Stockage": "SSD 1 To",
        "Carte graphique": "NVIDIA RTX",
        "Système d'exploitation": "Windows 11 Pro"
    })

    # 5. Serveurs de stockage
    create_item("Serveur", "Dell PowerEdge", "Dell", 1, {
        "Type": "Serveur NAS",
        "Capacité": "100 To",
        "RAID": "RAID 6",
        "Connexion": "Gigabit Ethernet",
        "Disponibilité": "24h/24"
    })

    # 6. Équipements réseau
    create_item("Réseau", "Routeur Principal", "Inconnue", 1, {
        "Débit": "Jusqu'à 1 Gbps",
        "Protocole": "TCP/IP",
        "Sécurité": "Firewall intégré",
        "Connexion": "Ethernet, Fibre"
    })
    create_item("Réseau", "Switch Administrable", "Inconnue", 4, {
        "Nombre de ports": "48",
        "Débit": "Gigabit Ethernet",
        "Gestion": "Administrable"
    })

    # 7. Régie vidéo
    create_item("Régie", "Blackmagic ATEM Television Studio", "Blackmagic", 1, {
        "Nombre d'entrées vidéo": "20",
        "Résolution supportée": "HD/4K",
        "Contrôle": "Temps réel",
        "Interface": "Écran tactile et boutons physiques"
    })

    # 8. Écrans de contrôle
    create_item("Moniteur", "SAMSUNG 55 pouces", "SAMSUNG", 6, {
        "Taille": "55 pouces",
        "Résolution": "Full HD ou 4K",
        "Technologie": "LED",
        "Entrées": "HDMI, SDI"
    })

    # 9. Équipements d'éclairage
    create_item("Éclairage", "Aputure 300D", "Aputure", 2, {
        "Type": "LED professionnel",
        "Puissance": "300 W",
        "Température couleur": "3200 K",
        "Durée de vie": "> 30 000 heures"
    })
    create_item("Éclairage", "Godox SL200W", "Godox", 4, {
        "Type": "LED professionnel",
        "Puissance": "301 W",
        "Température couleur": "3201 K",
        "Durée de vie": "> 30 000 heures"
    })

    # 10. Onduleurs (UPS)
    create_item("Onduleur", "APC Smart-UPS", "APC", 10, {
        "Puissance": "5 kVA",
        "Autonomie": "30 minutes",
        "Type": "Online",
        "Tension": "220 V"
    })
    create_item("Onduleur", "Eaton 9SX", "Eaton", 7, {
        "Puissance": "10 kVA",
        "Autonomie": "60 minutes",
        "Type": "Online",
        "Tension": "220 V"
    })

    # 11. Groupe électrogène
    create_item("Générateur", "Groupe YAMAHA 30kVA", "YAMAHA", 1, {
        "Puissance": "30 kVA",
        "Carburant": "Diesel",
        "Démarrage": "Automatique",
        "Autonomie": "12 heures"
    })

    # 12. Encodeurs et décodeurs
    create_item("Encodeur", "Encodeur vidéo", "Inconnue", 2, {
        "Compression vidéo": "H.264 / H.265",
        "Résolution": "HD/4K",
        "Sortie": "IP, HDMI, SDI"
    })

    total_items = Equipment.objects.count()
    print(f"L'importation est terminée avec succès. Il y a maintenant {total_items} équipements dans la base de données.")

if __name__ == '__main__':
    seed_data()
