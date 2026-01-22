# Backlog: Game Runner Integration

**Priority:** Medium
**Effort:** Large (~2-3 weeks)
**Phase:** Future (Phase 6+)
**Related Project:** QuizRunner Pro

---

## Overview

Integrate QuizBuilder Pro with QuizRunner Pro to enable live, interactive quiz games. Users can start games directly from the quiz editor, monitor active games, and import results back into QuizBuilder for analytics.

---

## User Story

**As a quiz creator**, I want to:
1. Start a live game from any quiz with one click
2. See the game code and admin/display links immediately
3. Monitor active games (player count, current question)
4. Stop games manually if needed
5. Import game results to analyze question performance
6. View player statistics and answer patterns

**So that** I can run engaging, interactive quiz sessions and improve my quizzes based on real player data.

---

## Implementation Tasks

### 0. IPC Contract Documentation (PREREQUISITE)

**CRITICAL:** Before implementing any IPC code, create the contract file that defines the interface.

#### Create Contract File
**File:** `api-contracts/game-runner-ipc.md`

**Contents:**
- Contract version (start at v1.0.0)
- Change log
- Complete command schemas (start_game, stop_game, list_active)
- Response schemas (success and error)
- Error codes with descriptions
- Quiz data format specification
- Real examples for each command

**Why This Matters:**
- The contract **WILL evolve** as features are added
- Both projects reference the same contract for consistency
- Contract-first design prevents integration mismatches
- Version negotiation allows gradual upgrades

**Shared Directory:**
- **Hardcoded path:** `/tmp/quiz-shared`
- Both projects MUST use this exact path
- No environment variable override (simplicity)

**Contract Versioning:**
All commands include a `version` field:
```json
{
  "id": "cmd-uuid-1234",
  "version": "1.0.0",
  "action": "start_game",
  // ...
}
```

If GameRunner doesn't support the version, it responds with:
```json
{
  "id": "cmd-uuid-1234",
  "status": "error",
  "error_code": "UNSUPPORTED_VERSION",
  "message": "Contract version 2.0.0 not supported. Max supported: 1.5.0"
}
```

