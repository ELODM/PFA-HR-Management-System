from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker    
from .base import Model
from .access import Profile, ProfileAccess, View
from .jobs import JobListing, JobApplication
from .accounts import Account, Project, ProjectAssignment
from .services import DailyStatus, Vacation
from .payroll import Tier, Payroll, PayrollDetail
from .users import Person, Employee, External, Candidate
from .attendance import BadgeScan, Attendance, OvertimeLimit, OvertimeAlert, AttendanceImport
from .timereport import TimeReport, TimeReportDetail

def createDB(db):
    engine = create_engine(db.dbURI, echo=True)
    Model.metadata.create_all(bind=engine)
    result = initializeDB(db)
    return result

def dropDB(db):
    engine = create_engine(db.dbURI, echo=True)
    Model.metadata.drop_all(bind=engine)

def initializeDB(db):
    results = []
    formData = {}

    #CREATE_VIEWS
    viewList = []
    # Vues existantes
    viewList.append(View(view_name = "dashboard", view_group = "default", view_url = "/", view_label = "Dashboard", view_icon = "fa-solid fa-border-none fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "profile", view_group = "default", view_url = "/profile", view_label = "Profile", view_icon = "fa-regular fa-user fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "dailystatus", view_group = "default", view_url = "/dailystatus", view_label = "Daily Status", view_icon = "fa-solid fa-calendar-day fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "vacation", view_group = "default", view_url = "/vacation", view_label = "Vacation", view_icon = "fa-solid fa-plane-departure fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "account", view_group = "default", view_url = "/account", view_label = "Account", view_icon = "fa-solid fa-briefcase fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "project", view_group = "default", view_url = "/project", view_label = "Project", view_icon = "fa-regular fa-folder-open fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "search", view_group = "default", view_url = "/search", view_label = "Search", view_icon = "fa-solid fa-magnifying-glass fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "employee", view_group = "default", view_url = "/employee", view_label = "Employee", view_icon = "fa-regular fa-address-card fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "consultant", view_group = "default", view_url = "/contractor", view_label = "Contractor", view_icon = "fa-regular fa-address-card fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "contractor", view_group = "default", view_url = "/consultant", view_label = "Consultant", view_icon = "fa-regular fa-address-card fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "candidate", view_group = "default", view_url = "/candidate", view_label = "Candidate", view_icon = "fa-regular fa-address-card fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "people", view_group = "manage", view_url = "/people", view_label = "People", view_icon = "fa-solid fa-user-group fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "accounts", view_group = "manage", view_url = "/accounts", view_label = "Accounts", view_icon = "fa-solid fa-address-card fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "payroll", view_group = "manage", view_url = "/payroll", view_label = "Payroll", view_icon = "fa-solid fa-file-invoice-dollar fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "recruitment", view_group = "manage", view_url = "/recruitment", view_label = "Recruitment", view_icon = "fa-solid fa-tower-observation fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "jobs", view_group = "public", view_url = "/jobs", view_label = "Jobs", view_icon = "fa-solid fa-tower-observation fa-fw", view_type = "PAGE", view_tab = True, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "myapplication", view_group = "public", view_url = "/jobs/myapplication", view_label = "My Applications", view_icon = "fa-regular fa-user fa-fw", view_type = "PAGE", view_tab = True, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "access", view_group = "admin", view_url = "/access", view_label = "Access", view_icon = "fa-solid fa-fingerprint fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "profiles", view_group = "admin", view_url = "/profile", view_label = "Profile", view_icon = "fa-solid fa-fingerprint fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "views", view_group = "admin", view_url = "/view", view_label = "View", view_icon = "fa-solid fa-fingerprint fa-fw", view_type = "TABLE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "itresources", view_group = "admin", view_url = "/itresources", view_label = "IT Resources", view_icon = "fa-solid fa-computer", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "settings", view_group = "admin", view_url = "/settings", view_label = "Settings", view_icon = "fa-solid fa-gear fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    viewList.append(View(view_name = "fetchData", view_group = "admin", view_url = "/fetchData", view_label = "FetchData", view_icon = "fa-solid fa-link", view_type = "API", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # ========== NOUVELLES VUES POUR GESTION HEURES SUPPLÉMENTAIRES ==========
    # Pointage - accessible aux employés
    viewList.append(View(view_name = "attendance", view_group = "default", view_url = "/attendance", view_label = "Mon Pointage", view_icon = "fa-solid fa-clock fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Dashboard HS - accessible aux RH et Admin
    viewList.append(View(view_name = "dashboard_hs", view_group = "manage", view_url = "/dashboard-hs", view_label = "Dashboard HS", view_icon = "fa-solid fa-chart-line fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Gestion Pointage - accessible aux RH et Admin
    viewList.append(View(view_name = "attendance_manage", view_group = "manage", view_url = "/attendance/manage", view_label = "Gestion Pointage", view_icon = "fa-solid fa-user-clock fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Import Pointage - accessible aux RH et Admin
    viewList.append(View(view_name = "attendance_import", view_group = "manage", view_url = "/attendance/import", view_label = "Import Pointage", view_icon = "fa-solid fa-file-import fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Alertes HS - accessible aux Managers, RH et Admin
    viewList.append(View(view_name = "alerts", view_group = "manage", view_url = "/alerts", view_label = "Alertes HS", view_icon = "fa-solid fa-bell fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Rapports - accessible aux RH et Admin
    viewList.append(View(view_name = "reports", view_group = "manage", view_url = "/reports", view_label = "Rapports", view_icon = "fa-solid fa-file-lines fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    # Configuration Limites HS - accessible aux Admin
    viewList.append(View(view_name = "overtime_limits", view_group = "admin", view_url = "/settings/overtime-limits", view_label = "Limites HS", view_icon = "fa-solid fa-sliders fa-fw", view_type = "PAGE", view_tab = False, allow_read_default = False, allow_create_default = False, allow_edit_default = False, allow_delete_default = False))
    
    session = db.initiateSession()
    session.add_all(viewList)
    db.commitSession(session, True)
    
    formData["profile_name"] = "ADMIN"
    formData["profile_descr"] = "Default Admin Profile"
    formData["profile_active"] = True
    formData["profile_fullaccess"] = True
    prf = Profile(formData)
    results.append(prf.createProfileWithAccess(db, viewList, formData))
    del formData['profile_fullaccess']

    formData["profile_name"] = "CONSULTANT"
    formData["profile_descr"] = "Default Consultant Profile"
    formData["profile_active"] = True
    prf2 = Profile(formData)
    results.append(prf2.createProfileWithAccess(db, viewList, formData))

    formData["profile_name"] = "CONTRACTOR"
    formData["profile_descr"] = "Default Contractor Profile"
    formData["profile_active"] = True
    prf3 = Profile(formData)
    results.append(prf3.createProfileWithAccess(db, viewList, formData))
    
    formData["profile_name"] = "CANDIDATE"
    formData["profile_descr"] = "Default Candidate Profile"
    formData["profile_active"] = True
    prf4 = Profile(formData)
    results.append(prf4.createProfileWithAccess(db, viewList, formData))

    # ========== NOUVEAU PROFIL MANAGER ==========
    formData["profile_name"] = "MANAGER"
    formData["profile_descr"] = "Manager Profile - Supervision équipe et validation"
    formData["profile_active"] = True
    prf5 = Profile(formData)
    results.append(prf5.createProfileWithAccess(db, viewList, formData))

    # ========== NOUVEAU PROFIL RH ==========
    formData["profile_name"] = "HR"
    formData["profile_descr"] = "Human Resources Profile - Gestion RH complète"
    formData["profile_active"] = True
    prf6 = Profile(formData)
    results.append(prf6.createProfileWithAccess(db, viewList, formData))

    formData= {}
    formData["username"] = "admin"
    formData["email"] = "admin@hrs.com"
    formData["password"] = "admin"
    formData["last_name"] = "Admin"
    formData["first_name"] = "IT"
    formData["date_of_birth"] = "2004-01-01"
    formData["profile_id"] = 1
    
    emp = Employee()
    results.append(emp.createEmployeeForm(db, formData))

    # ========== CRÉER DES TIERS DE SALAIRE PAR DÉFAUT ==========
    tierList = []
    tier1 = Tier()
    tier1.tier_name = "TIER_1"
    tier1.tier_descr = "Niveau 1 - Opérateurs"
    tier1.tier_payscale = 5000.00
    tier1.tier_active = True
    tierList.append(tier1)

    tier2 = Tier()
    tier2.tier_name = "TIER_2"
    tier2.tier_descr = "Niveau 2 - Techniciens"
    tier2.tier_payscale = 8000.00
    tier2.tier_active = True
    tierList.append(tier2)

    tier3 = Tier()
    tier3.tier_name = "TIER_3"
    tier3.tier_descr = "Niveau 3 - Superviseurs"
    tier3.tier_payscale = 12000.00
    tier3.tier_active = True
    tierList.append(tier3)

    tier4 = Tier()
    tier4.tier_name = "TIER_4"
    tier4.tier_descr = "Niveau 4 - Managers"
    tier4.tier_payscale = 18000.00
    tier4.tier_active = True
    tierList.append(tier4)

    session = db.initiateSession()
    session.add_all(tierList)
    db.commitSession(session, True)

    # ========== CRÉER DES LIMITES HS PAR DÉFAUT ==========
    # Les limites seront créées automatiquement pour chaque employé lors de la création

    return results
