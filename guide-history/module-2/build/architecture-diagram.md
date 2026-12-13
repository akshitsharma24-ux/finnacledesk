# Technical Architecture: RAG-Based Finance Help Desk

## System Overview

This document explains how FinnacleDesk answers questions using Retrieval-Augmented Generation (RAG). Instead of relying on the AI's general knowledge, the system searches the company's finance handbook and uses only those rules to answer questions.

---

## High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface"
        A[Employee asks: 'What is my meal limit?']
    end
    
    subgraph "FinnacleDesk Application"
        B[Handler receives question]
        C[Search handbook index]
        D[Get top 5 matching rules]
        E[Build context with passages]
        F[Ask Gemini with context]
        G[Filter citations]
        H[Return answer with sources]
    end
    
    subgraph "External Services"
        I[Gemini API - Embeddings]
        J[Gemini API - Text Generation]
    end
    
    subgraph "Data Storage"
        K[(ChromaDB Vector Index)]
        L[Finance Handbook MD]
    end
    
    A --> B
    B --> C
    C --> I
    I --> C
    C --> K
    K --> D
    D --> E
    E --> F
    F --> J
    J --> F
    F --> G
    G --> H
    H --> A
    
    L -.indexed into.-> K
    
    style A fill:#e1f5ff
    style H fill:#e1f5ff
    style K fill:#fff4e1
    style L fill:#fff4e1
    style I fill:#ffe1f5
    style J fill:#ffe1f5
```

---

## Detailed Component Flow

```mermaid
graph TD
    subgraph "Phase 1: Index Building (One-time Setup)"
        P1[Download Finance Handbook]
        P2[Clean Markdown artifacts]
        P3[Split into 12 rules using regex]
        P4[Embed each rule with Gemini]
        P5[(Store in ChromaDB with cosine distance)]
        
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 --> P5
    end
    
    subgraph "Phase 2: Query Processing (Every Question)"
        Q1[Employee Question]
        Q2[Embed question with Gemini]
        Q3[Search ChromaDB for closest rules]
        Q4[Get top 5 passages with scores]
        Q5[Build prompt with passages]
        Q6[Send to Gemini for answer]
        Q7[Extract rule IDs from reply]
        Q8[Filter to only found IDs]
        Q9[Return answer + citations]
        
        Q1 --> Q2
        Q2 --> Q3
        Q3 --> Q4
        Q4 --> Q5
        Q5 --> Q6
        Q6 --> Q7
        Q7 --> Q8
        Q8 --> Q9
    end
    
    P5 -.used by.-> Q3
    
    style P1 fill:#e8f5e9
    style P5 fill:#fff9c4
    style Q1 fill:#e1f5ff
    style Q9 fill:#e1f5ff
    style Q3 fill:#fff9c4
```

---

## RAG Process: Step-by-Step Example

```mermaid
sequenceDiagram
    participant E as Employee
    participant H as Handler
    participant HS as Handbook Search
    participant G1 as Gemini (Embeddings)
    participant C as ChromaDB
    participant G2 as Gemini (Generation)
    
    Note over E,G2: Example: "What is my meal limit?"
    
    E->>H: Question: "What is my meal limit?"
    H->>HS: search("What is my meal limit?")
    
    HS->>G1: embed_question()
    Note over G1: Convert question to vector<br/>[0.23, 0.45, 0.12, ...]
    G1-->>HS: Question vector
    
    HS->>C: query(question_vector, n=5)
    Note over C: Cosine similarity search<br/>against 12 indexed rules
    C-->>HS: Top 5 matches with distances
    
    Note over HS: Convert distance to score<br/>score = 1 - distance
    HS-->>H: 5 passages (FIN-001: 0.71, ...)
    
    Note over H: Build context prompt:<br/>HANDBOOK PASSAGES:<br/>1. FIN-001 Meals<br/>Grade limits...<br/><br/>QUESTION: What is my meal limit?
    
    H->>G2: Generate answer with context
    Note over G2: Answer based ONLY on<br/>provided passages
    G2-->>H: Reply: "Your limit depends on grade (FIN-001)..."
    
    Note over H: Extract IDs from reply:<br/>Found: FIN-001<br/>Filter: Keep only if in passages
    
    H-->>E: Answer + Citation (FIN-001 only)
