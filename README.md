# QuizBuilder Pro

**Version:** 1.0.0
**Status:** Phase 4 Complete - AI Co-Pilot Ready
**Objective:** AI-augmented quiz creation platform with complete undo/rollback capabilities

---

## Quick Start

### Prerequisites
- Python 3.13+
- Node.js 18+

### Run the App

```bash
# Start both servers
./start.sh

# Or manually:
cd backend && source venv/bin/activate && uvicorn app.main:app --reload &
cd frontend && npm run dev
```

- **Backend:** http://localhost:8000
- **Frontend:** http://localhost:5173
- **API Docs:** http://localhost:8000/docs

### Run Tests

```bash
# Run all tests (backend + frontend)
./test.sh

# Backend tests (81 tests, 86% coverage)
cd backend && pytest --cov=app

# Frontend type check
cd frontend && npm run type-check
```

---

## Project Structure

```
/quizbuilder-pro
├── /backend              # Python 3.13 + FastAPI
│   ├── /app
│   │   ├── /models       # Pydantic models (Quiz, Question, Audit)
│   │   ├── /services     # Business logic (commands, storage)
│   │   ├── /api          # Route handlers
│   │   ├── /ai           # AI providers (Bedrock, prompts)
│   │   └── main.py
│   └── /tests
│
├── /frontend             # React + TypeScript + Vite + Tailwind
│   ├── /src
│   │   ├── /api          # API client & types
│   │   ├── /components   # React components
│   │   ├── /store        # Zustand state management
│   │   └── App.tsx
│   └── package.json
│
└── /project-management   # Project docs (see README.md there)
    ├── /active           # Current work (bugs, designs)
    ├── /phases           # Completed phase history
    ├── /backlog          # Future enhancements
    └── /archive          # Historical plans
```

---

## Features

### ✅ Phase 0: Infrastructure
- Python 3.13 + FastAPI backend
- React + TypeScript + Tailwind frontend
- Complete testing setup

### ✅ Phase 1: Manual Quiz Creation
- Create/edit/delete quizzes and questions
- 4-answer validation (exactly 1 correct)
- Command pattern architecture
- Answer ID preservation
- 47 tests, 95% coverage

### ✅ Phase 2: UI/UX Modernization
- Professional navigation with logo
- Import/Export JSON functionality
- Modern styling and animations
- 53 tests, 95% coverage

### ✅ Phase 3: Time Travel (Undo/Redo)
- Snapshot-based audit logging
- History timeline UI (modal)
- One-click rollback to any point
- Answer IDs preserved across rollback
- 73 tests, 96% coverage

### ✅ Phase 4: AI Co-Pilot
- AI quiz generation from natural language prompts
- Chat with "Sancho" for conversational editing
- Auto-apply changes with 🤖 marker in history
- Three-panel layout (chat, questions, editor)
- Usage tracking and cost logging
- AWS Bedrock + Claude 3.5 Sonnet v2
- 81 tests, 86% coverage

---

## Architecture

### Command Pattern
All mutations go through a command pattern for audit trail:

```python
# POST /api/quizzes/{id}/cmd
{
  "payload": {
    "action": "add_question",
    "text": "Question text?",
    "answers": [...]
  }
}
```

### Time Travel
Every command creates an audit entry with before/after snapshots:
- O(1) rollback performance
- Complete history preservation
- Rollback of rollbacks supported

### Storage
- In-memory storage (ephemeral)
- Two data structures: quizzes + audit log
- Persistent storage planned for Phase 6

---

## API Endpoints

### Quizzes
- `GET /api/quizzes` - List all quizzes
- `POST /api/quizzes` - Create quiz
- `GET /api/quizzes/{id}` - Get quiz
- `DELETE /api/quizzes/{id}` - Delete quiz
- `POST /api/quizzes/{id}/cmd` - Execute command
- `POST /api/quizzes/import` - Import from JSON
- `GET /api/quizzes/{id}/export` - Export to JSON

### History (Phase 3)
- `GET /api/quizzes/{id}/history` - Get audit log
- `GET /api/quizzes/{id}/history/{event_id}` - Get specific event
- `POST /api/quizzes/{id}/rollback` - Rollback to event

### Chat (Phase 4)
- `POST /api/chat/generate` - Generate quiz from prompt
- `POST /api/quizzes/{id}/chat` - Chat with AI about quiz
- `GET /api/quizzes/{id}/chat/history` - Get chat history
- `GET /api/usage/stats` - Get usage statistics

---

## Development Principles

1. **Test-First** - All features need ≥95% coverage
2. **Type Safety** - Strict TypeScript + Python typing
3. **User-Centric** - Solve real problems, avoid over-engineering
4. **Incremental** - Ship complete phases, not partial features
5. **Performance** - Fast response times (<100ms for most operations)

---

## Roadmap

- **v0.1.0** - Phase 0 (Infrastructure) ✅
- **v0.2.0** - Phase 1 (Manual Creation) ✅
- **v0.3.0** - Phase 2 (UI/UX) ✅
- **v0.4.0** - Phase 3 (Time Travel) ✅
- **v1.0.0** - Phase 4 (AI Co-Pilot) ✅
- **v2.0.0** - Phase 5 (Advanced AI) - Planned

See `project-management/roadmap.md` for detailed plans.

---

## Contributing

Current focus: **Bug fixes and UX improvements**

1. Check active work in `project-management/active/`
2. Pick a task (bugs or designs)
3. Write tests first
4. Implement feature
5. Verify E2E scenarios
6. Submit for review

---

## Resources

- **Project Docs:** See `project-management/README.md` for full index
- **Active Work:** `project-management/active/` (bugs, designs)
- **Completed Phases:** `project-management/phases/`
- **API Documentation:** http://localhost:8000/docs

---

## License

Copyright © 2025. All rights reserved.

This software is proprietary and confidential. Unauthorized copying, distribution, or use of this software, via any medium, is strictly prohibited.
