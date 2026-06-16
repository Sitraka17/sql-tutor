# SQL Tutor — Web Version 🌐

A modern, browser-based SQL learning platform for Quantitative Finance students.

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm

### Installation & Running

**Option 1: Using the startup script (Recommended)**
```bash
cd /workspaces/sql-tutor
chmod +x start-web.sh
./start-web.sh
```

**Option 2: Manual startup**

Terminal 1 - Backend:
```bash
cd backend
pip install -r requirements.txt
python main.py
```

Terminal 2 - Frontend:
```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000 in your browser.

## 📊 Features

### 🎓 Learning Interface
- **Interactive SQL Editor** - Monaco-powered editor with syntax highlighting
- **Real-time Execution** - Run queries and see results instantly
- **Auto-grading** - Automatic evaluation against reference solutions
- **Hint System** - Contextual hints when you get stuck

### 📈 Progress Tracking
- Per-student progress persistence
- Module-based learning path
- Score tracking across 18 exercises
- Visual progress indicators

### 🗄️ Database Schema Explorer
- Interactive table browser
- Column type information
- Row count statistics
- Real-time data preview

### 📚 Educational Content
- Financial context for each exercise
- Career relevance information
- Common mistakes to avoid
- Key takeaways for each lesson

## 🏗️ Architecture

```
sql-tutor/
├── backend/              # FastAPI server
│   ├── main.py          # API routes & server
│   └── requirements.txt  # Python dependencies
├── frontend/            # React app (Vite)
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   │   │   ├── Dashboard.jsx        # Main layout
│   │   │   ├── EditorPanel.jsx      # SQL editor
│   │   │   ├── SchemaExplorer.jsx   # Database explorer
│   │   │   └── ...
│   │   └── index.css
│   └── package.json
├── sql_tutor/           # Core Python logic (shared)
│   ├── database.py      # DuckDB setup & seeding
│   ├── exercises.py     # Exercise registry
│   ├── grader.py        # Auto-grading engine
│   └── progress.py      # Progress tracking
└── start-web.sh         # Startup script
```

## 🔌 API Endpoints

### Exercises
- `GET /api/exercises` - List all exercises
- `GET /api/exercises/{id}` - Get exercise details

### Query Execution
- `POST /api/execute` - Execute query (preview mode)
- `POST /api/submit` - Submit query for grading

### Database
- `GET /api/schema` - Get database schema
- `GET /api/schema/{table}/preview` - Preview table data

### Progress
- `GET /api/progress/{student_name}` - Get student progress

### Health
- `GET /api/health` - Health check

## 🎨 UI/UX Design

### Color Scheme
- **Primary**: Cyan (#06B6D4) - Interactions & highlights
- **Danger**: Red (#DC2626) - Error states
- **Success**: Green (#16A34A) - Completion
- **Background**: Slate-950 (#030712) - Dark mode

### Layout
- **Sidebar**: Exercise navigator with module grouping
- **Main Editor**: SQL editor with tabs for theory/task
- **Right Panel**: Live database schema explorer
- **Bottom**: Query results with pagination

## 🔧 Customization

### Adding New Exercises
Edit `sql_tutor/exercises.py` and register with `EXERCISES` list.

### Changing Database
Modify `sql_tutor/database.py` to change seeded data or tables.

### Styling
- Tailwind CSS configuration: `frontend/tailwind.config.js`
- Global styles: `frontend/src/index.css`

## 📝 Development

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
python main.py
# API docs at http://localhost:8000/docs
```

### Frontend (React)
```bash
cd frontend
npm install
npm run dev
# Hot reload on save
```

## 🐛 Troubleshooting

### Port already in use
- Backend: Change port in `backend/main.py`
- Frontend: Change port in `frontend/vite.config.js`

### CORS errors
- Check CORS origins in `backend/main.py` line ~26

### Database connection failed
- Ensure DuckDB installation: `pip install duckdb`

## 📦 Production Deployment

### Build Frontend
```bash
cd frontend
npm run build
# Outputs to dist/
```

### Run Backend with Frontend
```python
# Serve frontend static files from FastAPI
from fastapi.staticfiles import StaticFiles
app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")
```

## 📞 Support

For issues or suggestions, please reach out to **Sitraka Forler** (s.forler@durham.ac.uk)

---

**Durham Business School · MSc Quantitative Finance**
