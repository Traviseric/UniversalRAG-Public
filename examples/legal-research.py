"""
Legal Research Platform Integration Example

This example demonstrates how to integrate UniversalRAG with a legal research
platform for intelligent case law search and citation analysis.
"""

import os
import asyncio
from typing import List, Dict, Optional
from universalrag import UniversalRAG, RAGResponse

class LegalResearchEngine:
    def __init__(self, api_key: str):
        self.rag = UniversalRAG(
            api_key=api_key,
            domain='legal',
            endpoint='https://api.universalrag.io'
        )
    
    async def search_case_law(
        self, 
        query: str, 
        jurisdiction: str = 'federal',
        year_range: Optional[tuple] = None,
        court_level: Optional[str] = None
    ) -> Dict:
        """
        Search case law with jurisdiction and temporal filtering
        """
        context = {
            'jurisdiction': jurisdiction,
            'search_type': 'case_law',
            'citation_format': 'bluebook'
        }
        
        if year_range:
            context['year_range'] = {
                'start': year_range[0],
                'end': year_range[1]
            }
        
        if court_level:
            context['court_level'] = court_level
        
        try:
            response = await self.rag.query(
                query,
                context=context,
                options={
                    'max_results': 10,
                    'min_confidence': 0.75,
                    'include_sources': True,
                    'response_style': 'legal_analysis'
                }
            )
            
            return {
                'analysis': response.answer,
                'confidence': response.confidence,
                'cases': self._extract_cases(response.sources),
                'citations': self._extract_citations(response.answer),
                'legal_principles': self._extract_principles(response.answer),
                'query_id': response.query_id
            }
            
        except Exception as e:
            if e.code == 'NO_RESULTS_FOUND':
                return {
                    'analysis': f"No relevant case law found for '{query}' in {jurisdiction} jurisdiction.",
                    'confidence': 0,
                    'cases': [],
                    'citations': [],
                    'legal_principles': [],
                    'suggestions': [
                        'Try broadening your search terms',
                        'Consider searching in different jurisdictions',
                        'Check for alternative legal concepts'
                    ]
                }
            raise e
    
    async def analyze_contract_clause(
        self, 
        clause_text: str, 
        contract_type: str,
        analysis_type: str = 'enforceability'
    ) -> Dict:
        """
        Analyze contract clauses for various legal aspects
        """
        query = f"Analyze this {contract_type} clause for {analysis_type}: {clause_text}"
        
        response = await self.rag.query(
            query,
            context={
                'contract_type': contract_type,
                'analysis_type': analysis_type,
                'jurisdiction': 'us_general'
            },
            options={
                'response_style': 'contract_analysis',
                'max_results': 5,
                'include_sources': True
            }
        )
        
        return {
            'analysis': response.answer,
            'risk_level': self._assess_risk_level(response.answer),
            'recommendations': self._extract_recommendations(response.answer),
            'precedents': self._extract_cases(response.sources),
            'confidence': response.confidence
        }
    
    async def research_legal_concept(
        self, 
        concept: str, 
        context_area: str = 'general'
    ) -> Dict:
        """
        Research legal concepts with comprehensive analysis
        """
        query = f"Explain the legal concept of '{concept}' in {context_area} law"
        
        response = await self.rag.query(
            query,
            context={
                'legal_area': context_area,
                'explanation_level': 'comprehensive',
                'include_examples': True
            },
            options={
                'response_style': 'educational',
                'max_results': 8,
                'include_sources': True
            }
        )
        
        return {
            'definition': self._extract_definition(response.answer),
            'explanation': response.answer,
            'key_elements': self._extract_key_elements(response.answer),
            'related_concepts': self._extract_related_concepts(response.answer),
            'case_examples': self._extract_cases(response.sources),
            'jurisdictional_variations': self._extract_variations(response.answer)
        }
    
    async def compliance_check(
        self, 
        document_text: str, 
        regulation: str,
        industry: str
    ) -> Dict:
        """
        Check document compliance against specific regulations
        """
        query = f"Check compliance of this document against {regulation} for {industry} industry: {document_text[:1000]}..."
        
        response = await self.rag.query(
            query,
            context={
                'regulation': regulation,
                'industry': industry,
                'compliance_check': True
            },
            options={
                'response_style': 'compliance_audit',
                'max_results': 6,
                'include_sources': True
            }
        )
        
        return {
            'compliance_status': self._extract_compliance_status(response.answer),
            'violations': self._extract_violations(response.answer),
            'recommendations': self._extract_recommendations(response.answer),
            'regulatory_references': self._extract_cases(response.sources),
            'risk_assessment': self._assess_compliance_risk(response.answer)
        }
    
    # Helper methods for extracting structured data
    def _extract_cases(self, sources: List) -> List[Dict]:
        """Extract case information from sources"""
        cases = []
        for source in sources:
            if 'case' in source.metadata.get('document_type', '').lower():
                cases.append({
                    'case_name': source.title,
                    'citation': source.metadata.get('citation', ''),
                    'court': source.metadata.get('court', ''),
                    'year': source.metadata.get('year', ''),
                    'relevance': source.similarity_score,
                    'key_excerpt': source.excerpt
                })
        return cases
    
    def _extract_citations(self, text: str) -> List[str]:
        """Extract legal citations from text"""
        import re
        # Simplified citation pattern - would be more complex in practice
        citation_pattern = r'\d+\s+[A-Za-z\.]+\s+\d+'
        return re.findall(citation_pattern, text)
    
    def _extract_principles(self, text: str) -> List[str]:
        """Extract legal principles from analysis"""
        # Extract sentences that contain legal principles
        import re
        principle_indicators = ['principle', 'rule', 'doctrine', 'standard', 'test']
        sentences = text.split('.')
        principles = []
        
        for sentence in sentences:
            if any(indicator in sentence.lower() for indicator in principle_indicators):
                principles.append(sentence.strip())
        
        return principles[:5]  # Return top 5
    
    def _extract_definition(self, text: str) -> str:
        """Extract definition from explanation"""
        # Look for definition patterns
        lines = text.split('\n')
        for line in lines:
            if 'is defined as' in line.lower() or 'refers to' in line.lower():
                return line.strip()
        return lines[0] if lines else ""
    
    def _extract_key_elements(self, text: str) -> List[str]:
        """Extract key elements from explanation"""
        import re
        # Look for numbered or bulleted lists
        elements = re.findall(r'(?:^|\n)\s*(?:\d+\.|\-|\*)\s*([^\n]+)', text)
        return elements[:6]
    
    def _extract_related_concepts(self, text: str) -> List[str]:
        """Extract related legal concepts"""
        # Simplified extraction - would use more sophisticated NLP
        import re
        concept_pattern = r'related to|similar to|see also|cf\.|compare'
        related_sections = re.split(concept_pattern, text, flags=re.IGNORECASE)
        
        concepts = []
        for section in related_sections[1:]:  # Skip first section
            words = section.split()[:10]  # First 10 words
            concept = ' '.join(words).strip(' .,;')
            if concept:
                concepts.append(concept)
        
        return concepts[:4]
    
    def _assess_risk_level(self, analysis: str) -> str:
        """Assess risk level from contract analysis"""
        risk_indicators = {
            'high': ['unenforceable', 'void', 'illegal', 'problematic', 'risky'],
            'medium': ['unclear', 'ambiguous', 'depends', 'varies', 'caution'],
            'low': ['enforceable', 'valid', 'standard', 'acceptable', 'safe']
        }
        
        analysis_lower = analysis.lower()
        
        for level, indicators in risk_indicators.items():
            if any(indicator in analysis_lower for indicator in indicators):
                return level
        
        return 'medium'  # Default
    
    def _extract_recommendations(self, text: str) -> List[str]:
        """Extract recommendations from analysis"""
        import re
        rec_pattern = r'(?:recommend|suggest|advise|should|ought to)[^\.]*\.'
        recommendations = re.findall(rec_pattern, text, re.IGNORECASE)
        return recommendations[:5]
    
    def _extract_compliance_status(self, text: str) -> str:
        """Extract compliance status"""
        text_lower = text.lower()
        if any(word in text_lower for word in ['compliant', 'meets requirements', 'satisfies']):
            return 'compliant'
        elif any(word in text_lower for word in ['non-compliant', 'violates', 'fails to meet']):
            return 'non-compliant'
        else:
            return 'unclear'
    
    def _extract_violations(self, text: str) -> List[str]:
        """Extract specific violations"""
        import re
        violation_pattern = r'violat[es|ion]([^\.]*)\.'
        violations = re.findall(violation_pattern, text, re.IGNORECASE)
        return violations
    
    def _assess_compliance_risk(self, text: str) -> Dict:
        """Assess compliance risk"""
        return {
            'level': self._assess_risk_level(text),
            'factors': self._extract_risk_factors(text),
            'mitigation': self._extract_recommendations(text)
        }
    
    def _extract_risk_factors(self, text: str) -> List[str]:
        """Extract risk factors"""
        import re
        risk_pattern = r'risk[^\.]*\.'
        factors = re.findall(risk_pattern, text, re.IGNORECASE)
        return factors[:3]
    
    def _extract_variations(self, text: str) -> List[str]:
        """Extract jurisdictional variations"""
        import re
        jurisdiction_pattern = r'(?:in|under) ([A-Z][a-z]+ (?:law|jurisdiction|code))'
        variations = re.findall(jurisdiction_pattern, text)
        return variations