```

---

## Data Flow: Handbook to Answer

```mermaid
graph LR
    subgraph "1. Source Document"
        A[Finance Handbook<br/>finance-policy.md]
    end
    
    subgraph "2. Parsing"
        B[Rule FIN-001<br/>Title: Meals<br/>Text: Grade limits...]
        C[Rule FIN-003<br/>Title: Submission deadline<br/>Text: 30 days...]
        D[... 10 more rules]
    end
    
    subgraph "3. Embedding"
        E[Vector for FIN-001<br/>[0.12, 0.45, 0.23, ...]]
        F[Vector for FIN-003<br/>[0.67, 0.34, 0.89, ...]]
        G[... 10 more vectors]
    end
    
    subgraph "4. Storage"
        H[(ChromaDB Index<br/>12 rules<br/>768-dim vectors<br/>cosine similarity)]
    end
    
    subgraph "5. Query"
        I[Question Vector<br/>[0.15, 0.42, 0.19, ...]]
    end
    
    subgraph "6. Retrieval"
        J[Match: FIN-001<br/>Score: 0.71]
        K[Match: FIN-006<br/>Score: 0.45]
        L[... 3 more matches]
    end
    
    subgraph "7. Generation"
        M[Gemini receives:<br/>Question + 5 passages]
        N[Gemini generates:<br/>Answer citing FIN-001]
    end
    
    subgraph "8. Output"
        O[Filtered Answer<br/>+ Citations: FIN-001 only]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
    
    I --> H
    H --> J
    H --> K
    H --> L
    
    J --> M
    K --> M
    L --> M
    
    M --> N
    N --> O
    
    style A fill:#fff4e1
    style H fill:#fff9c4
    style I fill:#e1f5ff
    style O fill:#c8e6c9
```

---

## Module 2 Functions: What They Do

```mermaid
graph TB
    subgraph "build_index.py"
        F1[split_into_rules]
        F1_IN[Input: Handbook text]
        F1_OUT[Output: 12 rule dicts]
        
        F1_IN --> F1
        F1 --> F1_OUT
        
        Note1[Uses regex to find headings<br/>Slices text between headings<br/>Returns: rule_id, title, text, full_content]
        F1 -.-> Note1
    end
    
    subgraph "handbook_search.py: search"
        F2[search]
        F2_IN[Input: Question string]
        F2_OUT[Output: Top 5 passages with scores]
        
        F2_IN --> F2
        F2 --> F2_OUT
        
        Note2[1. Embed question<br/>2. Query ChromaDB<br/>3. Convert distance to score: 1 - distance<br/>4. Return sorted by relevance]
        F2 -.-> Note2
    end
    
    subgraph "handbook_search.py: found_rule_ids"
        F3[found_rule_ids]
        F3_IN[Input: Reply text + Passages]
        F3_OUT[Output: Filtered rule IDs]
        
        F3_IN --> F3
        F3 --> F3_OUT
        
        Note3[1. Create set from passages<br/>2. Find all IDs in reply with regex<br/>3. Keep only IDs in set<br/>4. Preserve first-mention order]
        F3 -.-> Note3
    end
    
    style F1 fill:#e8f5e9
    style F2 fill:#e1f5ff
    style F3 fill:#fff9c4
```

---

## Why RAG Instead of Plain AI?

```mermaid
graph TD
    subgraph "Without RAG (Module 1)"
        A1[Question: What is my meal limit?]
        A2[Gemini uses general knowledge]
        A3[Answer: Might be generic or wrong]
        A4[No verifiable source]
        
        A1 --> A2 --> A3 --> A4
        
        style A4 fill:#ffcdd2
    end
    
    subgraph "With RAG (Module 2)"
        B1[Question: What is my meal limit?]
        B2[Search company handbook]
        B3[Found: FIN-001 with Grade limits]
        B4[Gemini answers using FIN-001]
        B5[Answer: Grade 1: ₹1,500, Grade 2: ₹2,000, Grade 3: ₹2,500]
        B6[Citation: FIN-001 Meals]
        B7[Finance team can verify]
        
        B1 --> B2 --> B3 --> B4 --> B5 --> B6 --> B7
        
        style B7 fill:#c8e6c9
    end
    
    A4 -.Comparison.-> B7
