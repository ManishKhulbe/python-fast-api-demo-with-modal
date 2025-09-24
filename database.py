from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database URL - using SQLite for simplicity
DATABASE_URL = "sqlite:///./projects.db"

# Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class
Base = declarative_base()

# Project model
class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    technology = Column(String(50), nullable=False)
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Create tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Add sample data
def add_sample_data():
    db = SessionLocal()
    try:
        # Check if data already exists
        if db.query(Project).count() > 0:
            return
        
        sample_projects = [
            Project(
                name="E-commerce Platform",
                description="A full-stack e-commerce platform with React frontend",
                technology="React",
                status="active"
            ),
            Project(
                name="Task Management App",
                description="A task management application built with React and Node.js",
                technology="React",
                status="active"
            ),
            Project(
                name="Portfolio Website",
                description="Personal portfolio website using React and TypeScript",
                technology="React",
                status="completed"
            ),
            Project(
                name="Blog Platform",
                description="A blogging platform built with Vue.js",
                technology="Vue.js",
                status="active"
            ),
            Project(
                name="Mobile App Backend",
                description="Backend API for mobile application using Django",
                technology="Django",
                status="active"
            ),
            Project(
                name="Data Analytics Dashboard",
                description="Analytics dashboard built with Angular",
                technology="Angular",
                status="in_progress"
            ),
            Project(
                name="Social Media App",
                description="Social media application with React Native",
                technology="React",
                status="active"
            ),
            Project(
                name="API Gateway",
                description="Microservices API gateway using FastAPI",
                technology="FastAPI",
                status="active"
            )
        ]
        
        for project in sample_projects:
            db.add(project)
        
        db.commit()
        print("Sample data added successfully!")
        
    except Exception as e:
        print(f"Error adding sample data: {e}")
        db.rollback()
    finally:
        db.close()
