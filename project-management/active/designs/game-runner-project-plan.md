# QuizRunner Pro - Project Plan

**Status:** Design Phase
**Related Project:** QuizBuilder Pro
**Architecture:** WebSocket-based real-time game server
**Integration:** File-based IPC via shared disk directory

---

## Overview

QuizRunner Pro is a real-time, interactive quiz game platform where players join games using a random code, compete in real-time, and see results on a shared display. The system integrates with QuizBuilder Pro via simplified file-based communication for quiz import and game control.

---

## Core Concept

### User Journey

**Game Host (QuizBuilder User)**
1. Creates/edits quiz in QuizBuilder Pro
2. Clicks "Start Game" → Generates 6-digit game code
3. Shares code with players
4. Opens admin panel with special admin link/code
5. Projects admin view on big screen
6. Starts quiz when players ready
7. Monitors progress, advances questions manually
8. Views final leaderboard and exports results

**Player**
1. Visits game site, enters 6-digit code
2. Enters lobby (chooses name + emoji)
3. Waits for game to start
4. Answers questions in real-time (timer countdown)
5. Sees immediate feedback (correct/wrong)
6. Views leaderboard after each question
7. Celebrates on final podium screen

**Spectator Display (Big Screen)**
1. Admin opens special display link
2. Shows game code + lobby with joined players
3. Displays questions with countdown timer
4. Shows live answer distribution (animated bars)
5. Reveals correct answer with celebration effects
6. Shows leaderboard after each question
7. Final podium with top 3 players and celebration

---

## Architecture

### Communication Flow

```
QuizBuilder Pro (Port 8000)
       ↓
    [Shared Disk Directory]
       ↓ (File-based IPC)
QuizRunner Pro Backend (Port 9000 - WebSocket)
       ↓
   WebSocket Connections
       ↓
   ├─ Player Clients
   ├─ Admin Client
   └─ Display Client
```

### Simplified File-Based IPC Protocol

**Shared Directory Structure:**
```
/tmp/quiz-shared/
├── temp/             # Temporary files during write (not watched)
│   └── {command_id}.json.tmp
├── inbox/            # QuizBuilder → QuizRunner (commands)
│   └── {command_id}.json
├── outbox/           # QuizRunner → QuizBuilder (responses)
│   └── {command_id}.json
└── data/             # Shared data
    ├── quizzes/      # Quiz exports
    │   └── {quiz_id}.json
    └── results/      # Game results
        └── {game_id}.json
```

**Simplified Command Format:**
```json
{
  "id": "cmd-uuid-1234",
  "action": "start_game",
  "timestamp": "2026-01-17T22:00:00Z",
  "quiz_id": "quiz-abc123"
}
```

**Simplified Response Format:**
```json
{
  "id": "cmd-uuid-1234",
  "status": "success",
  "timestamp": "2026-01-17T22:00:01Z",
  "game_id": "GAME-123456",
  "game_code": "456789",
  "admin_url": "http://localhost:9000/admin?token=admin-xyz789",
  "display_url": "http://localhost:9000/display?game=GAME-123456",
  "player_url": "http://localhost:9000/play"
}
```

**Communication Pattern with Atomic Write Protocol:**
1. QuizBuilder writes command to `temp/{command_id}.json.tmp`
2. QuizBuilder flushes and syncs file to disk
3. QuizBuilder atomically moves file to `inbox/{command_id}.json`
4. QuizRunner detects new file via file watcher (only watches inbox/)
5. QuizRunner reads complete, valid JSON file
6. QuizRunner processes command
7. QuizRunner writes response to `temp/{command_id}.json.tmp`
8. QuizRunner atomically moves to `outbox/{command_id}.json`
9. QuizRunner deletes `inbox/{command_id}.json`
10. QuizBuilder reads response from `outbox/{command_id}.json`
11. QuizBuilder deletes response file after reading

**Critical: Atomic Write Protocol**

**The Problem:**
File watchers (watchdog) may trigger events when a file is being created but not yet fully written. If the receiver tries to read immediately, it will encounter:
- Empty files (0 bytes)
- Partial JSON (truncated, invalid)
- Corrupted data
- Race conditions on Windows vs Linux

**The Solution:**
Always use the "write-to-temp-then-move" pattern:

```python
# Writer (QuizBuilder or QuizRunner)
import json
import os
from pathlib import Path

def atomic_write_command(command_id: str, data: dict, target_dir: Path):
    """Write command file atomically to prevent race conditions"""

    # 1. Write to temp directory (not watched by file watcher)
    temp_file = Path("/tmp/quiz-shared/temp") / f"{command_id}.json.tmp"

    with open(temp_file, 'w') as f:
        json.dump(data, f)
        f.flush()
        os.fsync(f.fileno())  # Force write to disk

    # 2. Atomic move to target directory (watched by file watcher)
    target_file = target_dir / f"{command_id}.json"
    temp_file.rename(target_file)  # Atomic on both POSIX and Windows

    # File watcher only sees the completed file
```

