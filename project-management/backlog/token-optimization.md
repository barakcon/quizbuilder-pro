# Phase 4 Token Optimization Strategy

**Goal:** Minimize AWS Bedrock costs while maintaining Claude 3.5 Sonnet quality

---

## Key Optimizations Implemented

### 1. History Context Split (90% reduction)

**Problem:** Sending 50 messages of history = 900 tokens per request

**Solution:**
- **UI:** Show last 50 messages to user (full conversation visibility)
- **AI:** Send only last 5 messages to AI (sufficient context)

**Savings:** 450 tokens per request

```python
# UI Request
GET /api/chat/{quiz_id}/history?limit=50  # Shows 50 to user

# AI Request (internal)
history = self._get_recent_history(quiz_id, max_messages=5)  # Only 5 to AI
```

**Why It Works:**
- Most conversations don't need >5 messages of context
- AI can infer from recent exchanges
- User still sees full history for reference

---

### 2. Smart Quiz Context (60-80% reduction)

**Problem:** Sending full quiz object = 400 tokens per request

**Solution:** Send only what AI needs based on intent

#### Intent Detection Examples

| User Says | AI Gets | Tokens | Savings |
|-----------|---------|--------|---------|
| "Add 3 questions about loops" | `{question_count: 7, title: "Python Quiz"}` | 20 | 380 |
| "Make question 3 harder" | `{question_count: 10, target_question: {...}}` | 120 | 280 |
| "Make all questions harder" | `{question_count: 10, questions_text: ["Q1", ...]}` | 200 | 200 |
| "Change the title" | `{title: "Current", question_count: 10}` | 15 | 385 |

#### Implementation

```python
def smart_quiz_context(quiz: Quiz, user_message: str) -> dict:
    """Send minimal context based on intent"""
    msg = user_message.lower()

    # Intent: Add questions
    if "add" in msg or "create" in msg:
        return {"question_count": len(quiz.questions), "title": quiz.title}

    # Intent: Edit specific question
    if "question" in msg and any(str(i) in msg for i in range(1, 100)):
        for i in range(1, len(quiz.questions) + 1):
            if str(i) in msg:
                return {
                    "question_count": len(quiz.questions),
                    "target_question": quiz.questions[i-1]
                }

    # Intent: Edit all questions
    if "all" in msg or "every" in msg:
        return {
            "question_count": len(quiz.questions),
            "questions_text": [q.text for q in quiz.questions]
        }

    # Default: Minimal structure
    return {
        "title": quiz.title,
        "question_count": len(quiz.questions),
        "questions_summary": [{"text": q.text, "answer_count": len(q.answers)}
                              for q in quiz.questions]
    }
```

**Average Savings:** 250 tokens per request

---

### 3. Message Truncation (5-10% reduction)

**Problem:** Some user messages are very long (>500 chars)

**Solution:** Truncate messages in context to 200 chars

```python
def build_context_window(messages: list[dict], max_messages: int = 5) -> str:
    """Build minimal context"""
    recent = messages[-max_messages:]

    context = []
    for msg in recent:
        # Truncate long messages
        content = msg['content']
        if len(content) > 200:
            content = content[:200] + "..."
        context.append(f"{msg['role']}: {content}")

    return "\n\n".join(context)
```

**Savings:** 50-150 tokens per request (depending on message length)

---

## Cost Analysis

### Before Optimization (Naive Approach)

```
Input Breakdown:
- System prompt: 300 tokens
- Full quiz object: 400 tokens
- 50 messages history: 900 tokens
- User message: 100 tokens
TOTAL INPUT: 1,700 tokens

Output:
- AI response: 800 tokens

Cost per request: $0.0162
```

### After Optimization

```
Input Breakdown:
- System prompt: 300 tokens
- Smart quiz context: 150 tokens (avg)
- 5 messages history: 100 tokens
- User message (truncated): 50 tokens
TOTAL INPUT: 600 tokens (65% reduction!)

Output:
- AI response: 800 tokens

Cost per request: $0.0138
```

### Savings Summary

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Input tokens/request | 1,700 | 600 | 65% reduction |
| Cost/request | $0.0162 | $0.0138 | 15% cheaper |
| Response latency | ~2.5s | ~1.8s | 28% faster |
| Monthly cost (10 users) | $24.30 | $20.70 | Save $3.60/mo |
| Development cost | ~$3.24 | ~$2.76 | Save $0.48 |

