# HR System

**Système de Gestion des Ressources Humaines complet et modulaire avec suivi des heures supplémentaires**

**🎓 Projet de Fin d'Année (PFA)**

---

## 📋 Présentation générale

### Objectif du projet

Ce projet vise à concevoir et développer une application web de gestion des ressources humaines, couvrant l'ensemble du cycle de vie des employés au sein d'une organisation : recrutement, gestion des effectifs, suivi de présence, paie et gestion des équipements informatiques. Le système intègre également un module avancé de gestion des heures supplémentaires avec import des données de pointage.

### Problématique métier

Les départements RH font face à des défis majeurs : gestion manuelle dispersée, absence de traçabilité, difficulté à coordonner les processus entre managers, RH et employés. Dans le contexte industriel, le suivi des heures supplémentaires représente un enjeu particulier avec des calculs chronophages et des risques d'erreur. Ce système répond à ces enjeux en centralisant toutes les opérations RH dans une plateforme unique et intuitive.

### Valeur ajoutée

- **Centralisation** : Une seule plateforme pour tous les processus RH
- **Contrôle d'accès granulaire** : Système de rôles et permissions personnalisables
- **Automatisation** : Import des données de pointage, calcul automatique HN/HS, génération de paie
- **Alertes proactives** : Notifications en cas de dépassement des limites d'heures supplémentaires
- **Traçabilité** : Historique complet des actions et données

---

## ⚙️ Fonctionnalités principales

### 🔐 Gestion des accès et rôles
- Création de rôles personnalisés (Admin, RH, Manager, Employé)
- Attribution de permissions CRUD par module
- Système d'authentification sécurisé

### 👥 Gestion des employés
- Fiches employés complètes (informations personnelles, contrat, affectation)
- Recherche et filtrage avancés
- Gestion des profils et paramètres utilisateur

### 📁 Gestion des projets
- Création et suivi de projets
- Affectation des employés aux projets
- Vue d'ensemble pour les managers

### 📅 Suivi de présence et temps de travail
- Import de données de pointage depuis fichiers Excel/CSV
- Calcul automatique des heures normales (HN) et supplémentaires (HS)
- Règles de calcul configurables (8h/jour, pause déjeuner, etc.)
- Détection automatique des anomalies (retard, absence)
- Rapports de temps détaillés

### 📊 Dashboard Heures Supplémentaires
- Vue d'ensemble des heures par période (jour, semaine, mois)
- Graphiques d'évolution HN/HS
- Classement des employés par volume d'heures supplémentaires
- Indicateurs clés en temps réel

### 🔔 Système d'alertes
- Limites HS personnalisables par employé
- Alertes de dépassement (80%, 100%)
- Notifications pour managers et RH
- Tableau de bord des alertes actives

### 💰 Module de paie
- Calcul automatique des salaires
- Intégration des heures supplémentaires dans la paie
- Génération des bulletins de paie
- Historique des versements

### 🏖️ Gestion des congés
- Demandes de congés par les employés
- Validation par les managers
- Suivi du solde de congés

### 💼 Recrutement
- Publication d'offres d'emploi publiques
- Portail candidat (inscription, candidature, suivi)
- Gestion des candidatures par les RH

### 🖥️ Gestion des équipements IT
- Inventaire du matériel informatique
- Attribution aux employés
- Suivi et traçabilité

### 📄 Génération de rapports
- Rapports hebdomadaires et mensuels
- Export Excel
- Détail par employé avec historique

---

## 🏗️ Architecture du projet