**Why This Works:**
- File watcher only monitors `inbox/` and `outbox/`, NOT `temp/`
- The `rename()` operation is atomic on all major file systems
- By the time the file appears in the watched directory, it's complete
- No partial reads, no corrupted JSON, no race conditions

**Reader Side:**
```python
# Reader (GameRunner or QuizBuilder)
def read_command(command_file: Path) -> dict:
    """Read command file safely"""

    try:
        with open(command_file, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        # This should NEVER happen with atomic writes
        # Log error and skip this file
        logger.error(f"Corrupted command file: {command_file}")
        raise
```

**Benefits:**
- Eliminates race conditions between writer and reader
- Works correctly on Windows, Linux, and macOS
- No partial file reads
- File watcher only triggers on complete files
- Simple to implement and test

---

## IPC Contract Documentation

**CRITICAL:** Both projects must maintain API contract files that document the IPC interface.

### Contract Files Location

**QuizBuilder Pro:**
```
/quizbuilder-pro
└── api-contracts/
    └── game-runner-ipc.md    # Documents commands sent TO GameRunner
```

**QuizRunner Pro:**
```
/quizrunner-pro
└── api-contracts/
    └── quizbuilder-ipc.md    # Documents responses sent TO QuizBuilder
```

### Contract Documentation Requirements

Each contract file MUST include:

1. **Current Version** - Semantic versioning (e.g., v1.2.0)
2. **Change Log** - What changed in each version
3. **Command/Response Schemas** - Complete JSON schemas with types
4. **Error Codes** - All possible error responses
5. **Examples** - Real-world usage examples
6. **Deprecation Notices** - If removing/changing fields

### Contract Evolution Strategy

The IPC contract **WILL change over time** as features are added. Handle this carefully:

**Backward Compatibility Rules:**
- **Adding new fields:** SAFE - old clients ignore them
- **Adding new commands:** SAFE - old clients don't use them
- **Removing fields:** BREAKING - requires version bump
- **Changing field types:** BREAKING - requires version bump
- **Renaming fields:** BREAKING - requires version bump

**Version Negotiation:**
Each command includes a `version` field:
```json
{
  "id": "cmd-uuid-1234",
  "version": "1.0.0",        // Contract version
  "action": "start_game",
  // ...
}
```

If receiver doesn't support the version, respond with error:
```json
{
  "id": "cmd-uuid-1234",
  "status": "error",
  "error_code": "UNSUPPORTED_VERSION",
  "message": "Contract version 2.0.0 not supported. Max supported: 1.5.0"
}
```

### Example Contract File Structure

**api-contracts/game-runner-ipc.md:**
```markdown
# GameRunner IPC Contract

**Version:** 1.0.0
**Last Updated:** 2026-01-17

## Change Log

### v1.0.0 (2026-01-17)
- Initial contract
- Added: start_game, stop_game, list_active commands

---

## Commands

### start_game

**Description:** Initiates a new game session with a quiz.

**Request Schema:**
\```json
{
  "id": "string (uuid)",           // Required: Unique command ID
  "version": "string",              // Required: Contract version (e.g., "1.0.0")
  "action": "start_game",          // Required: Always "start_game"
  "timestamp": "string (ISO8601)", // Required: UTC timestamp
  "quiz_id": "string"              // Required: Quiz identifier
}
\```

**Response Schema (Success):**
\```json
{
  "id": "string (uuid)",           // Same as request ID
  "status": "success",             // Always "success"
  "timestamp": "string (ISO8601)", // UTC timestamp
  "game_id": "string",             // Generated game ID (e.g., "GAME-123456")
  "game_code": "string",           // 6-digit join code (e.g., "ABC123")
  "admin_url": "string",           // URL for admin panel
  "display_url": "string",         // URL for display screen
  "player_url": "string"           // URL for player join
}
\```

**Response Schema (Error):**
\```json
{
  "id": "string (uuid)",           // Same as request ID
  "status": "error",               // Always "error"
  "timestamp": "string (ISO8601)",
  "error_code": "string",          // See Error Codes section
  "message": "string"              // Human-readable error
}
\```

**Error Codes:**
- `QUIZ_NOT_FOUND` - Quiz file doesn't exist in data/quizzes/
- `INVALID_QUIZ_FORMAT` - Quiz JSON is malformed
- `UNSUPPORTED_VERSION` - Contract version not supported
- `SERVER_BUSY` - Max concurrent games reached

**Example:**
\```bash
# Request: /tmp/quiz-shared/inbox/cmd-123.json
{
  "id": "cmd-123",
  "version": "1.0.0",
  "action": "start_game",
  "timestamp": "2026-01-17T22:00:00Z",
  "quiz_id": "quiz-abc123"
}

# Response: /tmp/quiz-shared/outbox/cmd-123.json
{
  "id": "cmd-123",
  "status": "success",
  "timestamp": "2026-01-17T22:00:01Z",
  "game_id": "GAME-789012",
  "game_code": "XYZ789",
  "admin_url": "http://localhost:9000/admin?token=abc123",
  "display_url": "http://localhost:9000/display?game=GAME-789012",
  "player_url": "http://localhost:9000/play"
}
\```

---

## Quiz Data Format

**Location:** `/tmp/quiz-shared/data/quizzes/{quiz_id}.json`

**Schema:**
\```json
{
  "id": "string",
  "title": "string",
  "questions": [
    {
      "id": "string",
      "text": "string",
      "answers": [
        {
          "id": "string",
          "text": "string",
          "correct": boolean
        }
      ]
    }
  ]
}
\```

---

## Deprecation Policy

When deprecating features:
1. Announce in contract file with version number
2. Mark fields as `DEPRECATED` in schema
3. Support deprecated features for at least 2 minor versions
4. Remove only in major version bump
```

