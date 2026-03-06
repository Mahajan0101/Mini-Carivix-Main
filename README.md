# Mini Carivix

## Prerequisites

- **Node.js** v18+
- **Python** 3.9+
- **Vite** v7.3.1
- **React** v18.3.1
- **TypeScript** v5.5.3
- **FastAPI** (Python)
- **Supabase JS** v2.94.0

---

## Setup & Execution

### Step 1: Configure Environment

```bash
cp .env.example .env
```

### Step 2: Install Frontend Dependencies

```bash
npm install
```

### Step 3: Set Up Python Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r virtual_assistant/requirements.txt
python -m spacy download en_core_web_sm
```

### Step 4: Run the Application

**Run both together:**

```bash
npm run dev:all
```

**Or run separately:**

```bash
# Terminal 1 – Frontend
npm run dev

# Terminal 2 – Backend
npm run dev:backend
```

| Service  | URL                          |
|----------|------------------------------|
| Frontend | `http://localhost:5173`      |
| Backend  | `http://localhost:8000`      |
| API Docs | `http://localhost:8000/docs` |

---

This README.md file is created for the Mini Carivix project by Karthik Mahajan (Full Stack Developer).
