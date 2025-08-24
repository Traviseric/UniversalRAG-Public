/**
 * Customer Support Bot Integration Example
 * 
 * This example shows how to integrate UniversalRAG with a customer support system
 * to provide intelligent, context-aware responses to customer inquiries.
 */

const { UniversalRAG } = require('@universalrag/client');
const express = require('express');

// Initialize UniversalRAG client
const rag = new UniversalRAG({
  apiKey: process.env.UNIVERSALRAG_API_KEY,
  domain: 'customer-support',
  endpoint: 'https://api.universalrag.io'
});

const app = express();
app.use(express.json());

// Support ticket handler
app.post('/api/support/query', async (req, res) => {
  try {
    const { 
      query, 
      user_id, 
      user_tier = 'basic',
      product_version,
      ticket_priority = 'normal'
    } = req.body;

    // Query UniversalRAG with customer context
    const response = await rag.query(query, {
      context: {
        user_tier,
        product_version,
        ticket_priority,
        user_id
      },
      options: {
        max_results: 3,
        min_confidence: 0.75,
        include_sources: true,
        response_style: 'helpful_professional'
      }
    });

    // Enhanced response for different confidence levels
    let enhancedResponse = {
      answer: response.answer,
      confidence: response.confidence,
      sources: response.sources,
      recommendations: []
    };

    // Add escalation recommendations for low confidence
    if (response.confidence < 0.8) {
      enhancedResponse.recommendations.push({
        type: 'escalate',
        message: 'This query might benefit from human agent review',
        priority: ticket_priority === 'high' ? 'immediate' : 'standard'
      });
    }

    // Add follow-up suggestions for high confidence
    if (response.confidence > 0.9) {
      enhancedResponse.recommendations.push({
        type: 'follow_up',
        message: 'Was this helpful? You might also be interested in:',
        related_topics: await getRelatedTopics(query, user_tier)
      });
    }

    res.json({
      success: true,
      data: enhancedResponse,
      processing_time_ms: response.processing_time_ms
    });

  } catch (error) {
    console.error('Support query error:', error);
    
    if (error.code === 'NO_RESULTS_FOUND') {
      res.json({
        success: true,
        data: {
          answer: "I couldn't find a specific answer to your question. Let me connect you with a human agent who can help.",
          confidence: 0,
          sources: [],
          recommendations: [{
            type: 'escalate',
            message: 'Connecting to human agent',
            priority: 'immediate'
          }]
        }
      });
    } else {
      res.status(500).json({
        success: false,
        error: 'Internal server error'
      });
    }
  }
});

// Auto-categorization endpoint
app.post('/api/support/categorize', async (req, res) => {
  try {
    const { ticket_content } = req.body;
    
    const response = await rag.query(
      `Categorize this support request: "${ticket_content}"`, 
      {
        context: { 
          task: 'categorization',
          categories: [
            'account_billing',
            'technical_issue', 
            'feature_request',
            'bug_report',
            'general_inquiry'
          ]
        },
        options: {
          response_style: 'structured_classification'
        }
      }
    );

    res.json({
      success: true,
      category: extractCategory(response.answer),
      confidence: response.confidence,
      suggested_tags: extractTags(response.answer)
    });

  } catch (error) {
    console.error('Categorization error:', error);
    res.status(500).json({
      success: false,
      error: 'Categorization failed'
    });
  }
});

// Knowledge base search for agents
app.get('/api/support/search', async (req, res) => {
  try {
    const { q: query, category, user_tier } = req.query;
    
    const response = await rag.query(query, {
      context: {
        user_tier: user_tier || 'all',
        search_mode: 'agent_assist'
      },
      filters: category ? { category } : {},
      options: {
        max_results: 8,
        min_confidence: 0.6,
        include_sources: true,
        response_style: 'comprehensive_agent'
      }
    });

    res.json({
      success: true,
      results: response.sources.map(source => ({
        title: source.title,
        excerpt: source.excerpt,
        document_id: source.document_id,
        relevance: source.similarity_score,
        section: source.metadata.section,
        last_updated: source.metadata.last_updated
      })),
      suggested_response: response.answer,
      total_results: response.sources.length
    });

  } catch (error) {
    console.error('Search error:', error);
    res.status(500).json({
      success: false,
      error: 'Search failed'
    });
  }
});

// Helper functions
async function getRelatedTopics(query, userTier) {
  try {
    const response = await rag.query(
      `What topics are related to: "${query}"?`,
      {
        context: { 
          task: 'related_topics', 
          user_tier: userTier 
        },
        options: { 
          max_results: 3,
          response_style: 'topic_suggestions'
        }
      }
    );
    return extractTopics(response.answer);
  } catch {
    return [];
  }
}

function extractCategory(response) {
  // Extract structured category from response
  const categoryMatch = response.match(/Category: (\w+)/i);
  return categoryMatch ? categoryMatch[1] : 'general_inquiry';
}

function extractTags(response) {
  // Extract suggested tags from response
  const tagsMatch = response.match(/Tags: (.*)/i);
  return tagsMatch ? tagsMatch[1].split(',').map(tag => tag.trim()) : [];
}

function extractTopics(response) {
  // Extract related topics from response
  const lines = response.split('\n').filter(line => line.startsWith('- '));
  return lines.map(line => line.substring(2).trim()).slice(0, 3);
}

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Customer Support Bot running on port ${PORT}`);
  console.log('UniversalRAG integration active');
});

module.exports = app;