from . import base
from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Date, DateTime, Float, Text, LargeBinary
from sqlalchemy.orm import relationship
from datetime import datetime, date, timedelta

class TimeReport(base.Model):
    """
    Rapports périodiques des heures de travail (hebdomadaires/mensuels)
    Génère des récapitulatifs pour la paie et le suivi RH
    """
    __tablename__ = 'time_report'
    id = Column(Integer, primary_key=True)
    report_type = Column(String, nullable=False)  # WEEKLY, MONTHLY
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    period_label = Column(String)  # Ex: "Semaine 3 - Janvier 2024" ou "Janvier 2024"
    
    # Totaux globaux
    total_employees = Column(Integer, default=0)
    total_hours_normal = Column(Float, default=0)
    total_hours_overtime = Column(Float, default=0)
    total_hours_worked = Column(Float, default=0)
    
    # Statistiques
    avg_hours_per_employee = Column(Float, default=0)
    max_overtime_employee_id = Column(Integer, ForeignKey("person.id"))
    max_overtime_hours = Column(Float, default=0)
    
    # Statut et validation
    status = Column(String, default="DRAFT")  # DRAFT, VALIDATED, EXPORTED, SENT_TO_PAYROLL
    validated_by = Column(Integer, ForeignKey("person.id"))
    validated_at = Column(DateTime)
    
    # Export
    export_filename = Column(String)
    export_filedata = Column(LargeBinary)
    
    # Métadonnées
    generated_by = Column(Integer, ForeignKey("person.id"))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    notes = Column(Text)

    def __init__(self, formData=None):
        if formData:
            self.report_type = formData.get("report_type", "MONTHLY")
            self.period_start = formData.get("period_start")
            self.period_end = formData.get("period_end")
            self.period_label = formData.get("period_label")
            self.generated_by = formData.get("generated_by")
            self.notes = formData.get("notes")

    def generatePeriodLabel(self):
        """Génère un libellé lisible pour la période"""
        months_fr = {
            1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
            5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
            9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre"
        }
        
        if self.report_type == "MONTHLY":
            month = self.period_start.month
            year = self.period_start.year
            self.period_label = f"{months_fr[month]} {year}"
        elif self.report_type == "WEEKLY":
            week_num = self.period_start.isocalendar()[1]
            month = self.period_start.month
            year = self.period_start.year
            self.period_label = f"Semaine {week_num} - {months_fr[month]} {year}"

    def createTimeReport(self, db):
        try:
            self.generatePeriodLabel()
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return self.id
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def fetchTimeReports(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('time_report', queryFields, queryParams, queryLimit)

    def fetchReportById(self, db, report_id):
        queryParams = f"id = '{report_id}'"
        return self.fetchTimeReports(db, queryParams=queryParams, queryLimit="1")

    def updateReportStats(self, db, report_id, stats):
        """Met à jour les statistiques du rapport"""
        session = db.initiateSession()
        report = session.query(TimeReport).filter(TimeReport.id == report_id).first()
        if report:
            report.total_employees = stats.get("total_employees", 0)
            report.total_hours_normal = stats.get("total_hours_normal", 0)
            report.total_hours_overtime = stats.get("total_hours_overtime", 0)
            report.total_hours_worked = stats.get("total_hours_worked", 0)
            report.avg_hours_per_employee = stats.get("avg_hours_per_employee", 0)
            report.max_overtime_employee_id = stats.get("max_overtime_employee_id")
            report.max_overtime_hours = stats.get("max_overtime_hours", 0)
            return db.commitSession(session)
        return "ERROR : REPORT_NOT_FOUND"

    def validateReport(self, db, report_id, user_id):
        """Valide un rapport"""
        session = db.initiateSession()
        report = session.query(TimeReport).filter(TimeReport.id == report_id).first()
        if report:
            report.status = "VALIDATED"
            report.validated_by = user_id
            report.validated_at = datetime.now()
            return db.commitSession(session)
        return "ERROR : REPORT_NOT_FOUND"


class TimeReportDetail(base.Model):
    """
    Détails du rapport par employé
    """
    __tablename__ = 'time_report_detail'
    id = Column(Integer, primary_key=True)
    report_id = Column(Integer, ForeignKey("time_report.id"), nullable=False)
    employee_id = Column(Integer, ForeignKey("person.id"), nullable=False)
    matricule = Column(String)
    
    # Heures
    hours_normal = Column(Float, default=0)
    hours_overtime = Column(Float, default=0)
    total_hours = Column(Float, default=0)
    days_worked = Column(Integer, default=0)
    days_absent = Column(Integer, default=0)
    days_late = Column(Integer, default=0)
    
    # Limites et alertes
    overtime_limit = Column(Float)
    overtime_percentage = Column(Float)  # % de la limite utilisée
    has_exceeded_limit = Column(Boolean, default=False)
    
    # Montants (pour intégration paie)
    overtime_rate = Column(Float, default=1.5)  # Taux majoration HS
    overtime_amount = Column(Float, default=0)  # Montant HS calculé
    
    created_at = Column(DateTime, default=datetime.now)

    def __init__(self, formData=None):
        if formData:
            self.report_id = formData.get("report_id")
            self.employee_id = formData.get("employee_id")
            self.matricule = formData.get("matricule")
            self.hours_normal = formData.get("hours_normal", 0)
            self.hours_overtime = formData.get("hours_overtime", 0)
            self.total_hours = formData.get("total_hours", 0)
            self.days_worked = formData.get("days_worked", 0)
            self.days_absent = formData.get("days_absent", 0)
            self.days_late = formData.get("days_late", 0)
            self.overtime_limit = formData.get("overtime_limit")
            self.overtime_rate = formData.get("overtime_rate", 1.5)

    def calculateOvertimePercentage(self):
        """Calcule le pourcentage de la limite HS utilisée"""
        if self.overtime_limit and self.overtime_limit > 0:
            self.overtime_percentage = round((self.hours_overtime / self.overtime_limit) * 100, 2)
            self.has_exceeded_limit = self.overtime_percentage > 100
        else:
            self.overtime_percentage = 0
            self.has_exceeded_limit = False

    def createReportDetail(self, db):
        try:
            self.calculateOvertimePercentage()
            session = db.initiateSession()
            session.add(self)
            commitStatus = db.commitSession(session, False)
            if commitStatus == "SUCCESS":
                return "INSERTED_REPORT_DETAIL"
            else:
                return "ERROR : " + commitStatus
        except Exception as err:
            return "ERROR : " + str(err)

    def fetchReportDetails(self, db, queryFields=None, queryParams=None, queryLimit=None):
        return db.fetchData('time_report_detail', queryFields, queryParams, queryLimit)

    def fetchDetailsByReport(self, db, report_id):
        queryParams = f"time_report_detail.report_id = '{report_id}' AND time_report_detail.employee_id = person.id"
        queryFields = """time_report_detail.*, person.first_name, person.last_name, person.email"""
        return db.fetchData('time_report_detail, person', queryFields, queryParams)


def generateMonthlyReport(db, year, month, user_id):
    """
    Génère un rapport mensuel complet
    """
    from calendar import monthrange
    from .attendance import Attendance, OvertimeLimit
    
    # Calculer les dates de début et fin du mois
    first_day = date(year, month, 1)
    last_day = date(year, month, monthrange(year, month)[1])
    
    # Créer le rapport
    report = TimeReport({
        "report_type": "MONTHLY",
        "period_start": first_day,
        "period_end": last_day,
        "generated_by": user_id
    })
    
    report_id = report.createTimeReport(db)
    
    if isinstance(report_id, str) and "ERROR" in report_id:
        return {"status": "ERROR", "message": report_id}
    
    # Récupérer les données de présence pour le mois
    sql = f"""
        SELECT 
            attendance.employee_id,
            person.matricule,
            person.first_name,
            person.last_name,
            SUM(attendance.hours_normal) as total_hn,
            SUM(attendance.hours_overtime) as total_hs,
            SUM(attendance.total_worked_hours) as total_hours,
            COUNT(CASE WHEN attendance.status = 'PRESENT' THEN 1 END) as days_present,
            COUNT(CASE WHEN attendance.status = 'LATE' THEN 1 END) as days_late,
            COUNT(CASE WHEN attendance.status = 'ABSENT' THEN 1 END) as days_absent
        FROM attendance
        JOIN person ON attendance.employee_id = person.id
        WHERE attendance.work_date >= '{first_day}'
        AND attendance.work_date <= '{last_day}'
        GROUP BY attendance.employee_id, person.matricule, person.first_name, person.last_name
    """
    
    results = db.executeQuery(sql)
    
    total_hn = 0
    total_hs = 0
    total_hours = 0
    employee_count = 0
    max_hs = 0
    max_hs_employee_id = None
    
    if results:
        for row in results:
            employee_count += 1
            
            # Récupérer la limite HS de l'employé
            limit_result = OvertimeLimit().fetchLimitByEmployee(db, row.employee_id)
            overtime_limit = 60.0  # Défaut
            if limit_result and limit_result.rowcount > 0:
                for limit in limit_result:
                    overtime_limit = limit.max_monthly_hs
                    break
            
            # Créer le détail du rapport
            detail = TimeReportDetail({
                "report_id": report_id,
                "employee_id": row.employee_id,
                "matricule": row.matricule,
                "hours_normal": row.total_hn or 0,
                "hours_overtime": row.total_hs or 0,
                "total_hours": row.total_hours or 0,
                "days_worked": row.days_present or 0,
                "days_late": row.days_late or 0,
                "days_absent": row.days_absent or 0,
                "overtime_limit": overtime_limit
            })
            detail.createReportDetail(db)
            
            # Accumuler les totaux
            total_hn += row.total_hn or 0
            total_hs += row.total_hs or 0
            total_hours += row.total_hours or 0
            
            if (row.total_hs or 0) > max_hs:
                max_hs = row.total_hs or 0
                max_hs_employee_id = row.employee_id
    
    # Mettre à jour les statistiques du rapport
    stats = {
        "total_employees": employee_count,
        "total_hours_normal": total_hn,
        "total_hours_overtime": total_hs,
        "total_hours_worked": total_hours,
        "avg_hours_per_employee": round(total_hours / employee_count, 2) if employee_count > 0 else 0,
        "max_overtime_employee_id": max_hs_employee_id,
        "max_overtime_hours": max_hs
    }
    
    report.updateReportStats(db, report_id, stats)
    
    return {
        "status": "SUCCESS",
        "report_id": report_id,
        "stats": stats
    }


def generateWeeklyReport(db, year, week_number, user_id):
    """
    Génère un rapport hebdomadaire
    """
    from .attendance import Attendance, OvertimeLimit
    
    # Calculer les dates de la semaine
    first_day_of_year = date(year, 1, 1)
    first_monday = first_day_of_year + timedelta(days=(7 - first_day_of_year.weekday()) % 7)
    week_start = first_monday + timedelta(weeks=week_number - 1)
    week_end = week_start + timedelta(days=6)
    
    # Créer le rapport
    report = TimeReport({
        "report_type": "WEEKLY",
        "period_start": week_start,
        "period_end": week_end,
        "generated_by": user_id
    })
    
    report_id = report.createTimeReport(db)
    
    if isinstance(report_id, str) and "ERROR" in report_id:
        return {"status": "ERROR", "message": report_id}
    
    # Récupérer les données (similaire au rapport mensuel)
    sql = f"""
        SELECT 
            attendance.employee_id,
            person.matricule,
            SUM(attendance.hours_normal) as total_hn,
            SUM(attendance.hours_overtime) as total_hs,
            SUM(attendance.total_worked_hours) as total_hours,
            COUNT(*) as days_worked
        FROM attendance
        JOIN person ON attendance.employee_id = person.id
        WHERE attendance.work_date >= '{week_start}'
        AND attendance.work_date <= '{week_end}'
        GROUP BY attendance.employee_id, person.matricule
    """
    
    results = db.executeQuery(sql)
    
    total_hn = 0
    total_hs = 0
    total_hours = 0
    employee_count = 0
    max_hs = 0
    max_hs_employee_id = None
    
    if results:
        for row in results:
            employee_count += 1
            
            # Récupérer la limite HS hebdomadaire
            limit_result = OvertimeLimit().fetchLimitByEmployee(db, row.employee_id)
            overtime_limit = 20.0  # Défaut hebdo
            if limit_result and limit_result.rowcount > 0:
                for limit in limit_result:
                    overtime_limit = limit.max_weekly_hs
                    break
            
            detail = TimeReportDetail({
                "report_id": report_id,
                "employee_id": row.employee_id,
                "matricule": row.matricule,
                "hours_normal": row.total_hn or 0,
                "hours_overtime": row.total_hs or 0,
                "total_hours": row.total_hours or 0,
                "days_worked": row.days_worked or 0,
                "overtime_limit": overtime_limit
            })
            detail.createReportDetail(db)
            
            total_hn += row.total_hn or 0
            total_hs += row.total_hs or 0
            total_hours += row.total_hours or 0
            
            if (row.total_hs or 0) > max_hs:
                max_hs = row.total_hs or 0
                max_hs_employee_id = row.employee_id
    
    stats = {
        "total_employees": employee_count,
        "total_hours_normal": total_hn,
        "total_hours_overtime": total_hs,
        "total_hours_worked": total_hours,
        "avg_hours_per_employee": round(total_hours / employee_count, 2) if employee_count > 0 else 0,
        "max_overtime_employee_id": max_hs_employee_id,
        "max_overtime_hours": max_hs
    }
    
    report.updateReportStats(db, report_id, stats)
    
    return {
        "status": "SUCCESS",
        "report_id": report_id,
        "stats": stats
    }