### Implementation Requirements

**Phase 0 Deliverable:**
- Create `api-contracts/` directory in both projects
- Write initial contract files (v1.0.0)
- Include in git repository

**When Adding Features:**
1. Update contract file FIRST (design-driven)
2. Bump version appropriately (semver)
3. Document in change log
4. Implement feature
5. Add examples to contract

**Testing:**
- Contract validation tests (schema compliance)
- Version negotiation tests
- Backward compatibility tests (if supporting old versions)

---

## Tech Stack

### Backend
- **Framework:** Python 3.13 + FastAPI
- **WebSockets:** FastAPI WebSocket support
- **Async:** asyncio for concurrent connections
- **File Watching:** watchdog library
- **Game State:** In-memory (Redis optional for scale)
- **Testing:** pytest + pytest-asyncio

### Frontend
- **Framework:** React 18 + TypeScript
- **Build Tool:** Vite
- **Styling:** Tailwind CSS
- **WebSocket Client:** native WebSocket API
- **State Management:** Zustand
- **Animations:** Framer Motion (for celebrations)
- **Testing:** Vitest + React Testing Library

### Infrastructure
- **Ports:** 9000 (backend), 5174 (frontend dev)
- **Shared Disk:** `/tmp/quiz-shared/` (configurable)
- **Logs:** `logs/game_events.jsonl`
- **Results Export:** JSON + CSV

---

## Project Structure

```
/quizrunner-pro
├── README.md
├── start.sh
├── test.sh
│
├── /backend
│   ├── /app
│   │   ├── /models           # Game, Player, Question, Answer
│   │   ├── /services
│   │   │   ├── game_manager.py      # Game lifecycle
│   │   │   ├── lobby_manager.py     # Player join/leave
│   │   │   ├── scoring.py           # Points calculation
│   │   │   └── ipc_watcher.py       # File-based IPC
│   │   ├── /websocket
│   │   │   ├── handlers.py          # WebSocket routes
│   │   │   ├── events.py            # Event types
│   │   │   └── rooms.py             # Room management
│   │   └── main.py
│   └── /tests
│       ├── /unit
│       └── /integration
│
├── /frontend
│   ├── /src
│   │   ├── /views
│   │   │   ├── JoinGame.tsx         # Enter code
│   │   │   ├── Lobby.tsx            # Choose name/emoji
│   │   │   ├── GamePlay.tsx         # Player answering
│   │   │   ├── AdminPanel.tsx       # Host controls
│   │   │   └── Display.tsx          # Big screen view
│   │   ├── /components
│   │   │   ├── QuestionCard.tsx
│   │   │   ├── Leaderboard.tsx
│   │   │   ├── Timer.tsx
│   │   │   ├── AnswerButton.tsx
│   │   │   └── Celebration.tsx
│   │   ├── /hooks
│   │   │   ├── useWebSocket.ts
│   │   │   ├── useGameState.ts
│   │   │   └── useTimer.ts
│   │   ├── /store
│   │   │   ├── gameStore.ts
│   │   │   └── playerStore.ts
│   │   └── App.tsx
│   └── package.json
│
├── /shared                   # Shared IPC directory
│   └── quizrunner/
│
└── /project-management
    ├── README.md
    ├── roadmap.md
    ├── /phases
    ├── /active
    └── /backlog
```

---

## Phase Breakdown

**Strategic Note:** Phases are ordered to validate the IPC "bridge" between QuizBuilder and QuizRunner early. If the file-based integration proves flaky or requires data structure changes, we discover this in Week 3 rather than Week 5, avoiding costly rework of game logic.

### Phase 0: Infrastructure (Week 1)
**Goal:** Project setup + basic WebSocket server + IPC contract

