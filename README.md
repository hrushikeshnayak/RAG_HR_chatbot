# HR Resource Query Chatbot

A comprehensive HR assistant chatbot that helps find suitable employees based on skills, experience, and project requirements using Retrieval-Augmented Generation (RAG) techniques.

## 🚀 Features

- **Natural Language Processing**: Ask questions in plain English
- **Semantic Search**: Uses sentence transformers and FAISS for intelligent employee matching
- **Real-time Chat Interface**: Clean Streamlit UI with chat history
- **Advanced Filtering**: Filter by experience, availability, and skills
- **RESTful API**: FastAPI backend with automatic documentation
- **Interactive Examples**: Pre-built query examples for easy testing

## 📁 Project Structure

```
hr-chatbot/
├── employee_data.json              # Employee dataset (16 records)
├── hr_chatbot_implementation.ipynb # Complete implementation notebook
├── streamlit_app.py               # Streamlit frontend application
└── README.md                      # This file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Quick Start (Recommended)
1. **Create and activate virtual environment:**
   ```bash
   cd /Users/hrushikeshnayak/Desktop/GeekyAnt/hr-chatbot
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the complete system:**
   ```bash
   ./start_chatbot.sh  # This starts both backend and frontend
   ```

### Manual Setup
If you prefer to run components separately:

#### Step 1: Setup Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Step 2: Start the Backend Server
```bash
python backend_server.py
```
The server will be available at `http://127.0.0.1:8000`
API documentation: `http://127.0.0.1:8000/docs`

#### Step 3: Launch the Frontend (in new terminal)
```bash
source venv/bin/activate  # Activate virtual environment
streamlit run streamlit_app.py
```

The Streamlit app will open in your browser at `http://localhost:8501`

## 💻 Usage Examples

### Sample Queries
- "Find Python developers with 3+ years experience"
- "Who can work on machine learning projects?"
- "I need React developers for frontend work"
- "Find DevOps engineers with Kubernetes experience"
- "Who has worked on mobile app development?"
- "Find data scientists with SQL skills"

### API Endpoints

#### POST /chat
Send natural language queries to the chatbot.
```json
{
  "query": "Find Python developers with machine learning experience"
}
```

#### POST /employees/search
Advanced employee search with filters.
```json
{
  "query": "Python developer",
  "top_k": 5,
  "available_only": true,
  "min_experience": 3
}
```

#### GET /employees
Get all employees in the database.

#### GET /health
Check API server health status.

## 🏗️ Architecture

### Data Layer
- **Employee Dataset**: 16 comprehensive employee records
- **Skills & Experience**: Diverse technical skills and project history
- **Availability Status**: Real-time availability tracking

### AI/ML Components
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2)
- **Vector Search**: FAISS for fast similarity search
- **Query Processing**: Natural language requirement extraction
- **Response Generation**: Template-based responses (easily extendable to LLM)

### Backend (FastAPI)
- **Async Support**: Non-blocking request handling
- **Auto Documentation**: Swagger UI at /docs
- **CORS Enabled**: Frontend integration ready
- **Error Handling**: Comprehensive error responses

### Frontend (Streamlit)
- **Chat Interface**: Real-time conversation UI
- **Example Queries**: Quick-start buttons
- **Employee Stats**: Database overview in sidebar
- **Responsive Design**: Clean, professional layout

## 🔧 Technical Choices

### Why Sentence Transformers?
- Lightweight and fast
- Good semantic understanding
- No API keys required
- Runs locally

### Why FAISS?
- Extremely fast similarity search
- Memory efficient
- Scalable to large datasets
- Industry standard

### Why FastAPI?
- High performance async framework
- Automatic API documentation
- Type hints and validation
- Easy deployment

### Why Streamlit?
- Rapid prototyping
- Beautiful UI with minimal code
- Built-in chat components
- Easy integration with APIs

## 📊 Employee Dataset

The dataset includes 16 diverse employees with:
- **Technical Skills**: Python, JavaScript, Java, Go, Rust, etc.
- **Domain Expertise**: Web dev, ML, DevOps, Mobile, Data Science
- **Experience Levels**: 3-7 years across different specializations
- **Project History**: Real-world project examples
- **Availability**: Current availability status

## 🚀 Future Improvements

### Short Term
- [ ] Add more sophisticated filtering options
- [ ] Implement employee skill similarity scoring
- [ ] Add project complexity matching
- [ ] Include employee location data

### Medium Term
- [ ] Integrate with actual HRIS systems
- [ ] Add LLM integration (OpenAI/Llama)
- [ ] Implement user authentication
- [ ] Add employee profile photos

### Long Term
- [ ] Multi-tenant support
- [ ] Advanced analytics dashboard
- [ ] Integration with project management tools
- [ ] Mobile application
- [ ] Voice interface support

## 🛟 Troubleshooting

### Common Issues

1. **API Server Not Starting**
   - Check if port 8000 is available
   - Ensure all dependencies are installed
   - Run the notebook cells in order

2. **Streamlit Connection Error**
   - Make sure FastAPI server is running first
   - Check the API_BASE_URL in streamlit_app.py
   - Verify firewall settings

3. **Slow Search Results**
   - First search may be slower (model loading)
   - Subsequent searches should be fast
   - Consider upgrading to GPU for large datasets

4. **Import Errors**
   - Install missing packages: `pip install <package-name>`
   - Check Python version compatibility
   - Use virtual environment for clean setup

## 📄 API Documentation

When the FastAPI server is running, visit:
- **Interactive Docs**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **OpenAPI JSON**: http://127.0.0.1:8000/openapi.json

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the implementation notebook
3. Test with the provided example queries
4. Check API documentation at /docs

---