```

---

## Key Concepts Explained

### 1. **Embeddings (Vectors)**
- Text converted to numbers that capture meaning
- Similar meanings = similar vectors
- Example: "meal limit" and "food expenses" have close vectors
- 768 dimensions from Gemini embeddings

### 2. **Cosine Similarity**
- Measures how similar two vectors are (0 to 1)
- 1 = identical direction (very similar)
- 0 = perpendicular (unrelated)
- ChromaDB uses cosine distance (we convert to similarity)

### 3. **Top-K Retrieval**
- K = 5 in our system
- Always return the 5 best matches
- Sorted by relevance (best first)

### 4. **Citation Filtering**
- Gemini might mention rules not in the search results
- Example: Reply says "FIN-099" but we only found FIN-001
- We filter to show only FIN-001 as a source
- Prevents hallucinated sources

---

## Technology Stack

```mermaid
graph TB
    subgraph "Frontend"
        UI[HTML/CSS/JS Chat Interface]
    end
    
    subgraph "Backend (Python)"
        API[FastAPI Server]
        HANDLER[handler.py - Orchestration]
        SEARCH[handbook_search.py - RAG Logic]
        BUILD[build_index.py - Index Builder]
    end
    
    subgraph "AI Services"
        GEMINI_EMB[Gemini Embeddings API<br/>gemini-embedding-2]
        GEMINI_GEN[Gemini Generation API<br/>gemini-3.5-flash-lite]
    end
    
    subgraph "Storage"
        CHROMA[(ChromaDB<br/>Vector Database)]
        HANDBOOK[Finance Handbook<br/>Markdown]
    end
    
    subgraph "Monitoring"
        LANGSMITH[LangSmith Tracing]
    end
    
    UI <--> API
    API <--> HANDLER
    HANDLER <--> SEARCH
    SEARCH <--> GEMINI_EMB
    HANDLER <--> GEMINI_GEN
    SEARCH <--> CHROMA
    BUILD --> CHROMA
    BUILD --> GEMINI_EMB
    HANDBOOK --> BUILD
    
    HANDLER -.traces to.-> LANGSMITH
    
    style GEMINI_EMB fill:#ffe1f5
    style GEMINI_GEN fill:#ffe1f5
    style CHROMA fill:#fff9c4
    style LANGSMITH fill:#e8eaf6
```

---

## Performance Characteristics

| Operation | Time | Notes |
|-----------|------|-------|
| Index Building | ~30s | One-time: 12 rules × embedding |
| Question Embedding | ~0.5s | Gemini API call |
| Vector Search | ~0.1s | ChromaDB lookup |
| Answer Generation | ~1s | Gemini API call |
| **Total per question** | **~2-3s** | Search + Generation |

---

## Security & Guardrails

```mermaid
graph TD
    A[User Question] --> B{Contains PII?}
    B -->|No| C[Process normally]
    B -->|Yes| D[Sanitize/Handle carefully]
    
    C --> E[Search Handbook]
    E --> F[Get top matches]
    F --> G{Score > 0.3?}
    
    G -->|Yes| H[Include in context]
    G -->|No| I[Exclude low-quality match]
    
    H --> J[Generate answer]
    J --> K[Extract rule IDs]
    K --> L{ID in search results?}
    
    L -->|Yes| M[Include in citations]
    L -->|No| N[Filter out hallucinated ID]
    
    M --> O[Return verified answer]
    N --> O
    
    style N fill:#ffcdd2
    style M fill:#c8e6c9
    style O fill:#c8e6c9
```

---

## Comparison: Before and After Module 2

| Aspect | Module 1 (No RAG) | Module 2 (With RAG) |
|--------|-------------------|---------------------|
| **Knowledge Source** | Gemini's training data | Company handbook |
| **Accuracy** | May be generic | Specific to FinWorks |
| **Verification** | Cannot verify source | Rule ID + text shown |
| **Citations** | None | FIN-001, FIN-003, etc. |
| **Updates** | Requires model retraining | Update handbook + rebuild index |
| **Hallucinations** | Possible | Filtered out |
| **Finance team trust** | Low | High (can check sources) |

---

## Future Enhancements (Out of Scope for Module 2)

1. **Hybrid Search**: Combine vector similarity with keyword matching
2. **Re-ranking**: Use a second model to re-order the top 5 results
3. **Contextual Embeddings**: Include employee metadata (grade, department) in search
4. **Multi-document**: Index travel policy, HR policy, etc.
5. **Conversation Memory**: Use previous Q&A to improve follow-up questions
6. **Admin UI**: Browse rules, see search performance metrics

---

**This architecture enables FinnacleDesk to give accurate, verifiable answers grounded in the company's official finance policy.**
