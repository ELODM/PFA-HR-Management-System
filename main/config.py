from datetime import timedelta
import os

class AppConfig():
    # Chemin du dossier de l'application
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    if os.getenv('INSTANCE') != None:        
        # Production : utiliser la variable d'environnement
        SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI") 
    else:
        # Développement : utiliser SQLite (pas besoin d'installer de serveur DB)
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'hrsystem.db')}"
        
        # Alternative PostgreSQL (décommenter si PostgreSQL est installé)
        # SQLALCHEMY_DATABASE_URI = "postgresql://postgres:admin1234@localhost/myDatabase"
        
    # SESSION SECRET KEY
    SECRET_KEY = b'_5#y2L"F4Q8z\n\xec]/'
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=60)  # 60 minutes de session
    
    REGEX = {
        "PASSWORD" : "^(?=.*\d)(?=.*[!@#$&*])(?=.*[a-z])(?=.*[A-Z])(?=.*[a-zA-Z]).{8,}$",
        "EMAIL" : "^[\w\-\.+]+@([\w\-]+\.)+[\w\-]{2,5}$"
    }

    # DEFAULT CREDS
    DFLT_PASSWORD = 'qwerty1234'
