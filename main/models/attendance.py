from . import base
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Date, Time, DateTime, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime, date, time, timedelta

class BadgeScan(base.Model):
    """
    Enregistrement brut des scans de badge importés depuis le système OCP
    """
    __tablename__ = 'badge_scan'
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("person.id"), nullable=False)
    matricule = Column(String, nullable=False, index=True)
    scan_date = Column(Date, nullable=False, index=True)
    scan_time = Column(Time, nullable=False)
    scan_type = Column(String, nullable=False)  # ENTRY / EXIT
    import_batch_id = Column(String, index=True)  # ID du lot d'import
    created_at = Column(DateTime, default=datetime.now)
    
    def __init__(self, formData=None):
        if formData:
            self.employee_id = formData.get("employee_id")
            self.matricule = formData.get("matricule")
            self.scan_date = formData.get("scan_date")
            self.scan_time = formData.get("scan_time")
            self.scan_type = formData.get("scan_type", "ENTRY")
            self.import_batch_id = formData.get("import_batch_id")

    def createBadgeScan(self, db):
        try:
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return "INSERTED_BADGE_SCAN"
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def fetchBadgeScans(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('badge_scan', queryFields, queryParams, queryLimit)


class Attendance(base.Model):
    """
    Présence journalière calculée à partir des scans de badge
    Contient les heures normales (HN) et supplémentaires (HS)
    """
    __tablename__ = 'attendance'
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("person.id"), nullable=False)
    matricule = Column(String, nullable=False, index=True)
    work_date = Column(Date, nullable=False, index=True)
    entry_time = Column(Time)
    exit_time = Column(Time)
    break_duration = Column(Float, default=1.0)  # Pause en heures (défaut 1h)
    total_worked_hours = Column(Float, default=0)
    hours_normal = Column(Float, default=0)  # Heures Normales (HN)
    hours_overtime = Column(Float, default=0)  # Heures Supplémentaires (HS)
    day_type = Column(String, default="NORMAL")  # NORMAL, WEEKEND, HOLIDAY
    status = Column(String, default="PRESENT")  # PRESENT, ABSENT, LATE, EARLY_LEAVE
    validated = Column(Boolean, default=False)
    validated_by = Column(Integer, ForeignKey("person.id"))
    validated_at = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # Configuration des heures (peut être personnalisé)
    STANDARD_HOURS_PER_DAY = 8.0
    STANDARD_ENTRY_TIME = time(8, 0)  # 08:00
    LATE_THRESHOLD_MINUTES = 15  # Retard si > 15 min après heure standard

    def __init__(self, formData=None):
        if formData:
            self.employee_id = formData.get("employee_id")
            self.matricule = formData.get("matricule")
            self.work_date = formData.get("work_date")
            self.entry_time = formData.get("entry_time")
            self.exit_time = formData.get("exit_time")
            self.break_duration = formData.get("break_duration", 1.0)
            self.day_type = formData.get("day_type", "NORMAL")
            self.notes = formData.get("notes")
            
            # Calculer les heures automatiquement
            if self.entry_time and self.exit_time:
                self.calculateHours()

    def calculateHours(self):
        """
        Calcule automatiquement les heures normales et supplémentaires
        """
        if self.entry_time and self.exit_time:
            # Convertir en datetime pour calcul
            entry_dt = datetime.combine(date.today(), self.entry_time)
            exit_dt = datetime.combine(date.today(), self.exit_time)
            
            # Calcul durée totale
            duration = (exit_dt - entry_dt).total_seconds() / 3600  # en heures
            
            # Soustraire la pause
            self.total_worked_hours = round(duration - self.break_duration, 2)
            
            # Calculer HN et HS
            if self.total_worked_hours <= self.STANDARD_HOURS_PER_DAY:
                self.hours_normal = self.total_worked_hours
                self.hours_overtime = 0
            else:
                self.hours_normal = self.STANDARD_HOURS_PER_DAY
                self.hours_overtime = round(self.total_worked_hours - self.STANDARD_HOURS_PER_DAY, 2)
            
            # Déterminer le statut
            self.determineStatus()

    def determineStatus(self):
        """
        Détermine le statut de présence (PRESENT, LATE, etc.)
        """
        if self.entry_time:
            entry_dt = datetime.combine(date.today(), self.entry_time)
            standard_dt = datetime.combine(date.today(), self.STANDARD_ENTRY_TIME)
            
            diff_minutes = (entry_dt - standard_dt).total_seconds() / 60
            
            if diff_minutes > self.LATE_THRESHOLD_MINUTES:
                self.status = "LATE"
            else:
                self.status = "PRESENT"

    def createAttendance(self, db):
        try:
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return "INSERTED_ATTENDANCE"
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            if "duplicate key" in str(err):
                return "ERROR : DUPLICATE_ATTENDANCE"
            return "ERROR : " + str(err)

    def fetchAttendance(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('attendance', queryFields, queryParams, queryLimit)

    def fetchAttendanceWithEmployee(self, db, queryFields=None, queryParams=None, queryLimit=None):
        if queryParams:
            queryParams = "attendance.employee_id = person.id AND " + queryParams
        else:
            queryParams = "attendance.employee_id = person.id"
        
        if not queryFields:
            queryFields = """attendance.id, attendance.matricule, attendance.work_date, 
                           attendance.entry_time, attendance.exit_time, attendance.hours_normal, 
                           attendance.hours_overtime, attendance.total_worked_hours, attendance.status,
                           attendance.day_type, attendance.validated,
                           person.first_name, person.last_name, person.email"""
        
        return db.fetchData('attendance, person', queryFields, queryParams, queryLimit)

    def fetchAttendanceByEmployee(self, db, employee_id, month=None, year=None):
        queryParams = f"employee_id = '{employee_id}'"
        if month and year:
            queryParams += f" AND EXTRACT(MONTH FROM work_date) = {month} AND EXTRACT(YEAR FROM work_date) = {year}"
        queryParams += " ORDER BY work_date DESC"
        return self.fetchAttendance(db, queryParams=queryParams)

    def fetchAttendanceSummary(self, db, month=None, year=None):
        """
        Récupère un résumé des heures par employé
        """
        if not month:
            month = date.today().month
        if not year:
            year = date.today().year
        
        sql = f"""
            SELECT 
                person.id as employee_id,
                person.matricule,
                person.first_name,
                person.last_name,
                SUM(attendance.hours_normal) as total_hn,
                SUM(attendance.hours_overtime) as total_hs,
                SUM(attendance.total_worked_hours) as total_hours,
                COUNT(attendance.id) as days_worked
            FROM attendance
            JOIN person ON attendance.employee_id = person.id
            WHERE EXTRACT(MONTH FROM attendance.work_date) = {month}
            AND EXTRACT(YEAR FROM attendance.work_date) = {year}
            GROUP BY person.id, person.matricule, person.first_name, person.last_name
            ORDER BY total_hs DESC
        """
        return db.executeQuery(sql)

    def getMonthlyStats(self, db, month=None, year=None):
        """
        Statistiques mensuelles globales
        """
        if not month:
            month = date.today().month
        if not year:
            year = date.today().year
        
        sql = f"""
            SELECT 
                SUM(hours_normal) as total_hn,
                SUM(hours_overtime) as total_hs,
                SUM(total_worked_hours) as total_hours,
                COUNT(DISTINCT employee_id) as total_employees,
                COUNT(id) as total_records,
                AVG(hours_overtime) as avg_hs_per_record
            FROM attendance
            WHERE EXTRACT(MONTH FROM work_date) = {month}
            AND EXTRACT(YEAR FROM work_date) = {year}
        """
        return db.executeQuery(sql)

    def getWeeklyStats(self, db, year=None):
        """
        Statistiques par semaine pour graphiques
        """
        if not year:
            year = date.today().year
        
        sql = f"""
            SELECT 
                EXTRACT(WEEK FROM work_date) as week_number,
                SUM(hours_normal) as total_hn,
                SUM(hours_overtime) as total_hs
            FROM attendance
            WHERE EXTRACT(YEAR FROM work_date) = {year}
            GROUP BY EXTRACT(WEEK FROM work_date)
            ORDER BY week_number
        """
        return db.executeQuery(sql)


class OvertimeLimit(base.Model):
    """
    Limites d'heures supplémentaires par employé
    Permet de définir des seuils personnalisés et déclencher des alertes
    """
    __tablename__ = 'overtime_limit'
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("person.id"), unique=True)
    max_daily_hs = Column(Float, default=4.0)  # Max HS par jour
    max_weekly_hs = Column(Float, default=20.0)  # Max HS par semaine
    max_monthly_hs = Column(Float, default=60.0)  # Max HS par mois
    alert_threshold = Column(Float, default=80.0)  # Alerte à 80% de la limite
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __init__(self, formData=None):
        if formData:
            self.employee_id = formData.get("employee_id")
            self.max_daily_hs = formData.get("max_daily_hs", 4.0)
            self.max_weekly_hs = formData.get("max_weekly_hs", 20.0)
            self.max_monthly_hs = formData.get("max_monthly_hs", 60.0)
            self.alert_threshold = formData.get("alert_threshold", 80.0)

    def createOvertimeLimit(self, db):
        try:
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return "INSERTED_OVERTIME_LIMIT"
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def fetchOvertimeLimits(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('overtime_limit', queryFields, queryParams, queryLimit)

    def fetchLimitByEmployee(self, db, employee_id):
        queryParams = f"employee_id = '{employee_id}'"
        return self.fetchOvertimeLimits(db, queryParams=queryParams, queryLimit="1")


class OvertimeAlert(base.Model):
    """
    Alertes générées quand un employé dépasse ses limites HS
    """
    __tablename__ = 'overtime_alert'
    id = Column(Integer, primary_key=True)
    employee_id = Column(Integer, ForeignKey("person.id"), nullable=False)
    alert_type = Column(String, nullable=False)  # WARNING, EXCEEDED
    alert_level = Column(String, nullable=False)  # DAILY, WEEKLY, MONTHLY
    current_hours = Column(Float)
    limit_hours = Column(Float)
    percentage = Column(Float)
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now)
    resolved_at = Column(DateTime)
    resolved_by = Column(Integer, ForeignKey("person.id"))

    def __init__(self, formData=None):
        if formData:
            self.employee_id = formData.get("employee_id")
            self.alert_type = formData.get("alert_type", "WARNING")
            self.alert_level = formData.get("alert_level", "MONTHLY")
            self.current_hours = formData.get("current_hours")
            self.limit_hours = formData.get("limit_hours")
            self.percentage = formData.get("percentage")
            self.message = formData.get("message")

    def createAlert(self, db):
        try:
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return "INSERTED_ALERT"
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def fetchAlerts(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('overtime_alert', queryFields, queryParams, queryLimit)

    def fetchActiveAlerts(self, db):
        queryParams = "is_resolved = false ORDER BY created_at DESC"
        return self.fetchAlerts(db, queryParams=queryParams)

    def fetchAlertsWithEmployee(self, db, queryParams=None):
        base_params = "overtime_alert.employee_id = person.id"
        if queryParams:
            base_params += " AND " + queryParams
        
        queryFields = """overtime_alert.id, overtime_alert.alert_type, overtime_alert.alert_level,
                        overtime_alert.current_hours, overtime_alert.limit_hours, overtime_alert.percentage,
                        overtime_alert.message, overtime_alert.is_read, overtime_alert.is_resolved,
                        overtime_alert.created_at, person.first_name, person.last_name, person.matricule"""
        
        return db.fetchData('overtime_alert, person', queryFields, base_params + " ORDER BY overtime_alert.created_at DESC")


class AttendanceImport(base.Model):
    """
    Historique des imports de fichiers de pointage
    """
    __tablename__ = 'attendance_import'
    id = Column(Integer, primary_key=True)
    batch_id = Column(String, unique=True, nullable=False)
    filename = Column(String, nullable=False)
    file_type = Column(String)  # EXCEL, CSV
    records_total = Column(Integer, default=0)
    records_imported = Column(Integer, default=0)
    records_errors = Column(Integer, default=0)
    import_status = Column(String, default="PENDING")  # PENDING, PROCESSING, COMPLETED, FAILED
    error_details = Column(Text)
    imported_by = Column(Integer, ForeignKey("person.id"))
    created_at = Column(DateTime, default=datetime.now)
    completed_at = Column(DateTime)

    def __init__(self, formData=None):
        if formData:
            self.batch_id = formData.get("batch_id")
            self.filename = formData.get("filename")
            self.file_type = formData.get("file_type", "EXCEL")
            self.imported_by = formData.get("imported_by")

    def createImportRecord(self, db):
        try:
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return self.batch_id
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def updateImportStatus(self, db, batch_id, status, records_imported=0, records_errors=0, error_details=None):
        session = db.initiateSession()
        record = session.query(AttendanceImport).filter(AttendanceImport.batch_id == batch_id).first()
        if record:
            record.import_status = status
            record.records_imported = records_imported
            record.records_errors = records_errors
            record.error_details = error_details
            if status == "COMPLETED" or status == "FAILED":
                record.completed_at = datetime.now()
            return db.commitSession(session)
        return "ERROR : RECORD_NOT_FOUND"

    def fetchImportHistory(self, db, queryLimit="20"):
        return db.fetchData('attendance_import', None, "1=1 ORDER BY created_at DESC", queryLimit)


def processExcelImport(db, file_data, filename, user_id):
    """
    Fonction utilitaire pour traiter l'import d'un fichier Excel
    Retourne le nombre d'enregistrements importés et les erreurs
    Utilise openpyxl pour lire les fichiers Excel
    """
    import uuid
    from io import BytesIO
    from openpyxl import load_workbook
    
    batch_id = str(uuid.uuid4())[:8]
    
    # Créer l'enregistrement d'import
    import_record = AttendanceImport({
        "batch_id": batch_id,
        "filename": filename,
        "file_type": "EXCEL",
        "imported_by": user_id
    })
    import_record.createImportRecord(db)
    
    try:
        # Lire le fichier Excel avec openpyxl
        wb = load_workbook(BytesIO(file_data))
        ws = wb.active
        
        records_imported = 0
        records_errors = 0
        errors = []
        
        # Lire l'en-tête (première ligne)
        headers = []
        for cell in ws[1]:
            headers.append(str(cell.value).strip() if cell.value else '')
        
        # Mapper les colonnes (adapter selon le format OCP)
        column_mapping = {
            'Matricule': 'matricule', 'MATRICULE': 'matricule', 'matricule': 'matricule',
            'Date': 'work_date', 'DATE': 'work_date', 'date': 'work_date',
            'Entrée': 'entry_time', 'ENTREE': 'entry_time', 'Heure Entrée': 'entry_time', 'entry_time': 'entry_time', 'Entree': 'entry_time',
            'Sortie': 'exit_time', 'SORTIE': 'exit_time', 'Heure Sortie': 'exit_time', 'exit_time': 'exit_time',
            'Nom': 'last_name', 'NOM': 'last_name',
            'Prénom': 'first_name', 'PRENOM': 'first_name', 'Prenom': 'first_name'
        }
        
        # Trouver les indices des colonnes
        col_indices = {}
        for idx, header in enumerate(headers):
            mapped = column_mapping.get(header)
            if mapped:
                col_indices[mapped] = idx
        
        # Compter le nombre total de lignes (sans l'en-tête)
        total_rows = ws.max_row - 1
        import_record.records_total = total_rows
        
        # Parcourir les lignes (à partir de la ligne 2)
        for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            try:
                # Extraire les valeurs
                matricule = str(row[col_indices.get('matricule', 0)] or '').strip() if 'matricule' in col_indices else ''
                
                if not matricule:
                    errors.append(f"Ligne {row_num}: Matricule manquant")
                    records_errors += 1
                    continue
                
                # Chercher l'employé par matricule
                employee_result = db.fetchData('person', 'id', f"matricule = '{matricule}'", "1")
                employee_id = None
                
                if employee_result and employee_result.rowcount > 0:
                    for emp in employee_result:
                        employee_id = emp.id
                        break
                
                # Parser la date
                work_date_val = row[col_indices.get('work_date', 1)] if 'work_date' in col_indices else None
                if work_date_val:
                    if isinstance(work_date_val, str):
                        # Essayer différents formats de date
                        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']:
                            try:
                                work_date_val = datetime.strptime(work_date_val, fmt).date()
                                break
                            except:
                                continue
                    elif hasattr(work_date_val, 'date'):
                        work_date_val = work_date_val.date()
                
                # Parser l'heure d'entrée
                entry_time_val = row[col_indices.get('entry_time', 2)] if 'entry_time' in col_indices else None
                if entry_time_val:
                    if isinstance(entry_time_val, str):
                        try:
                            entry_time_val = datetime.strptime(entry_time_val, '%H:%M').time()
                        except:
                            try:
                                entry_time_val = datetime.strptime(entry_time_val, '%H:%M:%S').time()
                            except:
                                entry_time_val = None
                    elif hasattr(entry_time_val, 'time'):
                        entry_time_val = entry_time_val.time()
                    elif isinstance(entry_time_val, time):
                        pass  # Déjà un objet time
                
                # Parser l'heure de sortie
                exit_time_val = row[col_indices.get('exit_time', 3)] if 'exit_time' in col_indices else None
                if exit_time_val:
                    if isinstance(exit_time_val, str):
                        try:
                            exit_time_val = datetime.strptime(exit_time_val, '%H:%M').time()
                        except:
                            try:
                                exit_time_val = datetime.strptime(exit_time_val, '%H:%M:%S').time()
                            except:
                                exit_time_val = None
                    elif hasattr(exit_time_val, 'time'):
                        exit_time_val = exit_time_val.time()
                    elif isinstance(exit_time_val, time):
                        pass  # Déjà un objet time
                
                # Créer l'enregistrement de présence
                attendance_record = Attendance({
                    "employee_id": employee_id,
                    "matricule": matricule,
                    "work_date": work_date_val,
                    "entry_time": entry_time_val,
                    "exit_time": exit_time_val,
                    "break_duration": 1.0
                })
                
                result = attendance_record.createAttendance(db)
                if "ERROR" not in result:
                    records_imported += 1
                else:
                    errors.append(f"Ligne {row_num}: {result}")
                    records_errors += 1
                    
            except Exception as e:
                errors.append(f"Ligne {row_num}: {str(e)}")
                records_errors += 1
        
        # Mettre à jour le statut d'import
        error_details = "\n".join(errors) if errors else None
        import_record.updateImportStatus(
            db, batch_id, "COMPLETED", 
            records_imported, records_errors, error_details
        )
        
        return {
            "status": "SUCCESS",
            "batch_id": batch_id,
            "records_imported": records_imported,
            "records_errors": records_errors,
            "errors": errors
        }
        
    except Exception as e:
        import_record.updateImportStatus(db, batch_id, "FAILED", 0, 0, str(e))
        return {
            "status": "ERROR",
            "batch_id": batch_id,
            "message": str(e)
        }