```
hrsystem-flask-main/
│
├── run.py                    # Point d'entrée de l'application
├── requirements.txt          # Dépendances Python
│
├── main/
│   ├── __init__.py
│   ├── app.py               # Routes et logique applicative
│   ├── config.py            # Configuration (base de données, etc.)
│   ├── database.py          # Connexion et initialisation BDD
│   ├── utils.py             # Fonctions utilitaires
│   ├── wsgi.py              # Configuration WSGI (déploiement)
│   │
│   ├── models/              # Modèles de données (ORM)
│   │   ├── access.py        # Gestion des rôles et permissions
│   │   ├── accounts.py      # Comptes et projets
│   │   ├── attendance.py    # Présence, pointage et calcul HN/HS
│   │   ├── infrastructure.py # Équipements IT
│   │   ├── jobs.py          # Offres d'emploi et recrutement
│   │   ├── payroll.py       # Paie et rémunération
│   │   ├── services.py      # Congés et statuts
│   │   ├── timereport.py    # Rapports de temps et limites HS
│   │   └── users.py         # Gestion des utilisateurs
│   │
│   ├── templates/           # Vues HTML (Jinja2)
│   │   ├── base.html        # Template de base
│   │   ├── login.html       # Page de connexion
│   │   ├── main.html        # Tableau de bord principal
│   │   ├── people.html      # Gestion des employés
│   │   ├── payroll.html     # Module de paie
│   │   ├── attendance.html  # Suivi de présence
│   │   ├── dashboard_hs.html # Dashboard heures supplémentaires
│   │   ├── alerts.html      # Alertes HS
│   │   ├── reports.html     # Rapports
│   │   └── ...              # Autres vues (31 templates)
│   │
│   └── static/              # Ressources statiques
│       ├── css/             # Feuilles de style
│       ├── js/              # Scripts JavaScript
│       └── images/          # Images et icônes
│
└── images/                  # Captures d'écran du projet
```

### Logique générale

L'application suit une architecture **MVC** (Modèle-Vue-Contrôleur) :

- **Modèle** : SQLAlchemy ORM avec modèles relationnels structurés
- **Vue** : Templates Jinja2 avec intégration Bootstrap
- **Contrôleur** : Routes Flask centralisées dans `app.py`

### Flux de données - Module Heures Supplémentaires

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Système de     │     │   Import Excel   │     │   Traitement    │
│  Pointage       │────►│   via Upload     │────►│   Automatique   │
└─────────────────┘     └──────────────────┘     └────────┬────────┘
                                                          │
                    ┌─────────────────────────────────────┘
                    │
        ┌───────────┼───────────┬───────────────┐
        ▼           ▼           ▼               ▼
  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
  │ Calcul   │ │ Alertes  │ │ Rapports │ │ Paie     │
  │ HN / HS  │ │ Limites  │ │ Auto     │ │ + HS     │
  └──────────┘ └──────────┘ └──────────┘ └──────────┘
```

---

## 🛠️ Technologies & outils

| Catégorie | Technologies |
|-----------|--------------|
| **Backend** | Python 3.x, Flask 2.2 |
| **ORM** | SQLAlchemy 2.0 |
| **Frontend** | Jinja2, Bootstrap, HTML5, CSS3, JavaScript |
| **Base de données** | PostgreSQL |
| **Export de données** | OpenPyXL (Excel) |
| **Serveur de production** | Gunicorn, WSGI |
| **Gestion CORS** | Flask-CORS |

---

## 📊 État d'avancement du projet

| Module | Statut | Maturité |
|--------|--------|----------|
| Authentification & Rôles | ✅ Finalisé | Production |
| Gestion des employés | ✅ Finalisé | Production |
| Gestion des projets | ✅ Finalisé | Production |
| Import pointage Excel | ✅ Finalisé | Production |
| Calcul automatique HN/HS | ✅ Finalisé | Production |
| Dashboard HS | ✅ Finalisé | Production |
| Système d'alertes | ✅ Finalisé | Production |
| Module de paie | ✅ Finalisé | Production |
| Gestion des congés | ✅ Finalisé | Production |
| Recrutement | ✅ Finalisé | Production |
| Équipements IT | ✅ Finalisé | Production |

**État global : Finalisé**

---

## 🚀 Installation & exécution

### Prérequis

- Python 3.8 ou supérieur
- PostgreSQL installé et configuré
- pip (gestionnaire de paquets Python)

### Étapes d'installation

```bash
# 1. Cloner le dépôt
git clone https://github.com/ELODM/hrsystem-flask.git
cd hrsystem-flask

# 2. Créer un environnement virtuel
python -m venv venv

# 3. Activer l'environnement virtuel
# Windows
venv\Scripts\activate
# Linux/MacOS
source venv/bin/activate