# Example usage
async def main():
    # Initialize the legal research engine
    legal_engine = LegalResearchEngine(api_key=os.getenv('UNIVERSALRAG_API_KEY'))
    
    # Search for case law on contract breaches
    print("=== Case Law Search ===")
    breach_results = await legal_engine.search_case_law(
        "material breach of contract remedies",
        jurisdiction="federal",
        year_range=(2020, 2024)
    )
    
    print(f"Analysis: {breach_results['analysis'][:200]}...")
    print(f"Found {len(breach_results['cases'])} relevant cases")
    
    # Analyze a contract clause
    print("\n=== Contract Analysis ===")
    clause = "Party A may terminate this agreement at any time without cause with 30 days written notice."
    clause_analysis = await legal_engine.analyze_contract_clause(
        clause,
        contract_type="service_agreement", 
        analysis_type="enforceability"
    )
    
    print(f"Risk Level: {clause_analysis['risk_level']}")
    print(f"Analysis: {clause_analysis['analysis'][:200]}...")
    
    # Research a legal concept
    print("\n=== Legal Concept Research ===")
    concept_research = await legal_engine.research_legal_concept(
        "promissory estoppel",
        context_area="contract_law"
    )
    
    print(f"Definition: {concept_research['definition']}")
    print(f"Key Elements: {len(concept_research['key_elements'])} identified")

if __name__ == "__main__":
    asyncio.run(main())