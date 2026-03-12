# Mini Carivix

Mini Carivix is an intelligent, full-stack application that provides an AI-driven chat interface for data analysis, user preference modeling, and secure authentication. The project consists of a sleek React frontend and a powerful Python FastAPI backend powered by machine learning models to analyze shopping preferences and user queries.

## 🛠️ Technology Stack

**Frontend:**
- React v18.3.1 (Vite v7.3.1)
- TypeScript v5.5.3
- Tailwind CSS (Vanilla CSS for tokens & utilities)
- Supabase JS (Authentication & Database Client)

**Backend:**
- Python 3.9 - 3.12 
- FastAPI (with Uvicorn)
- Machine Learning (scikit-learn, pandas, spacy)

## 🚀 Getting Started

### Prerequisites

- **Node.js**: v18 or heavily newer.
- **Python**: 3.9 - 3.12 (Stable)
- **Supabase**: Account and Project URL/Anon Key configured in `.env` variables if running independently.

### Step 1: Install Frontend Dependencies

```bash
npm install
```

### Step 2: Set Up Python Virtual Environment & Backend

```bash
cd backend_module
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Step 3: Run the Application

You can launch both the React Frontend and the FastAPI Backend concurrently using the provided NPM script:

```bash
# Terminal 1 – Frontend (From root directory)
npm run dev

# Terminal 2 – Backend (From root directory, launches Python process)
npm run dev:backend
```

### Endpoints / Services
| Service  | URL                          |
|----------|------------------------------|
| Frontend | `http://localhost:5173`      |
| Backend  | `http://localhost:8000`      |
| API Docs | `http://localhost:8000/docs` |

---
*This README.md file is created for the Mini Carivix project by Karthik Mahajan (Full Stack Developer).*
