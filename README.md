# Smart Resume Ranker

A full-stack application for ranking resumes against job descriptions using BERT embeddings and semantic similarity. The system includes a FastAPI backend and a React frontend.

## Features

- 🔐 **Secure Authentication**: JWT-based user authentication
- 📁 **Per-User Resume Management**: Upload, store, and manage resumes
- 💼 **Job Description Management**: Create and manage job descriptions
- 🧠 **AI-Powered Resume Ranking**: Rank resumes based on semantic similarity to job descriptions
- 📊 **Export Results**: Download ranking results as CSV
- 🖥️ **Modern UI**: Responsive React frontend with Tailwind CSS

## Tech Stack

### Backend
- **Framework**: FastAPI
- **Database**: MySQL with SQLAlchemy ORM
- **Authentication**: JWT (OAuth2PasswordBearer)
- **NLP**: Sentence Transformers (BERT)
- **File Processing**: PyMuPDF, python-docx
- **Data Validation**: Pydantic

### Frontend
- **Framework**: React
- **UI**: Tailwind CSS
- **HTTP Client**: Axios
- **Routing**: React Router

## Project Structure

```
smart-resume-ranker/
├── backend/
│   ├── app/
│   │   ├── core/           # Core functionality (config, database, auth)
│   │   ├── models/         # Database models
│   │   ├── routers/        # API endpoints
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── utils/          # Utility functions
│   │   └── main.py         # FastAPI application
│   ├── uploads/            # Directory for uploaded files
│   ├── .env                # Environment variables
│   └── requirements.txt    # Backend dependencies
├── frontend/
│   ├── public/             # Static files
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── context/        # React context providers
│   │   ├── pages/          # Page components
│   │   ├── utils/          # Utility functions
│   │   └── App.js          # Main React component
│   ├── package.json        # Frontend dependencies
│   └── tailwind.config.js  # Tailwind CSS configuration
└── start_servers.bat       # Batch script to start both servers
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository-url>
cd smart-resume-ranker
```

### 2. Backend Setup

#### Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

#### Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

#### Set up the database

1. Create a MySQL database named `resume_ranker`
2. Update the `.env` file with your database credentials

```
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=resume_ranker

# JWT Authentication
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# BERT Model Settings
MODEL_NAME=all-MiniLM-L6-v2
```

> **Note**: If your password contains special characters like `@`, they will be automatically URL-encoded by the application.

### 3. Frontend Setup

#### Install frontend dependencies

```bash
cd frontend
npm install
```

### 4. Running the Application

#### Option 1: Using the Batch Script (Recommended for Windows)

From the project root directory, run:

```bash
.\start_servers.bat
```

This will:
- Start the backend server at http://localhost:8000
- Start the frontend server at http://localhost:3000
- Open separate command windows for each server

#### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

### 5. Accessing the Application

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**:
  - Swagger UI: http://localhost:8000/docs
  - ReDoc: http://localhost:8000/redoc

## API Endpoints

### Authentication
- `POST /api/register`: Create a new user account
- `POST /api/login`: Login and receive JWT token

### Resumes
- `POST /api/upload_resume`: Upload a resume file (PDF/DOCX)
- `GET /api/resumes`: Get all resumes uploaded by the user
- `GET /api/resumes/{resume_id}`: Get a specific resume by ID
- `DELETE /api/resumes/{resume_id}`: Delete a resume

### Job Descriptions
- `POST /api/upload_jd`: Submit a job description
- `GET /api/job_descriptions`: Get all job descriptions submitted by the user
- `GET /api/job_descriptions/{jd_id}`: Get a specific job description
- `PUT /api/job_descriptions/{jd_id}`: Update a job description
- `DELETE /api/job_descriptions/{jd_id}`: Delete a job description

### Rankings
- `GET /api/ranked_resumes?jd_id={id}`: Get ranked list of resumes for a specific job description
- `GET /api/download_csv?jd_id={id}`: Download ranked resumes as CSV

## Sample Data

### Register a new user
```json
{
  "email": "user@example.com",
  "username": "testuser",
  "password": "securepassword"
}
```

### Upload a job description
```json
{
  "title": "Software Engineer",
  "content": "We are looking for a Software Engineer with experience in Python, FastAPI, and machine learning..."
}
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Verify your MySQL server is running
   - Check the credentials in the `.env` file
   - Ensure the `resume_ranker` database exists

2. **Port Conflicts**
   - If port 8000 or 3000 is already in use, you may need to change the port:
     - For backend: `uvicorn app.main:app --reload --port 8001`
     - For frontend: Edit `package.json` and add `"start": "PORT=3001 react-scripts start"`

3. **CORS Issues**
   - If you see CORS errors in the browser console, ensure the backend is running and accessible

4. **Authentication Issues**
   - Clear browser localStorage and try logging in again
   - Check if the JWT token is being properly sent in API requests

### Restarting Servers

If you encounter issues, you can restart both servers by:

1. Closing the command windows
2. Running the batch script again: `.\start_servers.bat`

## License

MIT
