# backend/app/models.py

from . import db
from sqlalchemy.sql import func
from werkzeug.security import generate_password_hash, check_password_hash
from enum import Enum
import datetime

class UserRole(Enum):
    ADMIN = 'admin'
    TEACHER = 'teacher'
    STUDENT = 'student'
    PARENT = 'parent'

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True)
    phone_number = db.Column(db.String(20))
    date_created = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)

    filiere_id = db.Column(db.Integer, db.ForeignKey('filieres.id'), nullable=True)
    subjects = db.Column(db.JSON, nullable=True) # For teachers

    # Relationships
    filiere = db.relationship('Filiere', back_populates='students', foreign_keys=[filiere_id])
    grades_as_student = db.relationship('Grade', back_populates='student', foreign_keys='Grade.student_id')
    grades_as_teacher = db.relationship('Grade', back_populates='teacher', foreign_keys='Grade.teacher_id')
    led_filieres = db.relationship('Filiere', back_populates='head_teacher', foreign_keys='Filiere.head_teacher_id')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class Filiere(db.Model):
    __tablename__ = 'filieres'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    number_of_periods = db.Column(db.Integer, nullable=False, default=2)
    subjects_group1 = db.Column(db.JSON, nullable=False)
    subjects_group2 = db.Column(db.JSON, nullable=False)
    academic_year = db.Column(db.String(9), nullable=False)
    head_teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    students = db.relationship('User', back_populates='filiere', foreign_keys='User.filiere_id')
    head_teacher = db.relationship('User', back_populates='led_filieres', foreign_keys=[head_teacher_id])
    bulletin_structure = db.relationship('BulletinStructure', back_populates='filiere', uselist=False)
    reports = db.relationship('Report', back_populates='filiere')

    def __repr__(self):
        return f'<Filiere {self.name}>'

class Grade(db.Model):
    __tablename__ = 'grades'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    subject = db.Column(db.String(80), nullable=False)
    moyenne_classe = db.Column(db.Numeric(4, 2), default=0.0)
    note_composition = db.Column(db.Numeric(4, 2), default=0.0)
    is_moyenne_classe_active = db.Column(db.Boolean, default=True)
    is_composition_active = db.Column(db.Boolean, default=True)
    coefficient = db.Column(db.Integer, nullable=False)
    appreciation = db.Column(db.Text)
    period = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    student = db.relationship('User', back_populates='grades_as_student', foreign_keys=[student_id])
    teacher = db.relationship('User', back_populates='grades_as_teacher', foreign_keys=[teacher_id])

    def __repr__(self):
        return f'<Grade {self.subject} for student {self.student_id}>'

class BulletinStructure(db.Model):
    __tablename__ = 'bulletin_structures'

    id = db.Column(db.Integer, primary_key=True)
    filiere_id = db.Column(db.Integer, db.ForeignKey('filieres.id', ondelete='CASCADE'), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    filiere = db.relationship('Filiere', back_populates='bulletin_structure')

class Report(db.Model):
    __tablename__ = 'reports'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    filiere_id = db.Column(db.Integer, db.ForeignKey('filieres.id', ondelete='CASCADE'), nullable=False)
    period = db.Column(db.String(100), nullable=False)
    averages = db.Column(db.JSON, nullable=False)
    class_statistics = db.Column(db.JSON, nullable=False)
    rank = db.Column(db.Integer, nullable=False)
    total_students = db.Column(db.Integer, nullable=False)
    appreciation = db.Column(db.Text) # This was a generated column, we'll handle it in the application logic
    generated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    approved_by = db.Column(db.JSON)

    # Relationships
    student = db.relationship('User', foreign_keys=[student_id])
    filiere = db.relationship('Filiere', back_populates='reports')

class Session(db.Model):
    __tablename__ = 'sessions'

    id = db.Column(db.String, primary_key=True) # Using UUID as string
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    refresh_token = db.Column(db.Text, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    action = db.Column(db.String(50), nullable=False)
    table_name = db.Column(db.String(50), nullable=False)
    record_id = db.Column(db.Integer)
    old_values = db.Column(db.JSON)
    new_values = db.Column(db.JSON)
    ip_address = db.Column(db.String(45)) # To store IP address as string
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
