import streamlit as st
import requests
import json
from datetime import datetime
import time

# Configure Streamlit page
st.set_page_config(
    page_title="HR Resource Query Chatbot",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "http://127.0.0.1:8000"

def check_api_health():
    """Check if the FastAPI backend is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def send_chat_message(query):
    """Send a query to the chatbot API."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json={"query": query},
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code}"}
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection error: {str(e)}"}

def get_all_employees():
    """Fetch all employees from the API."""
    try:
        response = requests.get(f"{API_BASE_URL}/employees", timeout=10)
        if response.status_code == 200:
            return response.json()["employees"]
        return []
    except:
        return []

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! I'm your HR Resource Assistant. I can help you find employees based on skills, experience, and project requirements. Try asking me something like 'Find Python developers with 3+ years experience' or 'Who can work on machine learning projects?'",
            "timestamp": datetime.now().strftime("%H:%M:%S")
        }
    ]

if "api_healthy" not in st.session_state:
    st.session_state.api_healthy = check_api_health()

# Sidebar
with st.sidebar:
    st.title("🏢 HR Chatbot")
    st.markdown("---")
    
    # API Status
    if st.session_state.api_healthy:
        st.success("✅ API Connected")
    else:
        st.error("❌ API Disconnected")
        if st.button("Retry Connection"):
            st.session_state.api_healthy = check_api_health()
            st.rerun()
    
    st.markdown("---")
    
    # Example queries
    st.subheader("💡 Example Queries")
    example_queries = [
        "Find Python developers with 3+ years experience",
        "Who can work on machine learning projects?",
        "I need React developers for frontend work",
        "Find DevOps engineers with Kubernetes experience",
        "Who has worked on mobile app development?",
        "Find data scientists with SQL skills"
    ]
    
    for query in example_queries:
        if st.button(query, key=f"example_{hash(query)}"):
            st.session_state.pending_query = query
    
    st.markdown("---")
    
    # Employee Statistics
    employees = get_all_employees()
    if employees:
        st.subheader("📊 Database Stats")
        total_employees = len(employees)
        available_employees = len([e for e in employees if e["availability"] == "available"])
        avg_experience = sum(e["experience_years"] for e in employees) / len(employees)
        
        st.metric("Total Employees", total_employees)
        st.metric("Available", available_employees)
        st.metric("Avg Experience", f"{avg_experience:.1f} years")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", type="secondary"):
        st.session_state.messages = st.session_state.messages[:1]  # Keep only the welcome message
        st.rerun()

# Main chat interface
st.title("👥 HR Resource Query Chatbot")
st.markdown("Find the right employees for your projects using natural language queries!")

# Display chat messages
chat_container = st.container()

with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            col1, col2 = st.columns([1, 0.1])
            with col1:
                st.markdown(message["content"])
            with col2:
                st.caption(message["timestamp"])

# Handle pending query from example buttons
if "pending_query" in st.session_state:
    query = st.session_state.pending_query
    del st.session_state.pending_query
    
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": query,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })
    
    # Process the query
    if st.session_state.api_healthy:
        with st.spinner("Searching for employees..."):
            response = send_chat_message(query)
            
        if "error" in response:
            assistant_message = f"Sorry, I encountered an error: {response['error']}"
        else:
            assistant_message = response["response"]
        
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_message,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
    else:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "Sorry, I can't process your request right now. The API server seems to be down. Please make sure the FastAPI server is running.",
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
    
    st.rerun()

# Chat input
if prompt := st.chat_input("Ask me about finding employees...", disabled=not st.session_state.api_healthy):
    # Add user message to chat history
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "timestamp": datetime.now().strftime("%H:%M:%S")
    })

    # Display user message
    with st.chat_message("user"):
        col1, col2 = st.columns([1, 0.1])
        with col1:
            st.markdown(prompt)
        with col2:
            st.caption(datetime.now().strftime("%H:%M:%S"))

    # Get assistant response
    with st.chat_message("assistant"):
        with st.spinner("Searching for employees..."):
            response = send_chat_message(prompt)
        
        if "error" in response:
            assistant_message = f"Sorry, I encountered an error: {response['error']}"
            st.error(assistant_message)
        else:
            assistant_message = response["response"]
            st.markdown(assistant_message)
        
        # Add assistant response to chat history
        st.session_state.messages.append({
            "role": "assistant",
            "content": assistant_message,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })

# Footer
st.markdown("---")
st.markdown(
    "💡 **Tips:** Be specific about skills, experience requirements, and project types for better results!"
)

# Show API status at bottom if disconnected
if not st.session_state.api_healthy:
    st.error(
        "⚠️ **API Server Not Running:** Please start the FastAPI server by running the backend code first. "
        "The server should be available at http://127.0.0.1:8000"
    )
