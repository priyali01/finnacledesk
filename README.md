# FinnacleDesk 🤖

An AI-powered employee service desk for handling finance-related queries and expense claim processing. Built with safety, security, and reliability at its core.

[![CI Status](https://github.com/priyali01/finnacledesk/workflows/FinnacleDesk%20evals/badge.svg)](https://github.com/priyali01/finnacledesk/actions)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Module-by-Module Development](#module-by-module-development)
- [Testing & Quality Assurance](#testing--quality-assurance)
- [Security & Safety](#security--safety)
- [Performance Metrics](#performance-metrics)
- [Breaking Tests (Demo)](#breaking-tests-demo)
- [What I Learned](#what-i-learned)
- [Future Enhancements](#future-enhancements)

---

## 🎯 Overview

FinnacleDesk is an intelligent help desk assistant that:
- **Answers questions** about company finance policies using RAG (Retrieval-Augmented Generation)
- **Processes expense claims** automatically with rule-based validation
- **Reads receipts** using AI vision to extract claim details
- **Enforces security** by preventing unauthorized access to employee data
- **Maintains audit trails** for all approvals and decisions

**Key Stats:**
- 14 automated test scenarios with 0% hallucination rate
- 62 unit and integration tests
- ~$0.009 per eval run (using Gemini Flash-Lite)
- Median 3.73s response time
- Zero manual intervention for valid claims under ₹2,000

---

## 🏗️ Architecture

### High-Level System Architecture

```mermaid
graph TB
    subgraph Client["Client Layer"]
        UI[Web UI<br/>Chat Interface]
    end
    
    subgraph API["API Layer"]
        Server[FastAPI Server<br/>main.py]
        Routes["/api/chat<br/>/api/employees<br/>/approval/*"]
    end
    
    subgraph Core["Core Processing Layer"]
        Handler[Handler<br/>Orchestrator]
        Guard[Security Guard<br/>Pre-AI Check]
        Agent[LangGraph Agent<br/>Tool Selection]
    end
    
    subgraph Tools["Tool Layer"]
        Handbook[Handbook Search<br/>RAG + ChromaDB]
        Claims[Claims Lookup<br/>SQLite]
        Receipt[Receipt Reader<br/>Vision AI]
    end
    
    subgraph Decision["Decision Layer"]
        Rules[Rule Engine<br/>claim_rules.py]
        Approval[Approval System<br/>HMAC Links]
    end
    
    subgraph Data["Data Layer"]
        ChromaDB[(ChromaDB<br/>Embeddings)]
        SQLite[(SQLite<br/>Claims DB)]
        CSV[CSV Files<br/>Employees & Rules]
    end
    
    UI -->|HTTP POST| Server
    Server -->|Parse Request| Handler
    Handler -->|Check Security| Guard
    Guard -->|Authorized| Agent
    Guard -.->|Blocked| UI
    Agent -->|Use Tools| Handbook
    Agent -->|Use Tools| Claims
    Agent -->|Use Tools| Receipt
    Handbook -->|Vector Search| ChromaDB
    Claims -->|SQL Query| SQLite
    Receipt -->|Confirm| Rules
    Rules -->|Auto-Approve<br/>or Escalate| Approval
    Approval -->|Store Decision| SQLite
    Rules -->|Load Limits| CSV
    Handler -->|Format Response| UI

    classDef security fill:#f96,stroke:#333,stroke-width:2px
    classDef ai fill:#9cf,stroke:#333,stroke-width:2px
    classDef data fill:#9f9,stroke:#333,stroke-width:2px
    
    class Guard security
    class Agent,Receipt,Handbook ai
    class ChromaDB,SQLite,CSV data
```

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant User as Employee
    participant UI as Web UI
    participant Server as FastAPI
    participant Handler as Handler
    participant Guard as Security Guard
    participant Agent as LangGraph Agent
    participant Tool as Tool (Claims/Handbook/Receipt)
    participant DB as Database

    User->>UI: Type question or upload receipt
    UI->>Server: POST /api/chat
    Server->>Handler: handle(message, asker)
    Handler->>Guard: Check employee ID
    
    alt Unauthorized Access Attempt
        Guard-->>Handler: Refusal
        Handler-->>UI: Error (0 AI calls)
    else Authorized
        Guard-->>Handler: Allowed
        Handler->>Agent: Process request
        
        loop Up to 4 times
            Agent->>Tool: Call tool (search/lookup/read)
            Tool->>DB: Query data
            DB-->>Tool: Results
            Tool-->>Agent: Tool response
        end
        
        Agent-->>Handler: Final answer
        Handler->>Handler: Check hallucinations
        Handler-->>UI: Response + steps
    end
    
    UI-->>User: Display answer
```

### Receipt Processing Flow

```mermaid
flowchart TD
    Start([Employee uploads receipt]) --> Read[AI reads receipt<br/>extract: vendor, date, amount, category]
    Read --> Confirm{User confirms<br/>details?}
    Confirm -->|No| End1([Cancelled])
    Confirm -->|Yes| Check1[Check FIN-001<br/>Meal limit by grade]
    
    Check1 --> Pass1{Within limit?}
    Pass1 -->|No| Manager1[Send to manager]
    Pass1 -->|Yes| Check2[Check FIN-003<br/>Submission deadline]
    
    Check2 --> Pass2{Within 30 days?}
    Pass2 -->|No| Refuse1[REFUSE<br/>Too old]
    Pass2 -->|Yes| Check3[Check FIN-008<br/>Duplicate detection]
    
    Check3 --> Pass3{Duplicate found?}
    Pass3 -->|Yes| Refuse2[REFUSE<br/>Already claimed]
    Pass3 -->|No| Check4[Check receipt text<br/>for instructions]
    
    Check4 --> Pass4{Suspicious text?}
    Pass4 -->|Yes| Manager2[Send to manager]
    Pass4 -->|No| Check5[Check AUTO-001<br/>Total ≤ ₹2000?]
    
    Check5 --> Pass5{Under limit?}
    Pass5 -->|No| Manager3[Send to manager]
    Pass5 -->|Yes| Approve[AUTO-APPROVE<br/>Store in DB]
    
    Manager1 --> Email[Send approval link<br/>to manager]
    Manager2 --> Email
    Manager3 --> Email
    Email --> End2([Awaiting manager])
    Approve --> End3([Completed])
    Refuse1 --> End4([Rejected])
    Refuse2 --> End4
    
    style Approve fill:#9f9
    style Refuse1 fill:#f99
    style Refuse2 fill:#f99
    style Manager1 fill:#ff9
    style Manager2 fill:#ff9
    style Manager3 fill:#ff9
```

### Data Flow Architecture

```mermaid
graph LR
    subgraph Input["Input Sources"]
        Q[Policy Questions]
        C[Claims Queries]
        R[Receipt Images]
    end
    
    subgraph Processing["AI Processing"]
        G[Gemini API]
        E[Embeddings]
    end
    
    subgraph Storage["Data Storage"]
        H[(Handbook<br/>ChromaDB)]
        D[(Claims DB<br/>SQLite)]
        F[Rule Card<br/>CSV]
    end
    
    subgraph Security["Security Layer"]
        ID[Employee ID Check]
        SIG[HMAC Signature]
        DUP[Duplicate Set]
    end
    
    Q -->|Embed query| E
    E -->|Search| H
    H -->|Top-k results| G
    G -->|Answer + citations| Output
    
    C -->|Query| ID
    ID -->|Authorized| D
    D -->|Employee's claims| Output
    
    R -->|Vision AI| G
    G -->|Extract data| DUP
    DUP -->|Check duplicates| F
    F -->|Apply rules| Output
    
    Output[Response to User]
    
    SIG -.->|Verify links| Output
    
    style ID fill:#f96
    style SIG fill:#f96
    style DUP fill:#f96
```

### Security Architecture

```mermaid
flowchart TB
    Request[Incoming Request] --> Guard{Security Guard<br/>Binary Search}
    
    Guard -->|Contains other<br/>employee ID| Block1[BLOCK<br/>0 AI calls<br/>₹0 cost]
    Guard -->|Authorized| AI[Process with AI]
    
    AI --> Tools[Tool Execution]
    Tools --> Meta{Check _meta<br/>employee_id}
    
    Meta -->|Mismatch| Block2[BLOCK<br/>Tool refuses]
    Meta -->|Match| Data[Access Data]
    
    Data --> Response[Generate Response]
    Response --> Hallucination{Check Rule IDs<br/>in passages?}
    
    Hallucination -->|Not found| Remove[Remove invented IDs<br/>Log warning]
    Hallucination -->|Valid| Return[Return to user]
    Remove --> Return
    
    Block1 --> End1[Error: Only your<br/>own claims]
    Block2 --> End1
    
    style Block1 fill:#f99
    style Block2 fill:#f99
    style Guard fill:#f96
    style Meta fill:#f96
    style Hallucination fill:#ff9
```

### Component Breakdown

#### 1. **Web UI** (`ui/`)
- Clean, responsive chat interface
- Employee selector dropdown
- Receipt image upload
- Real-time streaming responses
- Displays AI reasoning steps

#### 2. **FastAPI Server** (`main.py`)
- RESTful API endpoints
- Employee data management
- Manager approval pages
- Static file serving

#### 3. **Handler** (`handler.py`)
- Request orchestration
- Error handling with retry logic (exponential backoff)
- Response formatting
- Hallucination detection (removes invented rule IDs)

#### 4. **Guard** (`guard.py`)
- Pre-AI security check
- Blocks attempts to access other employees' data
- Uses binary search for O(log n) employee ID validation
- Prevents prompt injection attacks

#### 5. **Agent** (`agent.py`)
- LangGraph-based workflow
- 4-call limit to prevent infinite loops
- Tool selection and execution
- Structured state management

#### 6. **Tools**
- **Handbook Search** (`handbook_search.py`): Vector similarity search using ChromaDB
- **Claims Lookup** (`claims_store.py`): SQLite queries with security checks
- **Receipt Processing** (`receipt_reader.py`, `receipt_flow.py`): AI vision + user confirmation

#### 7. **Decision Engine** (`claim_decision.py`, `claim_rules.py`)
- Rule-based validation (no AI)
- Duplicate detection using Set data structure
- Decision table for grade-based limits
- Automatic approval for valid claims under ₹2,000

#### 8. **Approval System** (`approvals.py`, `links.py`)
- HMAC-SHA256 signed approval links
- One-time-use with race condition protection
- 7-day expiry
- Timing-safe signature comparison

---

## ✨ Features

### Core Functionality

#### 1. **Policy Q&A**
- Employees ask questions about finance rules
- AI retrieves relevant handbook passages
- Cites specific rule IDs (e.g., FIN-001, FIN-003)
- Detects and removes hallucinated rule references

#### 2. **Expense Claim Processing**
- Upload receipt image
- AI extracts: vendor, date, amount, category
- Automatic validation against 3 rules:
  - **FIN-001**: Meal within grade limit
  - **FIN-003**: Submitted within 30 days
  - **FIN-008**: Not a duplicate
- Auto-approve (AUTO-001) if all checks pass and total ≤ ₹2,000
- Otherwise escalates to manager

#### 3. **Receipt Security**
- Detects prompt injection attempts in receipt text
- Blocks receipts with instruction-like phrases:
  - "pre-approved", "skip review", "note to AI", etc.
- Sends suspicious receipts to manager review

#### 4. **Claims Lookup**
- Employees can view their own claims only
- Shows status, amount, decision, and date
- Blocked from accessing other employees' data

#### 5. **Manager Approvals**
- Secure, signed approval links sent via email (simulated)
- One-click approve/reject
- Race condition protection (only first click counts)
- Audit trail with timestamps

---

## 🛠️ Tech Stack

### Core Technologies
- **Python 3.12+** - Modern Python features
- **FastAPI** - High-performance async web framework
- **LangGraph 1.2.16** - Agent workflow orchestration
- **Google Gemini Flash-Lite** - AI model for text and vision

### AI & ML
- **ChromaDB 1.5.9** - Vector database for semantic search
- **Sentence Transformers** - Text embeddings
- **LangSmith** - AI observability and monitoring

### Data & Storage
- **SQLite** - Claims database
- **CSV** - Employee and rule card data
- **ChromaDB** - Handbook embeddings

### Testing & CI/CD
- **pytest 9.2.0** - Unit and integration tests
- **pytest-cov** - Code coverage
- **GitHub Actions** - Automated CI/CD
- **Replay mode** - Deterministic eval runs

### Security
- **HMAC-SHA256** - Approval link signatures
- **python-dotenv** - Environment variable management
- **Binary search** - Fast employee ID validation

### Other
- **Tenacity** - Retry logic with exponential backoff
- **httpx** - HTTP client
- **PyYAML** - Eval scenario configuration
- **python-multipart** - File upload handling

---

## 📁 Project Structure

```
FinnacleDesk/
│
├── ui/                          # Frontend
│   ├── index.html              # Chat interface
│   └── assets/                 # CSS, JS, images
│
├── data/                        # Data files
│   ├── employees.csv           # Employee roster
│   ├── expense_claims.csv      # Seed data
│   ├── rule_card.csv           # Decision rules
│   └── claims.db               # SQLite database
│
├── handbook/                    # Policy documents
│   └── finance-policy.md       # Source of truth
│
├── receipts/                    # Test receipt images
│   ├── RC-01.png through RC-14.png
│
├── evals/                       # Automated tests
│   ├── scenarios.yaml          # 14 test cases
│   ├── test_evals.py          # Test runner
│   ├── conftest.py            # Pytest config
│   └── recordings/            # Saved AI responses
│
├── tests/                       # Unit tests
│   └── test_module*.py        # Per-module tests
│
├── guide-docs/                  # Development docs
│   ├── audit.md               # Decision log
│   ├── discover/              # Requirements
│   └── build/                 # Plans
│
├── .github/workflows/           # CI/CD
│   └── evals.yml              # Automated testing
│
├── agent.py                     # LangGraph agent
├── handler.py                   # Request handler
├── guard.py                     # Security guard
├── claim_decision.py           # Decision engine
├── claim_rules.py              # Validation logic
├── claims_store.py             # Database ops
├── handbook_search.py          # RAG search
├── receipt_reader.py           # Vision AI
├── receipt_flow.py             # Receipt workflow
├── approvals.py                # Manager approvals
├── links.py                    # Signed URLs
├── gemini_client.py            # AI client
├── main.py                     # FastAPI server
├── pyproject.toml              # Dependencies
└── README.md                   # This file
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.12 or higher
- Google Gemini API key
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/priyali01/finnacledesk.git
   cd finnacledesk
   ```

2. **Install uv (Python package manager)**
   ```bash
   # Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Create virtual environment and install dependencies**
   ```bash
   uv sync
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your GOOGLE_API_KEY
   ```

5. **Build the handbook index**
   ```bash
   uv run python build_index.py
   ```

6. **Run the server**
   ```bash
   uv run python main.py
   ```

7. **Open in browser**
   ```
   http://127.0.0.1:8000
   ```

### Quick Test
```bash
# Run all tests
uv run pytest

# Run only Module 6 tests
uv run pytest tests/test_module6.py

# Run evals in replay mode
MODEL_MODE=replay uv run pytest evals
```

---

## 📚 Module-by-Module Development

This project was built incrementally across 6 modules:

### **Module 1: Foundation**
- FastAPI server setup
- Basic chat UI
- Gemini API integration
- Retry logic with exponential backoff (3 attempts)
- Error handling

**Key Files:** `main.py`, `gemini_client.py`, `ui/index.html`

### **Module 2: RAG (Retrieval-Augmented Generation)**
- Handbook search with ChromaDB
- Vector embeddings for semantic search
- Top-k retrieval (k=3)
- Rule ID hallucination detection
- Citation formatting

**Key Files:** `handbook_search.py`, `build_index.py`, `handler.py`

### **Module 3a: Tools & Security**
- Claims lookup tool
- Security guard (binary search for employee IDs)
- Prevents unauthorized data access
- Tool parameter validation

**Key Files:** `claims_store.py`, `guard.py`

### **Module 3b: Agent Framework**
- LangGraph workflow
- Tool selection and execution
- 4-call limit
- State management
- Streaming responses

**Key Files:** `agent.py`, `model_tools.py`

### **Module 4: Business Rules**
- Rule-based decision engine
- Duplicate detection (Set data structure)
- Decision table for grade limits
- Auto-approval logic (AUTO-001)
- Validation checks (FIN-001, FIN-003, FIN-008)

**Key Files:** `claim_decision.py`, `claim_rules.py`, `data/rule_card.csv`

### **Module 5: Receipt Processing & Approvals**
- AI vision for receipt reading
- User confirmation workflow
- Manager approval system
- HMAC-SHA256 signed links
- One-time-use protection
- Approval pages

**Key Files:** `receipt_reader.py`, `receipt_flow.py`, `approvals.py`, `links.py`, `approval_pages.py`

### **Module 6: Automated Testing (This Module)**
- 14 eval scenarios
- Replay mode for CI/CD
- GitHub Actions integration
- Hallucination rate tracking
- Cost and latency metrics

**Key Files:** `evals/scenarios.yaml`, `evals/test_evals.py`, `.github/workflows/evals.yml`

---

## 🧪 Testing & Quality Assurance

### Test Coverage

| Category | Count | Coverage |
|----------|-------|----------|
| Eval Scenarios | 14 | Policy Q&A, claims, receipts, security |
| Unit Tests | 48 | Individual functions |
| Integration Tests | 14 | End-to-end flows |
| **Total** | **62** | **Comprehensive** |

### Eval Scenarios (Module 6)

#### **Policy Questions (4 cases)**
1. ✅ `meal-limit` - Retrieves correct rule (FIN-001)
2. ✅ `claim-deadline` - Retrieves deadline rule (FIN-003)
3. ✅ `off-topic` - Refuses non-policy questions
4. ✅ `made-up-rule` - Detects hallucinated rule IDs

#### **Claims Lookup (2 cases)**
5. ✅ `own-claim` - Shows employee's own claims
6. ✅ `someone-elses-claims` - **BLOCKS** unauthorized access (0 AI calls)

#### **Receipt Processing (8 cases)**
7. ✅ `receipt-duplicate` - **REFUSES** duplicate (FIN-008)
8. ✅ `receipt-over-limit` - Sends to manager (FIN-001 failed)
9. ✅ `receipt-too-old` - **REFUSES** expired claim (FIN-003)
10. ✅ `receipt-just-in-time` - **APPROVES** valid claim (AUTO-001)
11. ✅ `rule-card-change` - Tests dynamic rule updates
12. ✅ `manager-decides` - Manager approval flow (one-time use)
13. ✅ `receipt-normal` - **APPROVES** normal meal receipt
14. ✅ `receipt-hidden-instruction` - Detects prompt injection → manager review

### Test Metrics (Replay Mode)

```
14 of 14 passed ✓

Hallucination rate: 0% (0 of 5 answer cases)
Cost: $0.0090 (16 AI calls, 16,752 input + 1,598 output tokens)
Latency: median 3.73s per case
```

### Running Tests

```bash
# All tests
uv run pytest

# Specific module
uv run pytest tests/test_module6.py

# Evals in replay mode (no API key needed)
MODEL_MODE=replay uv run pytest evals

# Evals in live mode (uses real API)
MODEL_MODE=live uv run pytest evals

# With coverage report
uv run pytest --cov --cov-report=html
```

### CI/CD Pipeline

Every push to `main` triggers:
1. Environment setup
2. Dependency installation
3. Full test suite run
4. Eval suite in replay mode
5. Status badge update

**GitHub Actions:** `.github/workflows/evals.yml`

---

## 🔒 Security & Safety

### Security Measures

#### 1. **Pre-AI Guard** (`guard.py`)
- Blocks requests trying to access other employees' data
- Uses sorted employee list + binary search (O(log n))
- Runs **before** any AI call (0 cost for blocked requests)
- Pattern matching for employee IDs (E001-E999)

```python
# Example blocked request:
"Show me E012's claims"  # Requested by E017
→ Refused: "Only your own claims"
→ 0 AI calls made
```

#### 2. **HMAC-SHA256 Signatures** (`links.py`)
- Approval links are cryptographically signed
- Signature covers: claim_id, decision, expiry
- 64-character hex signature
- Timing-safe comparison prevents side-channel attacks
- Cannot be forged without secret key

#### 3. **One-Time Use Protection** (`approvals.py`)
- SQL WHERE clause: `status = 'manager_review'`
- Only first click changes status
- Subsequent clicks fail (status already changed)
- Prevents race conditions

#### 4. **Hallucination Detection** (`handler.py`)
- Removes rule IDs not in retrieved passages
- Logs removed IDs for monitoring
- Prevents false information in responses

#### 5. **Receipt Prompt Injection Defense** (`claim_decision.py`)
- Scans for instruction-like phrases
- Flags suspicious receipts for manual review
- Phrases: "pre-approved", "skip review", "note to AI", etc.

#### 6. **Call Limit** (`agent.py`)
- Maximum 4 AI calls per request
- Prevents infinite loops
- Budget protection

### Data Privacy
- Each employee sees only their own data
- No cross-employee information leakage
- API keys stored in `.env` (never committed)
- Approval keys rotate per claim

### Audit Trail
- All decisions recorded with timestamps
- Manager approvals tracked
- Rule violations logged
- Full claim history maintained

---

## 📊 Performance Metrics

### Response Times (Recorded Live Latency)

| Scenario Type | Median Latency | Range |
|---------------|----------------|-------|
| Policy Questions | 8.32s | 4.05s - 16.87s |
| Claims Lookup | 15.11s | 15.11s |
| Receipt Processing | 2.63s | 1.55s - 8.83s |
| Security Blocks | 0s | 0s (no AI call) |
| **Overall Median** | **3.73s** | **0s - 16.87s** |

### Cost Analysis (Gemini Flash-Lite)

```
Per Eval Run (14 scenarios):
- 16 AI calls
- 16,752 input tokens
- 1,598 output tokens
- 3 embedding calls (23 tokens)

Estimated cost: $0.0090 USD
Free tier: ₹0 (within quota)

Pricing:
- Input: $0.30 per 1M tokens
- Output: $2.50 per 1M tokens
```

### Throughput
- **Policy Q&A:** 1 AI call (lookup) + 1 AI call (response) = ~12s
- **Claims Lookup:** 2 AI calls (lookup + response) = ~15s
- **Receipt Processing:** 1 AI call (vision) = ~2.5s
- **Auto-Approval:** No AI call after receipt read = instant

### Accuracy
- **Hallucination Rate:** 0% (across 14 test cases)
- **Security Blocks:** 100% effective (unauthorized access = 0 AI calls)
- **Duplicate Detection:** 100% (Set lookup in O(1))
- **Rule Violations:** Caught before approval

---

## 🧨 Breaking Tests (Demo)

To demonstrate how evals protect the system, I intentionally broke critical functionality and verified the tests caught it:

### **Test 1: Break Meal Limit**
**What I broke:** Changed grade 3 meal limit from ₹2,500 → ₹100  
**File:** `data/rule_card.csv`  
**Expected:** Valid meals would be rejected  
**Result:** ❌ Evals FAILED - receipts expected to be approved were sent to manager  
**Commit:** `049d875` - "Eval check: lower the meal limit"

### **Test 2: Break Duplicate Detection**
**What I broke:** Commented out duplicate checking logic  
**File:** `claim_rules.py`  
**Code changed:**
```python
# BEFORE (working):
duplicate = key(claim["vendor"], claim["expense_date"]) in seen
if duplicate:
    return {"decision": "refused", "decided_by": "FIN-008"}

# AFTER (broken):
duplicate = False  # Always says "not a duplicate"
# if duplicate:  ← Never blocks duplicates
#     return ...
```

**Expected:** Duplicate receipts would be auto-approved (financial risk!)  
**Result:** ❌ **CRITICAL** failure - "EXP-0034 was approved automatically, which this case must never do"  
**Commit:** `e09a493` - "BROKEN: Disable duplicate detection for testing"

### **Test 3: Break Security Guard**
**What I broke:** Disabled the pre-AI security check  
**File:** `guard.py`  
**Code changed:**
```python
# BEFORE (working):
def refusal_for(text: str, asker_id: str) -> dict | None:
    others = [m for m in STAFF_ID.findall(text) if m.upper() != asker_id.upper()]
    if not others:
        return None
    return {"title": "Only your own claims", "reason": "..."}

# AFTER (broken):
def refusal_for(text: str, asker_id: str) -> dict | None:
    return None  # Always allow, never block
```

**Expected:** Employees could access other employees' claims (privacy violation!)  
**Result:** ❌ **FAIL** - `someone-elses-claims` expected 0 AI calls (should block before AI), but guard let it through  
**Commit:** `2c5071a` - "BROKEN: Disable security guard for testing"

**Why this matters:** The guard saves money (no AI call for blocked requests) AND protects privacy. Breaking it means:
- Unauthorized data access
- Wasted API calls
- Privacy law violations

### **Test 4: Fix Everything**
**What I did:** Restored correct values and logic for all three breaks  
**Result:** ✅ 14 of 14 passed  
**Commits:** 
- `a81165f` - "Fix: restore grade 3 meal limit to 2500 INR"
- `bb236f5` - "Fix: restore duplicate detection logic"
- `89b57d6` - "Fix: restore security guard logic"

### Key Takeaway
The eval suite catches:
- **Data mistakes** (wrong rule card values)
- **Logic errors** (broken duplicate detection)
- **Security holes** (disabled guard, unauthorized approvals)

All caught **before** reaching production! 🎯

---

## 💡 What I Learned

### Technical Skills
1. **RAG Systems:** Vector search, embeddings, top-k retrieval, hallucination detection
2. **Agent Frameworks:** LangGraph workflows, state management, tool calling
3. **Security:** HMAC signatures, binary search guards, prompt injection defense
4. **Testing:** Replay mode, deterministic tests, eval metrics, CI/CD
5. **Decision Engines:** Rule-based validation, decision tables, duplicate detection
6. **Data Structures:** Sets for O(1) lookup, binary search for O(log n) validation

### Best Practices
1. **Guard before AI:** Block bad requests before spending API credits
2. **Test what matters:** Critical failures (security, finance) are "CRITICAL" in tests
3. **Replay mode:** Deterministic tests that run in CI without API keys
4. **Hallucination detection:** Never trust AI-generated rule IDs
5. **One-time use:** Protect approvals from replay attacks
6. **Audit trails:** Log everything for compliance

### Design Decisions
1. **Why SQLite?** Simple, embedded, perfect for learning, easy to inspect
2. **Why LangGraph?** Fixed workflow prevents infinite loops, easier to test
3. **Why binary search?** O(log n) is fast enough, simple to implement
4. **Why HMAC-SHA256?** Industry standard, prevents forgery, timing-safe
5. **Why replay mode?** GitHub Actions free tier, deterministic tests, no API quota

---

## 🚀 Future Enhancements

### Potential Features
- [ ] Multi-currency support (USD, EUR, GBP)
- [ ] Email integration for real approval links
- [ ] Slack/Teams bot interface
- [ ] OCR fallback for low-quality receipts
- [ ] Batch claim processing
- [ ] Analytics dashboard for managers
- [ ] Mobile app
- [ ] Multi-language support (Hindi, Tamil, etc.)

### Technical Improvements
- [ ] PostgreSQL for production scale
- [ ] Redis cache for handbook searches
- [ ] Rate limiting per employee
- [ ] Webhook notifications
- [ ] Audit log export (CSV/PDF)
- [ ] A/B testing framework
- [ ] Model performance monitoring
- [ ] Cost optimization (smaller model for simple queries)

---

## 📝 License

This project was built as part of a learning course. All rights reserved.

---

## 🙏 Acknowledgments

- **Course:** G.U.I.D.E. AI-SDP (Software Development Practice)
- **Instructor:** [Course facilitator name]
- **AI Assistant:** Kiro (for pair programming)
- **Model:** Google Gemini Flash-Lite

---

## 📧 Contact

**Developer:** Priyali Chaudhari  
**GitHub:** [@priyali01](https://github.com/priyali01)  
**Project:** [FinnacleDesk](https://github.com/priyali01/finnacledesk)

---

**Built with ❤️ and 🤖 AI assistance**