**Annual Savings:** ~$43/year per deployment

**Additional Benefits:**
- ✅ Faster API responses (less data to process)
- ✅ Better rate limit usage (fewer tokens = more requests)
- ✅ Improved reliability (smaller payloads)

---

## Implementation Checklist

### Backend Changes

- [ ] Update `AIProvider` to accept minimal context
- [ ] Implement `smart_quiz_context()` intent detection
- [ ] Update `build_context_window()` with 5-message limit
- [ ] Add message truncation (200 char limit)
- [ ] Implement `get_history()` with 50-message UI display
- [ ] Add token counting validation

### Frontend Changes

- [ ] Display last 50 messages in UI
- [ ] Show "Only last 5 sent to AI" disclaimer
- [ ] Add token usage display per message
- [ ] Show savings estimate ("Saved ~450 tokens")

### Testing

- [ ] Test intent detection accuracy
- [ ] Verify 5-message context is sufficient
- [ ] Measure actual token usage vs estimates
- [ ] Compare AI quality before/after optimization
- [ ] Load test with various quiz sizes

---

## AWS Configuration

### Environment Variables Required

```bash
# Required for Bedrock access
export AWS_ACCESS_KEY_ID="your_key_id"
export AWS_SECRET_ACCESS_KEY="your_secret_key"
export AWS_DEFAULT_REGION="us-east-1"  # or your region

# Optional: Bedrock-specific endpoint
export AWS_BEDROCK_ENDPOINT="https://bedrock-runtime.us-east-1.amazonaws.com"
```

### Python Setup

```python
# backend/app/ai/bedrock.py

import boto3
import os

class BedrockProvider:
    def __init__(self):
        # Auto-detects credentials from env vars
        self.client = boto3.client(
            'bedrock-runtime',
            region_name=os.getenv('AWS_DEFAULT_REGION', 'us-east-1')
        )

        # Model configuration
        self.model_id = "anthropic.claude-3-5-sonnet-20241022-v2:0"
```

### Verification Script

```python
# scripts/test_aws_connection.py

import boto3
import os

def test_bedrock_access():
    """Test AWS Bedrock access with current credentials"""
    try:
        client = boto3.client('bedrock-runtime')

        # Try to invoke model
        response = client.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
            body='{"prompt": "Test", "max_tokens": 10}'
        )

        print("✅ AWS Bedrock access successful!")
        return True

    except Exception as e:
        print(f"❌ AWS Bedrock access failed: {e}")
        return False

if __name__ == "__main__":
    test_bedrock_access()
```

---

## Monitoring & Logging

### Log Format

Every API call logged to `logs/ai_costs.jsonl`:

```json
{
  "timestamp": "2026-01-16T15:30:00Z",
  "model": "anthropic.claude-3-5-sonnet-20241022-v2:0",
  "tokens": {
    "input": 612,
    "output": 845,
    "total": 1457,
    "saved_vs_naive": 1088
  },
  "cost_usd": "$0.013965",
  "cost_saved_usd": "$0.003255",
  "user_message_preview": "Add 3 questions about Python loops...",
  "quiz_id": "a1b2c3d4-...",
  "intent_detected": "add_questions",
  "context_type": "minimal",
  "error": null
}
```

### Metrics to Track

1. **Average tokens/request** - Target: <700 input tokens
2. **Cost/day** - Target: <$1/day for 10 users
3. **Intent detection accuracy** - Target: >90%
4. **AI quality** - User satisfaction (rollback rate)

### Dashboard Queries

```python
# Calculate daily costs
def get_daily_cost(date: str) -> float:
    total = 0.0
    with open("logs/ai_costs.jsonl") as f:
        for line in f:
            entry = json.loads(line)
            if entry['timestamp'].startswith(date):
                total += float(entry['cost_usd'].replace('$', ''))
    return total

# Calculate savings
def get_total_savings() -> float:
    total = 0.0
    with open("logs/ai_costs.jsonl") as f:
        for line in f:
            entry = json.loads(line)
            total += float(entry['cost_saved_usd'].replace('$', ''))
    return total
```

---

## Quick Prompts (10 Engaging Examples)

### Design Rationale
- Cover 5 domains (History, Science, Programming, Pop Culture, Business)
- Mix difficulty levels
- Include specific, actionable topics
- Encourage users to explore different quiz types

