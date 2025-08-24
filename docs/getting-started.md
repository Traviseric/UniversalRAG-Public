# Getting Started with UniversalRAG

## Installation

### Node.js/JavaScript
```bash
npm install @universalrag/client
```

### Python
```bash
pip install universalrag-client
```

### Go
```bash
go get github.com/universalrag/go-client
```

## Authentication

All API requests require authentication using an API key:

```javascript
const rag = new UniversalRAG({
  apiKey: process.env.UNIVERSALRAG_API_KEY,
  endpoint: 'https://api.universalrag.io'
});
```

## Basic Usage

### Simple Query
```javascript
const response = await rag.query("What are the system requirements?");
console.log(response.answer);
console.log(response.confidence); // 0.94
console.log(response.sources); // Array of source documents
```

### Domain-Specific Configuration
```javascript
const customerSupportRAG = new UniversalRAG({
  apiKey: process.env.API_KEY,
  domain: 'customer-support',
  knowledge_base: 'support-docs-v3'
});

const response = await customerSupportRAG.query(
  "How do I upgrade my account?",
  {
    context: { 
      user_tier: 'basic',
      account_age_days: 30 
    },
    filters: {
      document_types: ['faq', 'user_guide'],
      freshness: 'last_6_months'
    }
  }
);
```

### Batch Processing
```javascript
const queries = [
  "How do I reset my password?",
  "What are the pricing tiers?", 
  "How do I cancel my subscription?"
];

const responses = await rag.batchQuery(queries, {
  domain: 'customer-support',
  max_concurrent: 5
});
```

## Response Format

All queries return a standardized response:

```typescript
interface RAGResponse {
  answer: string;           // Generated response
  confidence: number;       // 0-1 confidence score
  sources: Source[];        // Source documents used
  query_id: string;         // Unique query identifier
  processing_time_ms: number; // Response time
  tokens_used: number;      // Token consumption
}

interface Source {
  document_id: string;
  title: string;
  excerpt: string;
  similarity_score: number;
  metadata: Record<string, any>;
}
```

## Error Handling

```javascript
try {
  const response = await rag.query("complex query");
  return response.answer;
} catch (error) {
  if (error.code === 'RATE_LIMIT_EXCEEDED') {
    // Handle rate limiting
    await sleep(error.retry_after_ms);
    return await rag.query("complex query");
  }
  
  if (error.code === 'NO_RESULTS_FOUND') {
    // Handle no matches
    return "I couldn't find relevant information for that query.";
  }
  
  throw error; // Re-throw unexpected errors
}
```

## Advanced Configuration

### Custom Embeddings
```javascript
const rag = new UniversalRAG({
  apiKey: process.env.API_KEY,
  embedding_model: 'text-embedding-3-large',
  embedding_dimensions: 3072,
  similarity_threshold: 0.7
});
```

### Caching Strategy
```javascript
const rag = new UniversalRAG({
  apiKey: process.env.API_KEY,
  cache: {
    enabled: true,
    ttl_seconds: 3600,
    max_entries: 10000
  }
});
```

### Monitoring and Observability
```javascript
const rag = new UniversalRAG({
  apiKey: process.env.API_KEY,
  telemetry: {
    enabled: true,
    trace_queries: true,
    log_level: 'info'
  }
});

// Query with custom metadata for tracking
const response = await rag.query("user question", {
  metadata: {
    user_id: 'user_123',
    session_id: 'session_456',
    feature: 'chat_support'
  }
});
```

## Next Steps

- **[API Reference](./api-reference/)** - Complete API documentation
- **[Integration Guides](./integrations/)** - Platform-specific setup
- **[Domain Adapters](./domain-adapters/)** - Specialized configurations
- **[Best Practices](./best-practices.md)** - Optimization tips