**Tasks:**
- [x] Initialize Python backend with FastAPI
- [x] Initialize React frontend with Vite + TypeScript
- [x] Set up WebSocket connection test
- [x] Configure Tailwind CSS
- [x] Set up pytest + vitest
- [x] **Create `/tmp/quiz-shared` directory structure (hardcoded path)**
- [x] Basic file watcher implementation
- [x] **Create `api-contracts/` directory**
- [x] **Write `api-contracts/quizbuilder-ipc.md` (IPC contract v1.0.0)**

**IPC Contract (CRITICAL):**
Create the contract file BEFORE any integration code:
- Document all command/response schemas
- Include version field in all messages
- Define error codes
- Provide real examples
- Add change log section (for future updates)

**Testing Plan Required:**
Before starting implementation, create `project-management/phases/phase-0-testing-plan.md` with:
- WebSocket echo test scenarios
- File watcher detection tests
- Build and deployment verification tests
- Shared directory creation tests

**Deliverables:**
- WebSocket echo server with ≥95% test coverage
- **IPC contract file (v1.0.0) committed to git**
- **Shared directory structure at `/tmp/quiz-shared`**

**Testing:** 15+ tests covering WebSocket connection, echo functionality, and file system setup

---

### Phase 1: Lobby System (Week 2)
**Goal:** Players can join and wait in lobby

**Backend:**
- Game code generation (6-digit alphanumeric)
- Player join with name validation
- Emoji selection (20 preset options)
- Lobby state management
- WebSocket room per game

**Frontend:**
- Join game page (code entry)
- Lobby page (player list, emoji grid)
- Real-time player updates
- Waiting animation

**WebSocket Events:**
```typescript
// Client → Server
{ type: "join_game", code: "ABC123", name: "Alice", emoji: "🚀" }
{ type: "leave_game", player_id: "p123" }

// Server → Clients
{ type: "player_joined", player: {...} }
{ type: "player_left", player_id: "p123" }
{ type: "lobby_update", players: [...] }
```

**Testing Plan Required:**
Create `project-management/phases/phase-1-testing-plan.md` with detailed scenarios for:
- Game code generation and collision testing
- Player join validation (name, emoji)
- Lobby state synchronization
- WebSocket event ordering

**Tests:** 30+ tests, 95% coverage minimum

**Deliverables:**
- Fully functional lobby system
- Comprehensive test suite
- Test coverage report
- Phase 1 testing plan document

---

### Phase 2: File-Based IPC (Week 3)
**Goal:** Integration with QuizBuilder Pro (Bridge validation BEFORE complex game logic)

**Rationale:** Build the IPC "bridge" early to validate file-based communication works reliably. If this proves flaky or requires data structure changes, we discover it now rather than after building complex game flow logic in later phases.

**Backend:**
- File watcher service (watchdog) with atomic write support
- Command processor (start, stop, list) using inbox/outbox pattern
- Response writer with atomic write protocol
- Quiz import from JSON (validate format)
- Basic game lifecycle (create game, assign code, end game)
- Results export after game

**Frontend:**
- Minimal test UI for triggering commands (can be simple HTML form)
- Or use QuizBuilder Pro directly if ready

**QuizBuilder Integration Commands:**
```json
// start_game command (inbox/{command_id}.json)
{
  "id": "cmd-uuid-1234",
  "action": "start_game",
  "timestamp": "2026-01-17T22:00:00Z",
  "quiz_id": "quiz-abc123"
}

// Response (outbox/{command_id}.json)
{
  "id": "cmd-uuid-1234",
  "status": "success",
  "timestamp": "2026-01-17T22:00:01Z",
  "game_id": "GAME-123456",
  "game_code": "456789"
}
```

**Testing Plan Required:**
Create `project-management/phases/phase-2-testing-plan.md` with detailed scenarios for:
- File watcher reliability with atomic writes (edge cases, errors)
- Command/response cycle timing
- Quiz import validation (various formats, missing fields)
- Results export format verification
- Concurrent command handling
- Atomic write race condition prevention
- Orphaned .tmp file cleanup

**Tests:** 50+ tests, 95% coverage minimum

**Deliverables:**
- File-based IPC system fully operational
- Atomic write protocol implemented and tested
- QuizBuilder integration working end-to-end (basic game creation)
- Phase 2 testing plan document
- Validated data structures (can proceed with game logic confidently)

---

### Phase 3: Game Flow (Week 4)
**Goal:** Admin can start game and advance questions (using validated IPC from Phase 2)

**Backend:**
- Game state machine (lobby → playing → results → ended)
- Question advancement
- Timer management (server-authoritative)
- Admin authentication via token
- Load quiz from shared directory (format already validated in Phase 2)

**Frontend:**
- Admin panel (start game, next question, end game)
- Display view (big screen)
- Question display with countdown
- Answer submission (player view)

**WebSocket Events:**
```typescript
// Admin → Server
{ type: "start_game", admin_token: "..." }
{ type: "next_question" }
{ type: "end_game" }

// Server → All Clients
{ type: "game_started" }
{ type: "question_shown", question: {...}, timer: 20 }
{ type: "time_tick", remaining: 15 }
{ type: "time_expired" }
{ type: "game_ended" }

// Player → Server
{ type: "submit_answer", answer_id: "a1", timestamp: 1234567890 }
```

