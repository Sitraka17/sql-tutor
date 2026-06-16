"""
FastAPI backend for SQL Tutor
Durham Business School · MSc Quantitative Finance
"""
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Any
import sys
from pathlib import Path

# Add parent directory to path to import sql_tutor
sys.path.insert(0, str(Path(__file__).parent.parent))

from sql_tutor.database import create_connection
from sql_tutor.exercises import EXERCISES, EXERCISE_INDEX, get_ordered_modules
from sql_tutor.grader import Grader
from sql_tutor.progress import ProgressTracker

app = FastAPI(title="SQL Tutor API", version="1.0.0")

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global database connection (seeded once per server start)
db_conn = create_connection()
grader = Grader(db_conn)

# ─────────────────────────────────────────────────────────────────────────────
# Pydantic Models
# ─────────────────────────────────────────────────────────────────────────────

class ExerciseDetail(BaseModel):
    id: str
    module: str
    module_order: int
    title: str
    tier: str
    topic: str
    finance_context: str
    career_relevance: str
    description: str
    schema_hint: str
    learning_objective: str
    common_mistake: str
    key_takeaway: str
    completed: bool = False

class QuerySubmission(BaseModel):
    exercise_id: str
    student_name: str
    query: str

class GradeResponse(BaseModel):
    passed: bool
    feedback: str
    error: Optional[str] = None
    student_rows: int = 0
    expected_rows: int = 0

class SchemaTable(BaseModel):
    name: str
    columns: list[dict[str, str]]

class StudentProgress(BaseModel):
    student_name: str
    total_score: int
    completed_count: int
    total_exercises: int
    modules: dict[str, dict[str, Any]]

# ─────────────────────────────────────────────────────────────────────────────
# Routes: Exercises
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/api/exercises")
def get_all_exercises(student_name: str = "student"):
    """Get all exercises organized by module."""
    tracker = ProgressTracker(student_name)
    modules = get_ordered_modules()
    
    result = {}
    for module_order, module_name, exercises_in_module in modules:
        result[module_name] = []
        for exercise in exercises_in_module:
            ex_dict = {
                "id": exercise.id,
                "module": exercise.module,
                "module_order": exercise.module_order,
                "title": exercise.title,
                "tier": exercise.tier,
                "topic": exercise.topic,
                "completed": tracker.is_completed(exercise.id),
            }
            result[module_name].append(ex_dict)
    
    return result

@app.get("/api/exercises/{exercise_id}")
def get_exercise_detail(exercise_id: str, student_name: str = "student"):
    """Get detailed information about a specific exercise."""
    if exercise_id not in EXERCISE_INDEX:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    exercise = EXERCISE_INDEX[exercise_id]
    tracker = ProgressTracker(student_name)
    
    return ExerciseDetail(
        id=exercise.id,
        module=exercise.module,
        module_order=exercise.module_order,
        title=exercise.title,
        tier=exercise.tier,
        topic=exercise.topic,
        finance_context=exercise.finance_context,
        career_relevance=exercise.career_relevance,
        description=exercise.description,
        schema_hint=exercise.schema_hint,
        learning_objective=exercise.learning_objective,
        common_mistake=exercise.common_mistake,
        key_takeaway=exercise.key_takeaway,
        completed=tracker.is_completed(exercise.id),
    )

# ─────────────────────────────────────────────────────────────────────────────
# Routes: Query Execution & Grading
# ─────────────────────────────────────────────────────────────────────────────

@app.post("/api/submit")
def submit_query(submission: QuerySubmission):
    """Submit a query for grading."""
    if submission.exercise_id not in EXERCISE_INDEX:
        raise HTTPException(status_code=404, detail="Exercise not found")
    
    exercise = EXERCISE_INDEX[submission.exercise_id]
    
    # Grade the submission
    result = grader.grade(exercise, submission.query)
    
    # Record attempt
    tracker = ProgressTracker(submission.student_name)
    if result.passed:
        tracker.record(submission.exercise_id, passed=True, hint_level=0)
    
    return GradeResponse(
        passed=result.passed,
        feedback=result.feedback,
        error=result.error,
        student_rows=len(result.student_df) if result.student_df is not None else 0,
        expected_rows=len(result.expected_df) if result.expected_df is not None else 0,
    )

@app.post("/api/execute")
def execute_query(submission: QuerySubmission):
    """Execute a query without grading (for preview/learning)."""
    try:
        result_df = db_conn.execute(submission.query.strip()).df()
        return {
            "success": True,
            "rows": result_df.to_dict(orient="records"),
            "columns": list(result_df.columns),
            "row_count": len(result_df),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }

# ─────────────────────────────────────────────────────────────────────────────
# Routes: Database Schema
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/api/schema")
def get_schema():
    """Get database schema information."""
    schema = {}
    
    # Get all tables
    tables = db_conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema='memory'"
    ).df()
    
    for table_name in tables["table_name"]:
        # Get columns for each table
        columns_df = db_conn.execute(
            f"PRAGMA table_info({table_name})"
        ).df()
        
        columns = []
        for _, row in columns_df.iterrows():
            columns.append({
                "name": row["name"],
                "type": row["type"],
            })
        
        # Get row count
        count = db_conn.execute(f"SELECT COUNT(*) as cnt FROM {table_name}").df().iloc[0]["cnt"]
        
        schema[table_name] = {
            "columns": columns,
            "row_count": int(count),
        }
    
    return schema

@app.get("/api/schema/{table_name}/preview")
def get_table_preview(table_name: str):
    """Get first 10 rows of a table."""
    try:
        df = db_conn.execute(f"SELECT * FROM {table_name} LIMIT 10").df()
        return {
            "table_name": table_name,
            "columns": list(df.columns),
            "rows": df.to_dict(orient="records"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ─────────────────────────────────────────────────────────────────────────────
# Routes: Progress Tracking
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/api/progress/{student_name}")
def get_student_progress(student_name: str):
    """Get student's progress and scores."""
    tracker = ProgressTracker(student_name)
    modules = get_ordered_modules()
    
    module_progress = {}
    total_completed = 0
    
    for module_order, module_name, exercises_in_module in modules:
        completed = sum(1 for ex in exercises_in_module if tracker.is_completed(ex.id))
        total = len(exercises_in_module)
        total_completed += completed
        
        module_progress[module_name] = {
            "completed": completed,
            "total": total,
            "percentage": int((completed / total) * 100) if total > 0 else 0,
        }
    
    return StudentProgress(
        student_name=student_name,
        total_score=tracker.total_score(),
        completed_count=total_completed,
        total_exercises=len(EXERCISES),
        modules=module_progress,
    )

# ─────────────────────────────────────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/api/health")
def health():
    """Health check endpoint."""
    return {"status": "ok", "database": "connected"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
