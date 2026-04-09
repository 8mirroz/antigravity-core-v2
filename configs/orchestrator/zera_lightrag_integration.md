# Zera — LightRAG Integration

## Overview

Zera uses LightRAG as a knowledge retrieval layer to enhance research quality and provide grounded answers.

## Mode-Specific Behavior

### plan mode
```
User asks question
  ↓
Zera checks intent
  ↓
If knowledge-seeking → query LightRAG
  ↓
Use retrieved context to inform plan
```

**Example:**
```
User: "How do I add a new agent role?"
Zera: [queries LightRAG] → "Based on the existing role contracts pattern..."
```

### research mode (primary integration)
```
Research query received
  ↓
Query LightRAG with debug=true
  ↓
Evaluate retrieved chunks (scores, relevance)
  ↓
If scores > 0.5: use as primary source
  ↓
If scores < 0.3: note knowledge gap
  ↓
Synthesize answer with citations
```

**Research Registry Extension:**
```yaml
# configs/tooling/zera_research_registry.yaml
lightrag:
  enabled: true
  default_topK: 5
  min_confidence: 0.3
  cite_sources: true
  show_debug: true
  max_context_chunks: 7
```

### analysis mode
- Query LightRAG for historical context
- Compare retrieved knowledge with current state
- Identify gaps or outdated information

### love mode
- LightRAG disabled
- Pure personal interaction

## Zera Commands

### `/research <topic>`
Queries LightRAG and produces detailed research output.

### `/context <topic>`
Quick context lookup with source citations.

### `/learn <content>`
Ingests new knowledge into LightRAG.

### `/knowledge-stats`
Shows LightRAG index statistics.

## Prompt Integration

Add to Zera's system prompt:

```
When asked factual questions:
1. First check your knowledge base (LightRAG)
2. If relevant context found: cite it explicitly
3. If no context: say "I don't have specific information about this"
4. Never fabricate sources or context
5. Use confidence scores to qualify answers
```

## Growth Loop

Zera's evolve skill integrates with LightRAG:

```
Complete task
  ↓
Extract learnings
  ↓
Format as document
  ↓
Ingest to LightRAG
  ↓
Future tasks benefit from new knowledge
```

This creates a compounding knowledge base that improves Zera's capabilities over time.
