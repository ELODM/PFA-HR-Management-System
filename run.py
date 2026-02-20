# -*- coding: utf-8 -*-
"""
Script de lancement de l'application HR System OCP
"""
import sys
import os

# Forcer l'encodage UTF-8 pour la sortie
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Ajouter le dossier parent au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main.app import app

if __name__ == "__main__":
    print("=" * 60)
    print("  HR SYSTEM OCP - Gestion des Heures Supplementaires")
    print("=" * 60)
    print()
    print("  Serveur demarre sur: http://localhost:5000")
    print("  Ou: http://127.0.0.1:5000")
    print()
    print("  Identifiants par defaut:")
    print("     - Utilisateur: admin")
    print("     - Mot de passe: admin")
    print()
    print("  Pour initialiser la base de donnees, visitez:")
    print("     http://localhost:5000/createDatabase")
    print()
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
