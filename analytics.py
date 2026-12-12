from collections import Counter
import re

def analyze_research_gaps(papers):
    """
    Analyze the dataset of papers:
    - Year-wise distribution
    - Common keywords (topics)
    - Citation statistics
    """
    if not papers:
        return None
    
    # Year-wise count
    years = [str(p.get('publication_year', 'Unknown')) for p in papers]
    year_counts = Counter(years)
    
    # Extract keywords from titles
    all_words = []
    stop_words = {'the', 'and', 'for', 'with', 'from', 'using', 'based', 'this', 'that', 'study', 'analysis', 'research', 'paper', 'review', 'novel', 'approach', 'method', 'system', 'data', 'learning', 'model', 'models', 'results', 'new', 'towards', 'application', 'applications', 'using', 'can', 'are', 'was', 'were'}
    
    for p in papers:
        title = p.get('title', '')
        words = re.findall(r'\b[a-zA-Z]{4,}\b', title.lower())
        for w in words:
            if w not in stop_words:
                all_words.append(w.capitalize())
    
    keyword_counts = Counter(all_words)
    top_keywords = keyword_counts.most_common(10)
    
    # Citation statistics
    citations = [p.get('cited_by_count', 0) for p in papers]
    avg_citations = sum(citations) / len(citations) if citations else 0
    max_citations = max(citations) if citations else 0
    
    return {
        "total_papers": len(papers),
        "year_counts": dict(sorted(year_counts.items())),
        "top_keywords": top_keywords,
        "avg_citations": round(avg_citations, 1),
        "max_citations": max_citations
    }