# 4. Installer les dépendances
pip install -r requirements.txt

# 5. Configurer la base de données
# Modifier main/config.py avec vos paramètres PostgreSQL
# Format : postgresql://user:password@localhost/dbname

# 6. Lancer l'application
python run.py
```

### Accès à l'application

Une fois lancée, l'application est accessible à l'adresse :
```
http://localhost:5000
```

---

## 💡 Utilisation du projet

### Cas d'usage principaux

**Administrateur**
- Création et configuration des rôles
- Gestion complète des employés et projets
- Paramétrage du système et des limites HS

**Responsable RH**
- Import des données de pointage (fichiers Excel)
- Consultation du Dashboard heures supplémentaires
- Gestion de la paie mensuelle avec intégration HS
- Traitement des candidatures
- Génération de rapports

**Manager**
- Validation des demandes de congés
- Affectation des ressources aux projets
- Consultation des alertes HS de son équipe
- Visualisation des rapports d'équipe

**Employé**
- Consultation de son profil et fiche de paie
- Consultation de son historique de pointage (HN/HS)
- Demande de congés

---

## 🔧 Bonnes pratiques & choix techniques

### Architecture

- **Séparation des responsabilités** : Chaque module métier dispose de son propre modèle, facilitant la maintenance et l'évolution
- **ORM SQLAlchemy** : Abstraction de la base de données, portabilité et sécurité contre les injections SQL
- **Templates Jinja2** : Réutilisation du code HTML via l'héritage de templates

### Calcul des heures

```
Règles par défaut (configurables) :
- Heures normales/jour : 8h
- Pause déjeuner : 1h (déduite si travail > 5h)
- Limite HS mensuelle par défaut : 60h
- Seuil d'alerte : 80% de la limite
```

### Sécurité

- Système de sessions Flask sécurisé
- Contrôle d'accès basé sur les rôles (RBAC)
- Validation des entrées utilisateur

### Maintenabilité

- Structure de projet claire et modulaire
- Nommage explicite des fichiers et fonctions
- Configuration externalisée

---

## 🔮 Améliorations futures

- [ ] Authentification OAuth2 / SSO
- [ ] API REST pour intégration avec d'autres systèmes
- [ ] Connexion API directe au système de pointage
- [ ] Tableau de bord analytique avancé avec graphiques
- [ ] Notifications par email automatisées
- [ ] Application mobile compagnon
- [ ] Export PDF des bulletins de paie
- [ ] Module de formation et compétences

---

## 🎓 Contexte académique

Ce projet a été développé dans le cadre de mon **Projet de Fin d'Année (PFA)** au sein de ma formation en développement web et systèmes d'information, avec une application pratique lors d'un stage. Il démontre la maîtrise des concepts fondamentaux du développement full-stack et de la modélisation de processus métier complexes.

### Compétences démontrées

- Analyse des besoins métier et conception de solution
- Conception et modélisation de bases de données relationnelles
- Développement backend avec Python/Flask
- Intégration frontend responsive avec Bootstrap
- Implémentation de règles de gestion complexes (calcul HN/HS)
- Implémentation d'un système de contrôle d'accès (RBAC)
- Création de tableaux de bord avec visualisations
- Gestion de projet et structuration de code

---

## 📸 Captures d'écran

<p align="center">
  <img src="images/loginPage.png" alt="Page de connexion" width="80%"/>
  <br><em>Page de connexion</em>
</p>

<p align="center">
  <img src="images/adminPage.png" alt="Tableau de bord administrateur" width="80%"/>
  <br><em>Tableau de bord administrateur</em>
</p>

<p align="center">
  <img src="images/jobListingPage.png" alt="Liste des offres d'emploi" width="80%"/>
  <br><em>Portail de recrutement</em>
</p>

<p align="center">
  <img src="images/projectsPage.png" alt="Gestion des projets" width="80%"/>
  <br><em>Gestion des projets</em>
</p>

---

## 👤 Auteur & contact

**Salma El-Odmi**

- GitHub : [github.com/ELODM](https://github.com/ELODM)

---

<p align="center">
  <em>Projet réalisé avec rigueur et passion pour le développement logiciel.</em>
</p>