**Backward Compatibility Guidelines:**
- Adding new fields: SAFE (old clients ignore)
- Adding new commands: SAFE (old clients don't use)
- Removing fields: BREAKING (major version bump required)
- Changing field types: BREAKING (major version bump required)

**Implementation Steps:**
1. Create `api-contracts/` directory
2. Write `api-contracts/game-runner-ipc.md` with initial v1.0.0 schema
3. Commit to git (contract is source of truth)
4. Implement IPC service based on contract
5. Add contract validation tests

**Contract Updates (Future):**
When adding features:
1. Update contract file FIRST (design-driven)
2. Bump version appropriately (semver)
3. Document in change log
4. Implement changes in both projects
5. Test version negotiation

**Example Contract Section:**
```markdown
### start_game

**Version:** 1.0.0

**Request Schema:**
{
  "id": "string (uuid)",
  "version": "string",
  "action": "start_game",
  "timestamp": "string (ISO8601)",
  "quiz_id": "string"
}

**Response Schema (Success):**
{
  "id": "string (uuid)",
  "status": "success",
  "timestamp": "string (ISO8601)",
  "game_id": "string",
  "game_code": "string",
  "admin_url": "string",
  "display_url": "string",
  "player_url": "string"
}

**Error Codes:**
- QUIZ_NOT_FOUND
- INVALID_QUIZ_FORMAT
- UNSUPPORTED_VERSION
- SERVER_BUSY
```

---

### Backend Changes

#### 1. File-Based IPC Service
**File:** `backend/app/services/ipc.py`

```python
class GameRunnerIPC:
    """File-based communication with QuizRunner Pro using atomic write protocol"""

    def __init__(self, shared_dir: str = "/tmp/quiz-shared"):
        self.shared_dir = Path(shared_dir)
        self.temp_dir = self.shared_dir / "temp"
        self.inbox_dir = self.shared_dir / "inbox"
        self.outbox_dir = self.shared_dir / "outbox"
        self.quizzes_dir = self.shared_dir / "data" / "quizzes"
        self.results_dir = self.shared_dir / "data" / "results"

    async def start_game(self, quiz_id: str, admin_id: str) -> GameStartResponse:
        """Export quiz and send start_game command"""

    async def stop_game(self, game_id: str) -> bool:
        """Send stop_game command"""

    async def list_active_games(self) -> List[ActiveGame]:
        """Query active games from GameRunner"""

    async def import_results(self, game_id: str) -> GameResults:
        """Import game results for analytics"""

    def _export_quiz(self, quiz_id: str) -> str:
        """Export quiz to shared directory"""

    def _atomic_write(self, target_dir: Path, filename: str, data: dict):
        """
        Write file atomically using temp-then-rename pattern.

        Critical: Prevents race conditions where file watcher sees partial files.

        Steps:
        1. Write to temp/{filename}.tmp
        2. Flush and fsync to disk
        3. Atomically rename to target_dir/{filename}

        The file watcher only monitors target directories (inbox/outbox),
        not temp/, so it only sees complete files.
        """
        import json
        import os

        # Write to temp directory (not watched)
        temp_file = self.temp_dir / f"{filename}.tmp"
        with open(temp_file, 'w') as f:
            json.dump(data, f)
            f.flush()
            os.fsync(f.fileno())  # Force write to disk

        # Atomic move to target (watched directory)
        target_file = target_dir / filename
        temp_file.rename(target_file)

    def _write_command(self, command: dict) -> str:
        """Write command file atomically and return command_id"""
        command_id = str(uuid.uuid4())
        self._atomic_write(
            self.inbox_dir,
            f"{command_id}.json",
            command
        )
        return command_id

    async def _wait_for_response(self, command_id: str, timeout: int = 10) -> dict:
        """Poll for response file in outbox"""
```

**Tests:**
- Export quiz to correct format
- **Atomic write operations (verify temp → rename pattern)**
- **File watcher race condition prevention (no partial reads)**
- **Cross-platform atomic write behavior (Windows, Linux, macOS)**
- Command file creation
- Response parsing
- Timeout handling
- Concurrent command handling
- **Orphaned .tmp file cleanup**
- **Disk full during write (error handling)**
- **Permission errors during rename (error handling)**

---

#### 2. Game Management API
**File:** `backend/app/api/games.py`

**New Endpoints:**

```python
@router.post("/api/quizzes/{quiz_id}/start-game")
async def start_game(quiz_id: str, admin_id: str) -> GameStartResponse:
    """
    Start a live game with this quiz

    Returns:
        {
            "game_id": "GAME-123456",
            "game_code": "ABC123",
            "admin_url": "http://localhost:9000/admin?token=...",
            "display_url": "http://localhost:9000/display?game=...",
            "player_url": "http://localhost:9000/play"
        }
    """

@router.post("/api/games/{game_id}/stop")
async def stop_game(game_id: str) -> StopGameResponse:
    """Stop an active game"""

@router.get("/api/games/active")
async def list_active_games() -> List[ActiveGame]:
    """
    List all active games

    Returns:
        [
            {
                "game_id": "GAME-123456",
                "quiz_id": "quiz-abc123",
                "quiz_title": "Python Basics",
                "game_code": "ABC123",
                "player_count": 15,
                "current_question": 3,
                "total_questions": 10,
                "started_at": "2026-01-17T22:00:00Z"
            }
        ]
    """

@router.post("/api/games/{game_id}/import-results")
async def import_results(game_id: str) -> GameResults:
    """
    Import game results for analysis

    Returns:
        {
            "game_id": "GAME-123456",
            "quiz_id": "quiz-abc123",
            "player_count": 15,
            "started_at": "...",
            "ended_at": "...",
            "players": [...],
            "question_analytics": [
                {
                    "question_id": "q1",
                    "question_text": "What is Python?",
                    "correct_rate": 0.87,
                    "average_time_ms": 5200,
                    "answer_distribution": {
                        "a1": 13,
                        "a2": 2,
                        "a3": 0,
                        "a4": 0
                    }
                }
            ]
        }
    """

@router.get("/api/quizzes/{quiz_id}/game-history")
async def get_game_history(quiz_id: str) -> List[GameSummary]:
    """Get all past games for this quiz"""
```

**Tests:**
- Start game with valid quiz
- Start game with non-existent quiz
- Stop active game
- Stop already-stopped game
- List empty games
- List multiple active games
- Import results successfully
- Import non-existent game
- Concurrent game starts

---

#### 3. Game Results Storage
**File:** `backend/app/models/game.py`

```python
class GameResults(BaseModel):
    """Results imported from GameRunner"""
    game_id: str
    quiz_id: str
    started_at: datetime
    ended_at: datetime
    player_count: int
    players: List[PlayerResult]
    question_analytics: List[QuestionAnalytics]

class QuestionAnalytics(BaseModel):
    """Per-question performance data"""
    question_id: str
    question_text: str
    correct_rate: float        # 0.0 - 1.0
    average_time_ms: int
    answer_distribution: dict[str, int]  # answer_id -> count

class PlayerResult(BaseModel):
    """Individual player performance"""
    player_id: str
    name: str
    emoji: str
    total_score: int
    rank: int
    answers: List[PlayerAnswer]
```

**Storage:**
- Store game results in-memory (ephemeral for MVP)
- Link to quiz_id for history lookup
- Phase 6+ can add SQLite persistence

---

### Frontend Changes

#### 1. Game Control Panel
**File:** `frontend/src/components/GameControl.tsx`

**UI Components:**

```tsx
// Shows active game status
<GameControlPanel quiz={quiz}>
  {!activeGame ? (
    <button onClick={handleStartGame}>
      🎮 Start Live Game
    </button>
  ) : (
    <ActiveGameStatus
      game={activeGame}
      onStop={handleStopGame}
      onOpenAdmin={() => window.open(activeGame.admin_url)}
      onOpenDisplay={() => window.open(activeGame.display_url)}
    />
  )}
</GameControlPanel>

// Active game widget
<ActiveGameStatus game={game}>
  <div>
    <h3>Game Code: {game.game_code}</h3>
    <p>{game.player_count} players joined</p>
    <p>Question {game.current_question} / {game.total_questions}</p>

    <button onClick={onOpenAdmin}>Open Admin Panel</button>
    <button onClick={onOpenDisplay}>Open Display</button>
    <button onClick={onStop}>Stop Game</button>

    <QRCode value={game.player_url} />
  </div>
</ActiveGameStatus>
```

**Features:**
- One-click game start
- Real-time player count (polling every 2s)
- QR code for easy mobile join
- Links to admin and display views
- Stop game button with confirmation

---

#### 2. Game History View
**File:** `frontend/src/components/GameHistory.tsx`

```tsx
<GameHistoryPanel quiz={quiz}>
  <h2>Past Games</h2>

  {games.map(game => (
    <GameCard key={game.game_id} game={game}>
      <div>
        <p>{game.player_count} players</p>
        <p>{formatDate(game.ended_at)}</p>
        <button onClick={() => viewResults(game.game_id)}>
          View Results
        </button>
      </div>
    </GameCard>
  ))}
</GameHistoryPanel>
```

---

#### 3. Results Analytics View
**File:** `frontend/src/components/GameAnalytics.tsx`

```tsx
<GameAnalyticsView results={results}>
  <h2>Game Results: {results.game_id}</h2>

  <SummaryStats>
    <Stat label="Players" value={results.player_count} />
    <Stat label="Duration" value={formatDuration(results.ended_at - results.started_at)} />
    <Stat label="Avg Score" value={calculateAvgScore(results.players)} />
  </SummaryStats>

  <h3>Question Performance</h3>
  {results.question_analytics.map(q => (
    <QuestionCard key={q.question_id}>
      <p>{q.question_text}</p>
      <ProgressBar
        label="Correct Rate"
        value={q.correct_rate * 100}
        color={getColor(q.correct_rate)}
      />
      <p>Avg Time: {q.average_time_ms / 1000}s</p>

      <AnswerDistributionChart data={q.answer_distribution} />
    </QuestionCard>
  ))}

  <h3>Top Players</h3>
  <Leaderboard players={results.players.slice(0, 10)} />

  <button onClick={exportCSV}>Export CSV</button>
</GameAnalyticsView>
```

**Insights:**
- Which questions are too hard/easy?
- Which answers are distractors?
- How long do players take?
- Score distribution

---

#### 4. Quiz Editor Integration
**File:** `frontend/src/components/QuizEditor.tsx`

Add game control to editor toolbar:

```tsx
<EditorToolbar>
  {/* Existing buttons */}
  <button onClick={saveQuiz}>Save</button>
  <button onClick={exportJSON}>Export</button>

  {/* NEW: Game control */}
  <GameControlButton
    quiz={quiz}
    onGameStarted={(game) => toast.success(`Game ${game.game_code} started!`)}
  />
</EditorToolbar>
```

---

### Configuration

#### Shared Directory Path (HARDCODED)

**IMPORTANT:** The shared directory path is **hardcoded** to `/tmp/quiz-shared` in both projects.

**Rationale:**
- Simplicity over flexibility
- Both projects must agree on the location
- No environment variable confusion
- Easy to document and debug

**Implementation:**
```python
# backend/app/services/ipc.py
SHARED_DIR = "/tmp/quiz-shared"  # Hardcoded - DO NOT make configurable

class GameRunnerIPC:
    def __init__(self):
        self.shared_dir = Path(SHARED_DIR)
        self.temp_dir = self.shared_dir / "temp"
        self.inbox_dir = self.shared_dir / "inbox"
        self.outbox_dir = self.shared_dir / "outbox"
        # ...
```

**Directory Setup:**
Both projects should create the directory structure on startup if it doesn't exist:
```python
def ensure_shared_dir():
    """Create shared directory structure if it doesn't exist"""
    dirs = [
        Path("/tmp/quiz-shared/temp"),
        Path("/tmp/quiz-shared/inbox"),
        Path("/tmp/quiz-shared/outbox"),
        Path("/tmp/quiz-shared/data/quizzes"),
        Path("/tmp/quiz-shared/data/results"),
    ]
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
```

#### Other Configuration (Environment Variables)

```bash
# .env (QuizBuilder Pro)
GAME_RUNNER_ENABLED=true              # Enable/disable GameRunner integration
GAME_RUNNER_POLL_INTERVAL=2000        # ms - How often to check for responses
GAME_RUNNER_COMMAND_TIMEOUT=10        # seconds - Max wait for response
```

#### Settings Class
```python
# backend/app/config.py
class Settings(BaseSettings):
    # Shared dir is HARDCODED in ipc.py, not here
    game_runner_enabled: bool = True
    game_runner_poll_interval: int = 2000
    game_runner_command_timeout: int = 10
```

---

## User Experience

### Starting a Game

1. User edits quiz in QuizBuilder
2. Clicks "🎮 Start Live Game" in toolbar
3. QuizBuilder exports quiz and sends command to GameRunner
4. Game code appears (e.g., "ABC123")
5. Links for admin panel and display appear
6. User shares game code with players
7. User opens admin panel to control game
8. User projects display view on big screen

### During Game

1. QuizBuilder polls active game status every 2s
2. Shows real-time player count
3. Shows current question number
4. User can stop game anytime

### After Game

1. Game ends naturally (all questions) or manually (stop button)
2. QuizBuilder detects game ended
3. User clicks "View Results" to import analytics
4. Results page shows:
   - Question performance (correct rate, time)
   - Answer distribution charts
   - Player leaderboard
   - Insights for improving quiz

---

## Testing Strategy & Requirements

**CRITICAL:** This integration requires comprehensive testing due to the complexity of file-based IPC and the critical nature of game control operations.

### Testing Philosophy

Before implementing this feature, a detailed testing plan document MUST be created:
- `project-management/backlog/game-runner-integration-testing-plan.md`

This plan should include:
- Specific test scenarios with examples
- Edge cases (file system errors, timing issues, race conditions)
- Performance requirements (IPC latency targets)
- Mock data and fixtures
- Success criteria

### Backend Tests (Target: ≥95% coverage)

**Unit Tests:**
- IPC command writing (atomic operations, error handling)
- IPC response parsing (valid JSON, malformed, missing fields)
- Quiz export format validation (all quiz variations)
- Results import parsing (edge cases, partial data)
- Timeout handling (various timeout scenarios)
- Command queue management (ordering, priority)
- File cleanup (success and failure cases)

**Integration Tests:**
- Start game end-to-end (with mocked GameRunner responses)
- Stop game (active, already stopped, non-existent)
- List active games (empty, one, many)
- Import results (complete, partial, corrupted)
- Concurrent operations (multiple simultaneous commands)
- Error recovery (GameRunner not responding, file system errors)
- State synchronization (QuizBuilder and GameRunner state consistency)

**File-Based IPC Tests:**
- Create mock command files (test file watcher detection)
- Verify response file creation (atomic writes, permissions)
- Test file watcher behavior (create, modify, delete events)
- File system error injection (permission denied, disk full)
- Race condition testing (rapid command submission)
- Stale file cleanup (old commands, orphaned responses)

**Testability Requirements:**
- IPC service must accept mock file system operations
- Timeouts must be configurable for testing
- File paths must be injectable (use test directories)
- All file operations must be deterministic in tests

### Frontend Tests (Target: ≥95% coverage)

**Unit Tests:**
- Game control button states (idle, starting, active, stopping)
- Active game display (player count updates, timer display)
- Results chart rendering (various data shapes)
- QR code generation
- Error message display

**Integration Tests:**
- Start game flow (button click → loading → success → active state)
- Stop game flow (confirmation → API call → cleanup)
- Results import flow (trigger → loading → data display)
- Polling behavior (interval, error handling, cleanup on unmount)
- Error states (network errors, GameRunner offline, invalid responses)

**E2E Tests (Playwright):**
- Full integration with real GameRunner instance (optional but recommended)
- User flow: create quiz → start game → see game code → stop game
- Results flow: game completes → import results → view analytics

### Mock Services & Test Data

**Required Mocks:**
- Mock file system (in-memory for unit tests)
- Mock GameRunner responses (success, error, timeout)
- Mock quiz data (various sizes and formats)
- Mock game results (various player counts and outcomes)

**Test Fixtures:**
- Sample command files (valid and invalid)
- Sample response files (success, error, partial)
- Sample quiz exports (5, 10, 20 questions)
- Sample game results (1, 10, 100 players)

### Performance Testing

**Benchmarks:**
- Start game: command → response < 1 second
- Stop game: command → response < 500ms
- List games: command → response < 200ms
- Import results: large game (100 players) < 2 seconds
- Polling: no memory leaks over 1 hour

### Testing Anti-Patterns to Avoid

**DO NOT:**
- Use real file system in unit tests
- Skip timeout scenarios (critical for file-based IPC)
- Ignore race conditions (concurrent commands)
- Test with only success cases (error paths are critical)

**DO:**
- Test all error scenarios exhaustively
- Use deterministic mocks (no random timing)
- Test cleanup (files are deleted properly)
- Verify atomic operations (no partial writes)
- Test state consistency (QuizBuilder and GameRunner agree)

### Testing Checklist

Before considering this feature complete:

- [ ] Detailed testing plan document created
- [ ] All unit tests written and passing (≥95% coverage)
- [ ] All integration tests written and passing
- [ ] File-based IPC tested with error injection
- [ ] Performance benchmarks met
- [ ] E2E test with real GameRunner (optional but recommended)
- [ ] All error paths tested and have clear UX
- [ ] Race condition testing completed
- [ ] Memory leak testing completed (long-running polling)
- [ ] Test documentation written

---

## Migration Path

### Phase 1: Core Integration (Week 1-2)
- Implement IPC service
- Add game start/stop endpoints
- Add game control button to editor
- Tests for core functionality

### Phase 2: Results & Analytics (Week 2-3)
- Import results endpoint
- Results storage
- Analytics view
- Game history view

### Phase 3: Polish (Week 3)
- QR code generation
- Real-time status updates
- Error handling & recovery
- UI polish

---

## Dependencies

### Required
1. **GameRunner Pro** must be running and watching shared directory
2. **Shared directory** must be accessible by both applications
3. **File permissions** must allow read/write for both apps

### Optional
- **QR Code Library:** `qrcode.react` for easy mobile join
- **Polling Library:** `use-interval` for clean polling hook

---

## Risks & Mitigations

### Risk: File system contention
**Mitigation:** Use atomic file operations, unique command IDs, retry logic

### Risk: GameRunner not running
**Mitigation:** Graceful error messages, check health before starting game

### Risk: Stale response files
**Mitigation:** Timestamp validation, auto-cleanup old files

### Risk: Race conditions (concurrent games)
**Mitigation:** Unique command IDs, proper file locking

---

## Success Metrics

- ✅ Start game in <1 second
- ✅ Game code displayed immediately
- ✅ Real-time player count with <3s latency
- ✅ Results import in <500ms
- ✅ Zero file system errors in normal operation
- ✅ 95%+ test coverage for new code

---

## Future Enhancements

### Phase 7+
- **Scheduled Games:** Start game at specific time
- **Game Templates:** Save common settings (timer, points)
- **Multi-Game Sessions:** Run tournament with multiple quizzes
- **Player Accounts:** Track players across games
- **Advanced Analytics:** Trends over time, A/B testing questions
- **Direct WebSocket:** Replace file-based IPC with WebSocket connection

---

## Related Files

- **Design Doc:** `project-management/active/designs/game-runner-project-plan.md`
- **Game Runner Repo:** (future) `/path/to/quizrunner-pro/`

---

## Effort Estimate

- **Backend:** 8-12 hours
- **Frontend:** 12-16 hours
- **Testing:** 6-8 hours
- **Documentation:** 2-3 hours
- **Integration Testing:** 4-5 hours

**Total:** ~35-45 hours (~1-2 weeks)

---

**Status:** Planned - Awaiting GameRunner Pro Phase 4 completion

**Priority:** Medium (can be built after Phase 5)

**Blockers:** Requires GameRunner Pro v1.0.0
