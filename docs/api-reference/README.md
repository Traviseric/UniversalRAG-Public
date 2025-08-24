# UniversalRAG API Reference

Base URL: `https://api.universalrag.io`

All requests require authentication via the `Authorization` header:
```
Authorization: Bearer YOUR_API_KEY
```

## Endpoints

### Query

`POST /v1/query`

Execute a RAG query against your knowledge base.

**Request Body:**
```json
{
  "query": "How do I reset my password?",
  "domain": "customer-support",
  "context": {
    "user_tier": "premium",
    "product": "enterprise"
  },
  "options": {
    "max_results": 5,
    "min_confidence": 0.7,
    "include_sources": true
  }
}
```

**Response:**
```json
{
  "answer": "To reset your password: 1) Visit /account/settings...",
  "confidence": 0.94,
  "sources": [
    {
      "document_id": "faq_passwords_v3",
      "title": "Password Reset Guide",
      "excerpt": "To reset your password, navigate to...",
      "similarity_score": 0.96,
      "metadata": {
        "section": "account_management",
        "last_updated": "2024-01-15T10:30:00Z"
      }
    }
  ],
  "query_id": "qry_1234567890",
  "processing_time_ms": 47,
  "tokens_used": 23
}
```

### Batch Query

`POST /v1/batch-query`

Process multiple queries simultaneously.

**Request Body:**
```json
{
  "queries": [
    {
      "id": "q1",
      "query": "How do I reset my password?",
      "domain": "customer-support"
    },
    {
      "id": "q2", 
      "query": "What are the pricing tiers?",
      "domain": "sales"
    }
  ],
  "options": {
    "max_concurrent": 5
  }
}
```

### Document Management

#### Upload Document
`POST /v1/documents`

**Request Body:**
```json
{
  "title": "User Guide v3.1",
  "content": "This guide covers...",
  "domain": "customer-support",
  "metadata": {
    "version": "3.1",
    "section": "getting_started",
    "tags": ["guide", "setup"]
  }
}
```

#### Update Document
`PUT /v1/documents/{document_id}`

#### Delete Document  
`DELETE /v1/documents/{document_id}`

#### List Documents
`GET /v1/documents?domain=customer-support&limit=50`

### Analytics

#### Query Analytics
`GET /v1/analytics/queries?start_date=2024-01-01&end_date=2024-01-31`

**Response:**
```json
{
  "total_queries": 15420,
  "avg_response_time_ms": 52,
  "avg_confidence": 0.89,
  "top_domains": [
    {"domain": "customer-support", "count": 8900},
    {"domain": "sales", "count": 3200}
  ],
  "daily_metrics": [
    {
      "date": "2024-01-01",
      "queries": 450,
      "avg_confidence": 0.91
    }
  ]
}
```

### System Status

#### Health Check
`GET /v1/health`

**Response:**
```json
{
  "status": "healthy",
  "version": "1.2.3",
  "uptime_seconds": 86400,
  "services": {
    "vector_db": "healthy",
    "llm_provider": "healthy",
    "cache": "healthy"
  }
}
```

## Error Responses

All errors return a consistent format:

```json
{
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "API rate limit exceeded",
    "details": {
      "retry_after_ms": 1000,
      "current_usage": 150,
      "limit": 100
    }
  }
}
```

### Error Codes

- `UNAUTHORIZED` - Invalid or missing API key
- `RATE_LIMIT_EXCEEDED` - Too many requests
- `QUERY_TOO_LONG` - Query exceeds maximum length
- `NO_RESULTS_FOUND` - No relevant documents found
- `INVALID_DOMAIN` - Domain not configured
- `SERVICE_UNAVAILABLE` - Temporary service outage

## Rate Limits

| Tier | Requests/min | Requests/day | Concurrent |
|------|--------------|--------------|------------|
| Starter | 100 | 10,000 | 5 |
| Pro | 1,000 | 100,000 | 25 |  
| Enterprise | 10,000 | 1,000,000 | 100 |

## SDKs

- **JavaScript/Node.js**: `npm install @universalrag/client`
- **Python**: `pip install universalrag-client`
- **Go**: `go get github.com/universalrag/go-client`
- **REST**: Direct HTTP API calls