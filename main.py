from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Any
import json

from database import get_db, create_tables, add_sample_data, Project
from ai_service import AIService

# Create FastAPI app
app = FastAPI(
    title="AI-Powered Project Query API",
    description="An API that translates natural language queries to database commands and returns humanized responses",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI service
ai_service = AIService()

# Pydantic models
class QueryRequest(BaseModel):
    prompt: str

class QueryResponse(BaseModel):
    original_prompt: str
    sql_query: str
    humanized_response: str
    raw_data: List[Dict[str, Any]]

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    create_tables()
    add_sample_data()

# Health check endpoint
@app.get("/")
async def root():
    return {
        "message": "AI-Powered Project Query API is running!",
        "endpoints": {
            "query": "/query - Send natural language queries about projects",
            "docs": "/docs - API documentation",
            "health": "/health - Health check"
        }
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running successfully"}

# Main query endpoint
@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest, db: Session = Depends(get_db)):
    """
    Process natural language queries about projects.
    
    Example prompts:
    - "I want to get the project which use react"
    - "How many projects are running on Vue.js?"
    - "Show me all active projects"
    - "List all completed projects"
    """
    try:
        # Step 1: Translate natural language to SQL
        sql_query = ai_service.translate_to_sql(request.prompt)
        
        # Step 2: Execute SQL query
        try:
            from sqlalchemy import text
            result = db.execute(text(sql_query))
            
            # Handle different types of queries
            if "COUNT" in sql_query.upper():
                # For count queries
                count_result = result.fetchone()
                raw_data = [{"count": count_result[0] if count_result else 0}]
            else:
                # For select queries
                rows = result.fetchall()
                columns = result.keys()
                raw_data = [dict(zip(columns, row)) for row in rows]
                
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
        
        # Step 3: Humanize the response
        humanized_response = ai_service.humanize_response(raw_data, request.prompt)
        
        return QueryResponse(
            original_prompt=request.prompt,
            sql_query=sql_query,
            humanized_response=humanized_response,
            raw_data=raw_data
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

# Get all projects endpoint (for testing)
@app.get("/projects")
async def get_all_projects(db: Session = Depends(get_db)):
    """Get all projects from the database"""
    projects = db.query(Project).all()
    return [
        {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "technology": project.technology,
            "status": project.status,
            "created_at": project.created_at,
            "updated_at": project.updated_at
        }
        for project in projects
    ]

# Add new project endpoint
@app.post("/projects")
async def create_project(
    name: str,
    description: str,
    technology: str,
    status: str = "active",
    db: Session = Depends(get_db)
):
    """Add a new project to the database"""
    project = Project(
        name=name,
        description=description,
        technology=technology,
        status=status
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return {
        "message": "Project created successfully",
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "technology": project.technology,
            "status": project.status
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
