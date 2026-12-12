import requests
import re

def get_semantic_scholar_data(doi):
    """
    Fetch extra data (abstract/tldr) from Semantic Scholar API using DOI.
    """
    if doi == "No DOI":
        return None
    
    url = f"https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}"
    params = {
        "fields": "title,abstract,tldr,authors"
    }
    
    try:
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception:
        pass  # Agar error aaye toh ignore karo
    return None


def search_papers(query, limit=5):
    """
    Search research papers on Crossref API and enrich missing data.
    """
    url = "https://api.crossref.org/works"
    
    params = {
        "query": query,
        "rows": limit,
        "mailto": "malikkhadija927@gmail.com",
        "filter": "has-abstract:true" 
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        items = data.get("message", {}).get("items", [])
        
        papers = []
        for item in items:
            # --- Title ---
            title_list = item.get("title", ["No Title"])
            title = title_list[0] if title_list else "No Title"
            
            # --- Authors from Crossref ---
            authors = []
            for author in item.get("author", []):
                name = f"{author.get('given', '')} {author.get('family', '')}".strip()
                if name:
                    authors.append(name)
            
            # --- DOI ---
            doi = item.get("DOI", "No DOI")
            link = f"https://doi.org/{doi}" if doi != "No DOI" else "No Link"
            
            # --- Year ---
            year = "Unknown"
            for date_key in ["published-print", "published-online", "created"]:
                if date_key in item and "date-parts" in item[date_key]:
                    year = item[date_key]["date-parts"][0][0]
                    break
            
            # --- Abstract from Crossref ---
            abstract = item.get("abstract", "")
            if abstract:
                abstract = re.sub('<[^<]+?>', '', abstract)  # HTML tags hatao
            
            # --- Agar authors ya abstract missing hai, Semantic Scholar se try karo ---
            if (not authors or not abstract) and doi != "No DOI":
                ss_data = get_semantic_scholar_data(doi)
                if ss_data:
                    # Agar authors khali hain, SS se lo
                    if not authors and ss_data.get("authors"):
                        authors = [a["name"] for a in ss_data["authors"]]
                    
                    # Agar abstract khali hai, SS ka tldr ya abstract use karo
                    if not abstract:
                        if ss_data.get("tldr") and ss_data["tldr"].get("text"):
                            abstract = "🤖 AI Summary: " + ss_data["tldr"]["text"]
                        elif ss_data.get("abstract"):
                            abstract = ss_data["abstract"]
            
            # --- Fallback ---
            if not abstract:
                abstract = "Abstract not available for this paper."
            if not authors:
                authors = ["Author information not available."]
            
            # --- Open Access (approximation) aur Publisher ---
            open_access = item.get("is-referenced-by-count", 0) > 0  # approx
            publisher = item.get("publisher", "Unknown")
            
            paper = {
                "title": title,
                "publication_year": year,
                "cited_by_count": item.get("is-referenced-by-count", 0),
                "doi": doi,
                "link": link,
                "authors": authors,
                "abstract": abstract,
                "open_access": open_access,     # <-- Naya field
                "publisher": publisher          # <-- Naya field
            }
            papers.append(paper)
        
        return papers
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return []


# --- SMART SEARCH SUGGESTIONS ---
def get_search_suggestions(query, limit=5):
    """
    Query ke mutabiq related research topics suggest karein.
    """
    url = "https://api.crossref.org/works"
    params = {
        "query": query,
        "rows": 20,
        "mailto": "malikkhadija927@gmail.com",
        "select": "title"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        items = data.get("message", {}).get("items", [])
        
        suggestions = set()
        query_lower = query.lower()
        
        for item in items:
            titles = item.get("title", [])
            if titles:
                title = titles[0]
                if query_lower in title.lower():
                    clean_title = re.sub(r'\s+', ' ', title).strip()
                    if len(clean_title) < 60:
                        suggestions.add(clean_title)
        
        return list(suggestions)[:limit]
    except Exception as e:
        print(f"Error fetching suggestions: {e}")
        return []