**Testing Plan Required:**
Create `project-management/phases/phase-3-testing-plan.md` with detailed scenarios for:
- State machine transitions (all valid and invalid paths)
- Timer accuracy and synchronization
- Quiz loading from file system (using Phase 2's validated format)
- Admin authentication and authorization

**Tests:** 65+ tests, 95% coverage minimum

**Deliverables:**
- Complete game flow implementation
- State machine with full test coverage
- Admin panel with all controls tested
- Phase 3 testing plan document

---

### Phase 4: Scoring & Leaderboard (Week 5)
**Goal:** Real-time scoring with leaderboard

**Scoring Algorithm:**
- Base points: 1000 per correct answer
- Speed bonus: (time_remaining / total_time) * 500
- Streak bonus: +50 per consecutive correct (max 500)
- Wrong answer: 0 points (no penalty)

**Backend:**
- Score calculation engine
- Leaderboard computation
- Answer validation (timestamp verification)
- Cheat prevention (duplicate submission, late submission)

**Frontend:**
- Instant feedback on answer submission
- Leaderboard animation
- Player rank badge
- Top 3 podium screen

**WebSocket Events:**
```typescript
// Server → Player
{ type: "answer_result", correct: true, points: 1350, rank: 3 }

// Server → All
{ type: "answers_closed" }
{ type: "show_correct", correct_answer_id: "a2" }
{ type: "leaderboard_update", players: [...] }
```

**Testing Plan Required:**
Create `project-management/phases/phase-3-testing-plan.md` with detailed scenarios for:
- Scoring algorithm with all edge cases (boundaries, overflow)
- Speed bonus calculation accuracy
- Streak bonus edge cases
- Leaderboard sorting and tie-breaking
- Anti-cheat validation

**Tests:** 70+ tests, 96% coverage minimum

**Deliverables:**
- Scoring system with verified accuracy
- Leaderboard with animations
- Anti-cheat system tested thoroughly
- Phase 3 testing plan document

---

### Phase 5: Polish & UX (Week 6)
**Goal:** Fun, engaging, production-ready

**Features:**
- Celebration animations (confetti, fireworks)
- Sound effects (optional, toggleable)
- Answer distribution chart (display view)
- Mobile-responsive design
- Error recovery (reconnection logic)
- Spectator mode (view-only join)
- Game replay (admin can review results)

**UX Enhancements:**
- Loading states
- Error messages
- Connection status indicator
- Emoji reactions between questions
- Player avatars
- Dark mode support

**Performance:**
- Handle 100+ concurrent players per game
- <50ms WebSocket latency
- Smooth animations (60 FPS)

**Testing Plan Required:**
Create `project-management/phases/phase-5-testing-plan.md` with detailed scenarios for:
- Animation performance (60 FPS target)
- Reconnection logic under various failure scenarios
- Mobile responsiveness across devices
- Error message clarity and UX
- Load testing with 100+ players

**Tests:** 100+ tests, 95% coverage minimum

**Deliverables:**
- Polished, production-ready application
- E2E test suite for critical paths
- Performance benchmarks met and documented
- Phase 5 testing plan document

---

## WebSocket API Specification

### Connection Endpoints

**Player Connection:**
```
ws://localhost:9000/ws/player
```

**Admin Connection:**
```
ws://localhost:9000/ws/admin?token={admin_token}
```

**Display Connection:**
```
ws://localhost:9000/ws/display?game={game_id}
```

### Event Types

#### Client Events
```typescript
// Join game (player)
{
  type: "join_game",
  code: string,        // 6-digit code
  name: string,        // 2-20 chars
  emoji: string        // Unicode emoji
}

// Submit answer (player)
{
  type: "submit_answer",
  answer_id: string,
  timestamp: number    // Client timestamp for verification
}

// Admin commands
{
  type: "start_game" | "next_question" | "end_game" | "kick_player",
  player_id?: string   // for kick_player
}
```

#### Server Events
```typescript
// Connection acknowledgment
{
  type: "connected",
  player_id: string,
  game_id: string
}

// Lobby updates
{
  type: "lobby_update",
  players: Player[],
  game_code: string
}

// Game state
{
  type: "game_started" | "game_ended",
  quiz_title?: string
}

// Question display
{
  type: "question_shown",
  question: {
    id: string,
    text: string,
    answers: Answer[],
    timer_seconds: number
  },
  question_number: number,
  total_questions: number
}

// Timer tick (every second)
{
  type: "time_tick",
  remaining_seconds: number
}

// Answer feedback (to player who answered)
{
  type: "answer_result",
  correct: boolean,
  points: number,
  total_score: number,
  rank: number
}

// Show correct answer (to all)
{
  type: "show_correct",
  correct_answer_id: string
}

// Leaderboard
{
  type: "leaderboard_update",
  players: LeaderboardPlayer[]
}

// Errors
{
  type: "error",
  code: string,        // "invalid_code", "game_full", etc.
  message: string
}
```

---

## Testing Strategy & Requirements

**CRITICAL:** Testing is not optional. This project follows test-driven development principles and requires ≥95% code coverage before any phase is considered complete.

### Testing Philosophy

1. **Test-First Development:** Write tests before implementation
2. **Testability by Design:** All components must be designed for testability
3. **Comprehensive Coverage:** Unit, integration, E2E, and load tests required
4. **Automated CI:** All tests run automatically on every commit
5. **No Regressions:** Existing tests must always pass

### Phase-Specific Testing Plans

**IMPORTANT:** This section provides high-level testing requirements. When planning each individual phase in detail, a comprehensive phase-specific testing plan MUST be created that includes:
- Exact test scenarios with input/output examples
- Edge cases and error conditions
- Mock data and fixtures
- Performance benchmarks
- Test execution order and dependencies
- Specific assertions and validation criteria

**Example:** Before implementing Phase 1 (Lobby System), create `PHASE_1_TESTING_PLAN.md` with detailed scenarios like:
```
Test: Player joins lobby with valid code
Given: Active game with code "ABC123"
When: Player submits name "Alice" and emoji "🚀"
Then: Player appears in lobby list within 100ms
And: Other players receive "player_joined" event
And: Player receives "lobby_update" with all current players
```

### Backend Testing Requirements

#### Unit Tests (Target: 95% coverage minimum)

**Core Business Logic:**
- Game code generation (uniqueness, format, collision handling)
- Scoring algorithm with all edge cases (speed bonus, streak, boundaries)
- Timer accuracy (countdown, expiration, time zone handling)
- State machine transitions (all valid paths, invalid transition rejection)
- Player name validation (length, characters, sanitization)
- Emoji validation (whitelist enforcement, Unicode handling)

**File System Operations:**
- Command file parsing (valid JSON, malformed JSON, missing fields)
- **Atomic write operations (temp → rename pattern, fsync verification)**
- Response file writing (atomic operations, error handling)
- Directory watching (new files, modified files, deleted files)
- **File watcher race condition prevention (verify no partial reads)**
- Cleanup operations (stale files, error recovery, orphaned .tmp files)
- **Cross-platform behavior (Windows, Linux, macOS file system differences)**

**WebSocket Message Handling:**
- Event serialization/deserialization
- Message validation (required fields, type checking)
- Error message formatting
- Broadcast logic (room filtering, connection state)

**Testability Requirements:**
- All business logic isolated from I/O (pure functions where possible)
- Dependency injection for file system and WebSocket operations
- Mock-friendly interfaces for external dependencies
- Deterministic behavior (no hidden randomness in tests)

#### Integration Tests (Target: Key workflows covered)

**Multi-Component Workflows:**
- WebSocket connection → authentication → room join → message exchange
- Complete game flow: lobby → start → questions → scoring → leaderboard → end
- Admin controls: start game, advance question, kick player, end game
- **File-based IPC with atomic writes: temp write → rename → detect → read → verify complete**
- **Atomic write verification: ensure file watcher never sees partial files**
- Results export: game end → aggregate data → atomic write → verify format

**Error Recovery:**
- Player disconnects mid-game (reconnection, state recovery)
- Admin disconnects (game continuation, admin takeover)
- File system errors (permission denied, disk full, network share offline)
- **Atomic write failures (disk full during write, interrupted rename operation)**
- Invalid commands (malformed JSON, missing quiz, wrong game state)
- **Orphaned .tmp files (cleanup after crashes or errors)**

**Concurrent Operations:**
- Multiple players joining simultaneously
- Simultaneous answer submissions
- Admin advancing question while players answering
- Multiple games running in parallel
- **Rapid file writes (stress test atomic write protocol)**
- **Concurrent command submissions (verify no file corruption)**

#### Load Tests (Target: Performance benchmarks met)

**Scalability Testing:**
- 100 concurrent player connections (measure: connection time, memory usage)
- 10 simultaneous games (measure: CPU usage, message latency)
- Message broadcast to 100 players (measure: time to last player < 100ms)
- Rapid answer submissions (100 players answering within 1 second)

**Performance Profiling:**
- WebSocket message round-trip latency (target: <50ms p95)
- Score calculation time (target: <10ms for 100 players)
- Leaderboard computation (target: <50ms for 100 players)
- File system operation latency (target: <100ms for command processing)

**Stress Testing:**
- Sustained load (1 hour with continuous activity)
- Connection churn (players joining/leaving rapidly)
- Memory leak detection (monitor over extended periods)
- File system stress (rapid command/response cycles)

### Frontend Testing Requirements

**Testing Philosophy for Frontend:**
- **No hard coverage % requirement** - 95% coverage on React components provides diminishing returns and high maintenance costs
- **Focus on Integration Tests** - Test hooks, stores, and user flows, not Tailwind classes
- **Skip brittle UI tests** - Don't unit test whether "a div turned green"
- **Test behavior, not implementation** - Verify state transitions, not CSS classes

#### Unit Tests (Target: Critical logic only, no % requirement)

**Business Logic (Test these):**
- Timer countdown logic (accurate decrements, zero handling)
- Score calculation functions (pure functions, easy to test)
- Game code validation (format, length, case handling)
- Data formatting utilities (thousands separators, time formatting)

**State Management (Test these):**
- **useGameState hook** - State transitions (lobby → playing → ended)
- **useWebSocket hook** - Connection lifecycle, message handling
- **Store mutations** - Verify state updates correctly
- **Store selectors** - Return correct derived values

**Component Testing (Minimal, focus on critical components):**
- Critical components that contain logic (e.g., Timer component)
- Error boundary components
- Form validation components

**Skip These (Diminishing returns):**
- Pure presentational components (Button, Card, Badge)
- Tailwind utility classes and styling
- Animation timing and CSS transitions
- Layout components with no logic

**Testability Requirements:**
- Separate business logic from presentation (hooks pattern)
- Components accept data via props (no hidden dependencies)
- Callbacks for all user actions (testable behavior)
- Mock-friendly WebSocket connections

#### Integration Tests (Target: User flows covered)

**User Flow Testing:**
- Join game flow: enter code → lobby → see other players → ready state
- Gameplay flow: question appears → timer counts down → submit answer → see result → leaderboard
- Admin flow: login → start game → advance questions → end game → view results
- Display flow: show game code → show questions → show answers → show leaderboard

**WebSocket Integration:**
- Connect to WebSocket server (mock server in tests)
- Send/receive messages with correct formats
- Handle connection errors gracefully
- Reconnection logic works correctly

**Error Scenarios:**
- Invalid game code entered
- Connection lost mid-game
- Server error responses
- Timeout scenarios

#### E2E Tests (Target: Critical paths validated)

**End-to-End Scenarios (Playwright/Cypress):**
- Complete game with 2+ players (real browser instances)
- Admin controls a live game
- Player disconnects and reconnects
- Mobile device compatibility
- Different screen sizes and orientations

**Real-Time Synchronization:**
- Multiple browser windows stay in sync
- Leaderboard updates appear in all clients
- Timer shows same countdown in all clients
- Question transitions happen simultaneously

### Test Data & Fixtures

**Required Test Data:**
- Sample quiz files (various sizes: 5, 10, 20 questions)
- Invalid quiz files (missing fields, wrong format)
- Player profiles (various name lengths, all emojis)
- Game states (lobby, playing, ended)
- Command/response examples (success, error)
- **Atomic write test scenarios (partial .tmp files, interrupted renames)**
- **Orphaned temp files (for cleanup testing)**

**Mock Services:**
- Mock WebSocket server (configurable latency, error injection)
- **Mock file system with atomic write simulation (can inject failures at any step)**
  - Simulate disk full during write
  - Simulate permission errors during rename
  - Simulate interrupted operations
  - Verify fsync calls
- Mock timer (controllable for testing time-sensitive logic)
- **Mock file watcher (can inject false triggers, verify filtering of .tmp files)**

### Automated Testing Pipeline

**Pre-Commit Hooks:**
- Run unit tests (must pass)
- Run linters (must pass)
- Check code coverage (must meet threshold)

**CI/CD Pipeline (Future):**
- Run all tests on every push
- Run E2E tests on pull requests
- Performance tests on main branch
- Coverage reports generated and tracked

### Testing Anti-Patterns to Avoid

**DO NOT:**
- Skip tests because "it's just a small change"
- Write tests after implementation (test-first always)
- Test implementation details instead of behavior
- Use real file system in unit tests
- Use real WebSocket connections in unit tests
- Ignore flaky tests (fix or delete them)
- Have tests depend on execution order
- Hard-code timing assumptions (use deterministic mocks)

**DO:**
- Write tests first (TDD)
- Test behavior and outcomes
- Use mocks and stubs appropriately
- Make tests fast (<1s for unit tests)
- Make tests deterministic (same input = same output always)
- Keep tests simple and readable
- Test edge cases and error paths
- Maintain tests as carefully as production code

### Phase-by-Phase Testing Deliverables

Each phase MUST deliver:

1. **Detailed Testing Plan Document:**
   - `project-management/phases/phase-N-testing-plan.md`
   - Specific test scenarios with examples
   - Success criteria and acceptance tests

2. **Test Suite:**
   - Unit tests for all new code
   - Integration tests for workflows
   - Coverage report showing ≥95%

3. **Test Documentation:**
   - How to run tests
   - How to add new tests
   - Mock data and fixtures location

4. **Test Results:**
   - All tests passing
   - Performance benchmarks met
   - No regressions in existing tests

### Testing Checklist for Phase Completion

Before marking any phase as complete:

- [ ] Detailed testing plan document created and approved
- [ ] All unit tests written and passing (≥95% coverage)
- [ ] All integration tests written and passing
- [ ] Load/performance tests written and benchmarks met
- [ ] E2E tests written (if applicable to phase)
- [ ] Test documentation updated
- [ ] No flaky tests in suite
- [ ] All tests run in under 5 minutes
- [ ] Code review includes test review
- [ ] Test failures have clear, actionable error messages

---

## Development Principles

1. **Real-Time First** - WebSocket is the only communication method (no REST fallback)
2. **Server Authority** - All game logic runs on server (anti-cheat)
3. **Fault Tolerant** - Handle disconnects gracefully
4. **Test Coverage** - Maintain ≥95% coverage at all times
5. **Type Safety** - Strict TypeScript + Python typing
6. **Performance** - Sub-50ms WebSocket latency
7. **Fun & Engaging** - Prioritize user delight over feature bloat

---

## Success Metrics

### Phase 1-3
- ✅ 70+ tests passing (95% coverage)
- ✅ WebSocket echo <10ms
- ✅ Game code collision rate <0.001%
- ✅ State machine has no invalid transitions

### Phase 4-5
- ✅ 100+ concurrent players per game
- ✅ File IPC processes commands <100ms
- ✅ Zero message loss during network hiccups
- ✅ Mobile-responsive on all major devices

---

## Deployment Considerations

### Development
```bash
# Terminal 1: QuizBuilder Pro
cd /path/to/quizbuilder-pro
./start.sh

# Terminal 2: QuizRunner Pro
cd /path/to/quizrunner-pro
./start.sh
```

### Production (Future)
- NGINX reverse proxy for both apps
- SSL/TLS for secure WebSockets (wss://)
- Redis for multi-server game state (horizontal scaling)
- Monitoring (Grafana + Prometheus)
- Rate limiting per IP
- Abuse detection (spam, bot detection)

---

## Security Considerations

1. **Admin Authentication:**
   - Admin token generated by QuizBuilder
   - Token expires after game ends
   - Token validated on every admin command

2. **Anti-Cheat:**
   - Server-authoritative timer
   - Timestamp validation (no future timestamps)
   - Duplicate submission prevention
   - Late submission rejection (after timer expires)

3. **DoS Prevention:**
   - Rate limiting on join attempts
   - Max players per game (default: 100)
   - Max active games per instance (default: 50)
   - Connection timeout (idle > 5 minutes)

4. **Input Validation:**
   - Name sanitization (no XSS)
   - Emoji whitelist (Unicode validation)
   - Game code format validation
   - Message size limits

---

## Future Enhancements (v2.0+)

### Advanced Features
- **Power-ups:** Freeze time, 50/50, double points
- **Team Mode:** Players compete in teams
- **Question Types:** Multiple choice, true/false, type-in answers
- **Media Support:** Images, videos in questions
- **Custom Themes:** Branding, color schemes
- **Tournaments:** Multi-round brackets

### Analytics
- **Game Reports:** Detailed performance metrics
- **Question Analytics:** Which questions are hardest?
- **Player Insights:** Answer patterns, speed trends
- **Export to QuizBuilder:** Improve quiz based on game data

### Integrations
- **Live Streaming:** OBS overlay integration
- **Discord Bot:** Game updates in Discord
- **Leaderboard Persistence:** Track player stats across games

---

## Resources

### Libraries
- **Backend:**
  - `fastapi[all]` - Web framework + WebSockets
  - `watchdog` - File system monitoring
  - `pytest-asyncio` - Async testing
  - `python-multipart` - Form data parsing

- **Frontend:**
  - `framer-motion` - Animations
  - `zustand` - State management
  - `clsx` - Conditional CSS classes
  - `@vitejs/plugin-react` - Vite React plugin

### Documentation
- FastAPI WebSockets: https://fastapi.tiangolo.com/advanced/websockets/
- Watchdog: https://python-watchdog.readthedocs.io/
- WebSocket API: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket

---

## Timeline

- **Week 1:** Phase 0 (Infrastructure)
- **Week 2:** Phase 1 (Lobby)
- **Week 3:** Phase 2 (IPC Integration) ← Validate bridge EARLY
- **Week 4:** Phase 3 (Game Flow) ← Build on validated IPC
- **Week 5:** Phase 4 (Scoring)
- **Week 6:** Phase 5 (Polish)

**Total:** 6 weeks to MVP (v1.0.0)

**Strategic Rationale:** IPC moved to Week 3 to validate file-based communication and data structures before building complex game logic. This prevents costly rework if the integration proves problematic.

---

## License

MIT (same as QuizBuilder Pro)

---

**Status:** Design Complete - Ready for Phase 0 implementation pending approval ✅
