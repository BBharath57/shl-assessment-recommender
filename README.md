---
title: SHL Assessment Recommender
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: docker
pinned: false
---

# SHL Conversational Assessment Recommender

A conversational AI system for recommending SHL assessments using hybrid retrieval, reranking, conversational refinement, and grounded comparison generation.

The system supports:
- Conversational hiring-assessment recommendations
- Multi-turn refinement
- Clarification handling
- Assessment comparisons
- Grounded recommendation synthesis
- Stateless conversation orchestration

---

# API Endpoints

## Health Check

GET `/health`

### Example Response

```json
{
  "status": "ok"
}
```

---

## Chat Endpoint

POST `/chat`

### Example Request

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hire Java backend engineers"
    }
  ]
}
```

### Example Response

```json
{
  "reply": "Recommended SHL assessments for Java backend engineers.",
  "recommendations": [
    {
      "name": "Java 8 (New)",
      "url": "https://www.shl.com/products/product-catalog/view/java-8-new/",
      "test_type": "Knowledge & Skills"
    }
  ],
  "end_of_conversation": false
}
```

---

# Features

- Hybrid retrieval using FAISS + BM25
- Semantic similarity search
- Rule-based reranking
- Conversational refinement support
- Grounded comparison generation
- Safe fallback handling
- Graceful refusal handling
- Stable response schema
- Swagger API documentation

---

# Retrieval Architecture

The system uses:

1. Sentence Transformers embeddings
2. FAISS semantic retrieval
3. BM25 lexical retrieval
4. Hybrid score fusion
5. Rule-based reranking
6. Grounded response synthesis using Groq LLM

---

# Conversational Capabilities

The system supports:

- Clarification questions
- Multi-turn recommendation refinement
- Comparison between SHL assessments
- Stateless context accumulation
- Context-aware follow-up handling
- Graceful fallback responses

---

# Example Supported Queries

- "Hire Java backend engineers"
- "Add communication and stakeholder management skills"
- "I want candidates with 5+ years of experience"
- "Compare OPQ and MQM5"
- "Add personality assessments too"
- "Hire graduate financial analysts"

---

# Evaluation Areas

The system was evaluated for:

- Retrieval relevance
- Recommendation grounding
- Conversational refinement
- Comparison quality
- Edge-case robustness
- Response schema stability

---

# Tech Stack

- FastAPI
- Sentence Transformers
- FAISS
- BM25
- Groq API
- Docker
- HuggingFace Spaces

---

# Running Locally

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Start API

```bash
uvicorn app.main:app --reload
```

## Open Swagger Docs

```text
http://127.0.0.1:8000/docs
```

---

# Deployment

The application is containerized using Docker and deployed on HuggingFace Spaces.

---

# Notes

- Recommendations are grounded strictly in SHL catalog data.
- The deployment may experience brief cold-start delays after inactivity due to free-tier hosting limitations.
- The system avoids hallucinated assessments and gracefully handles unsupported requests.