# API Contracts

This directory contains the **single source of truth** for all API definitions in QuizBuilder Pro.

## Contract-First Development

All API changes must start here before implementation. This ensures:
- Type safety across frontend and backend
- Clear contracts reviewed before coding begins
- Automatic detection of breaking changes
- Generated types stay in sync

## Files

- `openapi.yaml` - Main OpenAPI 3.1 specification
- `schemas/` - Reusable schema components (future use)

## Workflow

### 1. Architect Proposes API Changes
```bash
# Edit openapi.yaml with new endpoints or schemas
vim openapi.yaml

# Validate the spec
npx @redocly/cli lint openapi.yaml
```

### 2. User Reviews & Approves
- Review the OpenAPI spec changes
- Approve or request modifications

### 3. Backend Engineer Implements
```bash
# Regenerate Pydantic models from OpenAPI spec
cd backend
npm run generate:models

# Implement endpoints matching the contract
# FastAPI will auto-generate OpenAPI - verify it matches
```

### 4. Frontend Engineer Integrates
```bash
# Regenerate TypeScript types from OpenAPI spec
cd frontend
npm run generate:types

# Use generated types in API client
import { Quiz, CreateQuizRequest } from '@/api/types'
```

## Validation

### Lint OpenAPI Spec
```bash
npx @redocly/cli lint openapi.yaml
```

### Preview API Docs
```bash
npx @redocly/cli preview-docs openapi.yaml
```

### Verify Backend Matches Contract
```bash
# Start backend server
cd backend && uvicorn app.main:app

# Compare generated OpenAPI to contract
curl http://localhost:8000/openapi.json > /tmp/actual.json
diff openapi.yaml /tmp/actual.json
```

## Phase Evolution

### Phase 0 (Current)
- `/health` - Health check endpoint

### Phase 1
- `/quizzes` - CRUD operations
- `/quizzes/{id}/cmd` - Command pattern for modifications

### Phase 2 (Future)
- `/quizzes/{id}/history` - Audit log retrieval
- `/quizzes/{id}/rollback` - Time Travel functionality

### Phase 3 (Future)
- `/quizzes/{id}/chat` - AI chat integration
- `/tokens` - Token usage tracking

## Key Principles

1. **Never Break Contracts** - Use versioning for breaking changes
2. **Document Examples** - All requests should have example payloads
3. **Validate Strictly** - Use min/max lengths, formats, enums
4. **Design for Testing** - Make contracts easily mockable
