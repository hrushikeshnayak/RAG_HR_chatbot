#!/usr/bin/env python3
"""
FastAPI Backend Server for HR Chatbot
Run this script to start the backend API server.
"""

import json
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
from typing import List, Dict, Any
import re
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os
import sys

# Get the directory of this script
script_dir = os.path.dirname(os.path.abspath(__file__))

# Load employee data
employee_data_path = os.path.join(script_dir, 'employee_data.json')
with open(employee_data_path, 'r') as f:
    employees_data = json.load(f)

print(f"Loaded {len(employees_data)} employee records")

# Initialize the sentence transformer model
print("Loading sentence transformer model...")
model = SentenceTransformer('all-MiniLM-L6-v2')
print("Model loaded successfully!")

def create_employee_text(employee):
    """Create a text representation of an employee for embedding."""
    skills_text = ", ".join(employee['skills'])
    projects_text = ", ".join(employee['past_projects'])
    
    text = f"""
    Name: {employee['name']}
    Skills: {skills_text}
    Experience: {employee['experience_years']} years
    Past Projects: {projects_text}
    Availability: {employee['availability']}
    """.strip()
    
    return text

# Create text representations for all employees
employee_texts = [create_employee_text(emp) for emp in employees_data]
print(f"Created text representations for {len(employee_texts)} employees")

# Create embeddings for all employee texts
print("Creating embeddings... (this may take a few moments)")
embeddings = model.encode(employee_texts)
print(f"Created embeddings with shape: {embeddings.shape}")

# Create FAISS index for fast similarity search
dimension = embeddings.shape[1]
index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity

# Normalize embeddings for cosine similarity
faiss.normalize_L2(embeddings)
index.add(embeddings.astype('float32'))

print(f"FAISS index created with {index.ntotal} vectors")

def search_employees(query: str, top_k: int = 5) -> List[Dict]:
    """Search for employees based on a natural language query."""
    
    # Create embedding for the query
    query_embedding = model.encode([query])
    faiss.normalize_L2(query_embedding)
    
    # Search for similar employees
    scores, indices = index.search(query_embedding.astype('float32'), top_k)
    
    # Get the matching employees with scores
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx < len(employees_data):  # Valid index
            employee = employees_data[idx].copy()
            employee['similarity_score'] = float(score)
            results.append(employee)
    
    return results

def filter_by_availability(employees: List[Dict], available_only: bool = True) -> List[Dict]:
    """Filter employees by availability status."""
    if available_only:
        return [emp for emp in employees if emp['availability'] == 'available']
    return employees

def filter_by_experience(employees: List[Dict], min_years: int = 0) -> List[Dict]:
    """Filter employees by minimum experience years."""
    return [emp for emp in employees if emp['experience_years'] >= min_years]

def extract_requirements_from_query(query: str) -> Dict[str, Any]:
    """Extract requirements from natural language query."""
    requirements = {
        'skills': [],
        'min_experience': 0,
        'available_only': True
    }
    
    # Extract experience requirements
    exp_patterns = [
        r'(\d+)\s*\+?\s*years?\s+experience',
        r'(\d+)\s*\+?\s*years?',
        r'minimum\s+(\d+)\s+years?',
        r'at least\s+(\d+)\s+years?'
    ]
    
    for pattern in exp_patterns:
        match = re.search(pattern, query.lower())
        if match:
            requirements['min_experience'] = int(match.group(1))
            break
    
    # Check if query asks for busy employees too
    if 'busy' in query.lower() or 'all employees' in query.lower():
        requirements['available_only'] = False
    
    return requirements

def generate_response(query: str, employees: List[Dict]) -> str:
    """Generate a natural language response based on found employees."""
    
    if not employees:
        return "I couldn't find any employees matching your criteria. Try adjusting your requirements or ask about different skills."
    
    # Extract query requirements
    requirements = extract_requirements_from_query(query)
    
    response = f"I found {len(employees)} employee(s) matching your query:\n\n"
    
    for i, emp in enumerate(employees, 1):
        availability_emoji = "✅" if emp['availability'] == 'available' else "🔴"
        
        response += f"{i}. **{emp['name']}** {availability_emoji}\n"
        response += f"   • Experience: {emp['experience_years']} years\n"
        response += f"   • Key Skills: {', '.join(emp['skills'][:4])}{'...' if len(emp['skills']) > 4 else ''}\n"
        response += f"   • Notable Projects: {', '.join(emp['past_projects'][:2])}\n"
        response += f"   • Status: {emp['availability'].title()}\n"
        if 'similarity_score' in emp:
            response += f"   • Match Score: {emp['similarity_score']:.2f}\n"
        response += "\n"
    
    if requirements['available_only'] and any(emp['availability'] == 'busy' for emp in employees):
        response += "💡 *Note: Some results may include busy employees. Specify 'available only' for immediate assignments.*"
    
    return response

def process_hr_query(query: str) -> str:
    """Main function to process HR queries and return responses."""
    
    # Step 1: Extract requirements from query
    requirements = extract_requirements_from_query(query)
    
    # Step 2: Search for relevant employees
    employees = search_employees(query, top_k=10)
    
    # Step 3: Apply filters
    if requirements['min_experience'] > 0:
        employees = filter_by_experience(employees, requirements['min_experience'])
    
    if requirements['available_only']:
        employees = filter_by_availability(employees, available_only=True)
    
    # Step 4: Limit to top results
    employees = employees[:5]
    
    # Step 5: Generate response
    response = generate_response(query, employees)
    
    return response

# Define Pydantic models for API requests and responses
class ChatRequest(BaseModel):
    query: str
    
class ChatResponse(BaseModel):
    response: str
    timestamp: str
    
class EmployeeSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    available_only: bool = True
    min_experience: int = 0

# Create FastAPI app
app = FastAPI(
    title="HR Resource Query API",
    description="API for finding suitable employees based on skills and requirements",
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

@app.get("/")
async def root():
    return {"message": "HR Resource Query API is running!"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint for processing HR queries."""
    try:
        response = process_hr_query(request.query)
        return ChatResponse(
            response=response,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/employees/search")
async def search_employees_endpoint(request: EmployeeSearchRequest):
    """Search employees with detailed filtering options."""
    try:
        # Search for employees
        employees = search_employees(request.query, request.top_k)
        
        # Apply filters
        if request.min_experience > 0:
            employees = filter_by_experience(employees, request.min_experience)
        
        if request.available_only:
            employees = filter_by_availability(employees, available_only=True)
        
        return {
            "employees": employees,
            "total_found": len(employees),
            "query": request.query,
            "filters_applied": {
                "min_experience": request.min_experience,
                "available_only": request.available_only
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching employees: {str(e)}")

@app.get("/employees")
async def get_all_employees():
    """Get all employees in the database."""
    return {"employees": employees_data, "total": len(employees_data)}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "total_employees": len(employees_data),
        "model_loaded": model is not None,
        "index_size": index.ntotal if index else 0
    }

if __name__ == "__main__":
    print("🚀 Starting HR Chatbot API Server...")
    print("📊 Server will be available at: http://127.0.0.1:8000")
    print("📖 API Documentation: http://127.0.0.1:8000/docs")
    print("🔄 To stop the server, press Ctrl+C")
    print("-" * 50)
    
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
