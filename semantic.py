from sentence_transformers import SentenceTransformer, util
import re

# Load the model (It will download on first run, may take some time)
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_similarity_score(query, text):
    """Calculate similarity score (0-1) between query and paper abstract."""
    if not text or text == "Abstract not available for this paper.":
        return 0.0
        
    # Encode query and text
    query_emb = model.encode(query, convert_to_tensor=True)
    text_emb = model.encode(text, convert_to_tensor=True)
    
    # Calculate cosine similarity
    score = util.cos_sim(query_emb, text_emb).item()
    
    # Convert score to percentage (if negative, set to 0)
    percentage = max(0, score) * 100
    return round(percentage, 1)

def extract_matching_concepts(query, text):
    """Extract common words (concepts) between query and text."""
    if not text:
        return []
        
    # Convert both to lowercase and split into words (keep only alphabets)
    query_words = set(re.findall(r'\b[a-z]{4,}\b', query.lower()))
    text_words = set(re.findall(r'\b[a-z]{4,}\b', text.lower()))
    
    # Find common words
    common = query_words.intersection(text_words)
    
    # Remove common English words (stop words)
    stop_words = {'this', 'that', 'with', 'from', 'have', 'they', 'will', 'your', 'what', 'when', 'which', 'their', 'about', 'been', 'were', 'into', 'more', 'also', 'such', 'than', 'then', 'them', 'these', 'some', 'would', 'could', 'should'}
    concepts = [word.capitalize() for word in common if word not in stop_words]
    
    return concepts[:5]  # Show only top 5 concepts

def find_similar_papers(current_paper, all_papers, top_n=3):
    """
    Find similar papers based on cosine similarity.
    """
    if not all_papers or not current_paper.get('abstract'):
        return []
    
    # Embedding for current paper
    current_text = current_paper['abstract'] + " " + current_paper['title']
    current_emb = model.encode(current_text, convert_to_tensor=True)
    
    similarities = []
    for paper in all_papers:
        # Do not compare with itself
        if paper['title'] == current_paper['title']:
            continue
        
        paper_text = paper.get('abstract', '') + " " + paper.get('title', '')
        if not paper_text.strip():
            continue
        
        paper_emb = model.encode(paper_text, convert_to_tensor=True)
        score = util.cos_sim(current_emb, paper_emb).item()
        similarities.append((paper, round(score * 100, 1)))
    
    # Sort by similarity and return top N
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_n]

def compare_two_papers(paper_a, paper_b):
    """
    Compare two papers and provide analysis.
    Returns: similarity score, common concepts, differences
    """
    # 1. Prepare text (title + abstract)
    text_a = paper_a.get('title', '') + " " + paper_a.get('abstract', '')
    text_b = paper_b.get('title', '') + " " + paper_b.get('abstract', '')
    
    # 2. Semantic Similarity
    emb_a = model.encode(text_a, convert_to_tensor=True)
    emb_b = model.encode(text_b, convert_to_tensor=True)
    similarity = util.cos_sim(emb_a, emb_b).item()
    similarity_percent = round(max(0, similarity) * 100, 1)
    
    # 3. Common Concepts (keywords)
    stop_words = {'the', 'and', 'for', 'with', 'from', 'using', 'based', 'this', 'that', 'study', 'analysis', 'research', 'paper', 'review', 'novel', 'approach', 'method', 'system', 'data', 'learning', 'model', 'models', 'results', 'new', 'towards', 'application', 'applications', 'can', 'are', 'was', 'were', 'has', 'have', 'been', 'its', 'our', 'their', 'these', 'those', 'they', 'will', 'would', 'could', 'should', 'also', 'such', 'than', 'then', 'them', 'some', 'into', 'more', 'other'}
    
    words_a = set(re.findall(r'\b[a-zA-Z]{4,}\b', text_a.lower())) - stop_words
    words_b = set(re.findall(r'\b[a-zA-Z]{4,}\b', text_b.lower())) - stop_words
    
    common = words_a.intersection(words_b)
    common_concepts = [w.capitalize() for w in common][:8]
    
    # 4. Unique Concepts (differences)
    unique_a = [w.capitalize() for w in (words_a - words_b)][:5]
    unique_b = [w.capitalize() for w in (words_b - words_a)][:5]
    
    # 5. Abstract length comparison
    len_a = len(paper_a.get('abstract', '').split())
    len_b = len(paper_b.get('abstract', '').split())
    
    return {
        "similarity": similarity_percent,
        "common_concepts": common_concepts,
        "unique_to_a": unique_a,
        "unique_to_b": unique_b,
        "abstract_length_a": len_a,
        "abstract_length_b": len_b
    }