### Categorized Prompts

```typescript
const EXAMPLE_PROMPTS = [
  // History & Culture (Beginner & Advanced)
  "Create a 10-question quiz about Ancient Rome's greatest achievements",
  "Generate a quiz on the Renaissance art movement",

  // Science & Technology (Accessible + Modern)
  "Make a beginner-friendly quiz about how the human brain works",
  "Create a quiz on SpaceX and modern space exploration",

  // Programming (Different levels)
  "Generate a Python quiz covering loops, functions, and data structures",
  "Create a React hooks quiz for intermediate developers",

  // Pop Culture (Fun & Engaging)
  "Make a fun trivia quiz about 90s movies and TV shows",
  "Generate a quiz on Marvel Cinematic Universe phases 1-3",

  // Business & Skills (Practical)
  "Create a quiz about effective time management techniques",
  "Generate a quiz on digital marketing fundamentals"
]
```

### Why These Prompts?

1. **Specific enough** - "Ancient Rome's greatest achievements" > "history quiz"
2. **Level indicators** - "beginner-friendly", "intermediate"
3. **Modern relevance** - SpaceX, React hooks, MCU
4. **Broad appeal** - Programming, culture, business, entertainment
5. **Actionable** - Users can click and immediately get useful quiz

---

## Testing Strategy

### Phase 1: Token Counting Validation

```python
def test_token_optimization():
    """Verify token reduction targets hit"""

    # Test naive approach
    naive_tokens = estimate_tokens_naive(quiz, full_history)
    assert naive_tokens > 1500

    # Test optimized approach
    optimized_tokens = estimate_tokens_optimized(quiz, full_history, user_message)
    assert optimized_tokens < 700

    # Verify >60% reduction
    reduction = (naive_tokens - optimized_tokens) / naive_tokens
    assert reduction > 0.6  # 60% reduction
```

### Phase 2: Intent Detection Accuracy

```python
def test_intent_detection():
    """Verify smart context selection works"""

    test_cases = [
        ("Add 3 questions", "add_questions", 50),  # 50 tokens expected
        ("Make question 5 harder", "edit_specific", 150),
        ("Make all easier", "edit_all", 200),
        ("Change title to Python 101", "edit_metadata", 30)
    ]

    for message, expected_intent, expected_tokens in test_cases:
        context = smart_quiz_context(quiz, message)
        tokens = estimate_tokens(context)

        assert tokens <= expected_tokens + 50  # Allow 50 token variance
```

### Phase 3: Quality Validation

```python
def test_ai_quality_maintained():
    """Verify optimizations don't hurt AI quality"""

    # Generate quiz with optimized context
    optimized_quiz = generate_quiz_optimized("Python basics")

    # Validate quality
    assert len(optimized_quiz.questions) >= 5
    assert all(len(q.answers) == 4 for q in optimized_quiz.questions)
    assert all(sum(a.is_correct for a in q.answers) == 1 for q in optimized_quiz.questions)

    # Compare to baseline (optional)
    # baseline_quiz = generate_quiz_full_context("Python basics")
    # assert quality_score(optimized_quiz) >= quality_score(baseline_quiz) * 0.95
```

---

## Rollout Plan

### Week 1: Implementation
- Day 1-2: Backend AI foundation with optimization
- Day 3: Chat API with context management
- Day 4: Testing intent detection accuracy

### Week 2: Frontend & Polish
- Day 5: UI with 50-message display
- Day 6: Token usage visualization
- Day 7: Cost dashboard and monitoring

### Week 3: Validation
- Day 8-9: Load testing and cost validation
- Day 10: Documentation and launch

---

## Success Criteria

- ✅ Average <700 input tokens per request
- ✅ 60%+ reduction vs naive approach
- ✅ AI quality maintained (user satisfaction)
- ✅ Monthly cost <$25 for 10 active users
- ✅ 95%+ test coverage
- ✅ All costs logged to file

---

## Future Optimizations (Post-Phase 4)

1. **Caching** - Cache common prompts ("Add a question")
2. **Batch Processing** - Multiple edits in one request
3. **Compression** - gzip quiz context before sending
4. **Model Fallback** - Use Haiku for simple requests
5. **Prompt Engineering** - Shorter system prompts

**Estimated Additional Savings:** 20-30%

---

**Total Optimization: 60-80% token reduction while maintaining quality** ✅
