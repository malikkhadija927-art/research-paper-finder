import requests
import re
from collections import Counter

def get_related_topics(query, limit=8):
    """
    Fetch related common research topics based on the query.
    """
    url = "https://api.crossref.org/works"
    params = {
        "query": query,
        "rows": 30,  # Fetch 30 titles
        "select": "title",
        "mailto": "malikkhadija927@gmail.com"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        items = data.get("message", {}).get("items", [])
        
        all_words = []
        # Common words that are not topics (stop words)
        stop_words = {'the', 'and', 'for', 'with', 'from', 'using', 'based', 'this', 'that', 'study', 'analysis', 'research', 'paper', 'review', 'novel', 'approach', 'method', 'system', 'data', 'learning', 'model', 'models', 'results', 'new', 'towards', 'application', 'applications'}
        
        for item in items:
            title = item.get("title", [""])[0]
            # Extract words from title (4 letters or more)
            words = re.findall(r'\b[a-zA-Z]{4,}\b', title.lower())
            for w in words:
                if w not in stop_words and w != query.lower():
                    all_words.append(w.capitalize())
        
        # Find most frequently occurring words
        counter = Counter(all_words)
        return [word for word, count in counter.most_common(limit)]
    except Exception as e:
        print(f"Error fetching topics: {e}")
        return []