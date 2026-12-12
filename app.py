import streamlit as st
import re
from src.api import search_papers, get_search_suggestions
from src.database import save_paper, get_saved_papers, delete_paper
from src.semantic import get_similarity_score, extract_matching_concepts, find_similar_papers, compare_two_papers
from src.citations import generate_citation
from src.topics import get_related_topics
from src.analytics import analyze_research_gaps

# Page configuration
st.set_page_config(
    page_title="Research Paper Finder",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CUSTOM CSS 
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    .stApp { background-color: #F4F6FA; font-family: 'Inter', sans-serif; }
    .stApp p, .stApp span, .stApp div, .stApp label, .stApp li { color: #354052 !important; }
    h1, h2, h3 { color: #243650 !important; }
    h1 { font-size: 32px; } h2 { font-size: 26px; } h3 { font-size: 20px; }
    
    .paper-card {
        background-color: #FFFFFF; border: 1px solid #E2E7EF;
        padding: 24px; border-radius: 12px; margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.02);
    }
    .paper-title { color: #243650 !important; font-size: 19px; font-weight: 600; margin-bottom: 12px; }
    .secondary-text { color: #687589 !important; font-size: 14px; }
    
    .stButton>button {
        background-color: #3E6487; color: white !important;
        border-radius: 8px; padding: 8px 16px; font-size: 15px; font-weight: 500;
    }
    .stButton>button:hover { background-color: #557D78; color: white !important; }
    
    [data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E2E7EF; }
    [data-testid="stSidebar"] * { color: #354052 !important; }
    </style>
""", unsafe_allow_html=True)

# SESSION STATE 
if 'username' not in st.session_state: st.session_state['username'] = ""
if 'search_results' not in st.session_state: st.session_state['search_results'] = []
if 'search_query' not in st.session_state: st.session_state['search_query'] = ""
if 'compare_list' not in st.session_state: st.session_state['compare_list'] = []
if 'explored_topics' not in st.session_state: st.session_state['explored_topics'] = []
if 'explored_query' not in st.session_state: st.session_state['explored_query'] = ""
if 'selected_topic' not in st.session_state: st.session_state['selected_topic'] = None
if 'gap_analysis' not in st.session_state: st.session_state['gap_analysis'] = None
if 'gap_query' not in st.session_state: st.session_state['gap_query'] = ""
if 'gap_papers' not in st.session_state: st.session_state['gap_papers'] = []

# LOGIN SCREEN (Email Based)
if not st.session_state['username']:
    st.title("📚 Welcome to Research Paper Finder")
    st.markdown("Please enter your email to continue. (No password required)")
    with st.container():
        st.markdown('<div class="paper-card">', unsafe_allow_html=True)
        email_input = st.text_input("Enter your Email:", placeholder="e.g. yourname@gmail.com")
        
        # Basic email validation
        if st.button("Continue"):
            if email_input.strip() and "@" in email_input and "." in email_input:
                st.session_state['username'] = email_input.strip().lower()
                st.rerun()
            else:
                st.error("Please enter a valid email address (e.g. yourname@gmail.com).")
        st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# MAIN APP
st.title(f"📚 Welcome, {st.session_state['username']}!")
st.markdown("---")

# Sidebar Navigation
st.sidebar.title("📌 Menu")
page = st.sidebar.radio("Navigate to:", ["🏠 Home", "🔍 Search Papers", "🗺️ Topic Explorer", "⚖️ Compare Papers", "📊 Research Gaps", "💾 Saved Papers"])

if st.sidebar.button("🚪 Logout"):
    st.session_state['username'] = ""
    st.session_state['search_results'] = []
    st.session_state['compare_list'] = []
    st.session_state['explored_topics'] = []
    st.session_state['selected_topic'] = None
    st.session_state['gap_analysis'] = None
    st.session_state['gap_papers'] = []
    st.rerun()

# HOME (Landing Page)

if page == "🏠 Home":
    st.title("📚 Welcome to Research Paper Finder")
    st.markdown("### Your AI-Powered Research Assistant")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### 🎯 What can you do here?
        
        - **🔍 Search Papers:** Find research papers from millions of publications
        - **🗺️ Topic Explorer:** Discover related research areas
        - **⚖️ Compare Papers:** Compare 2-3 papers side by side
        - **📊 Research Gaps:** Analyze trends and find under-explored areas
        - **💾 Saved Papers:** Organize papers into folders (Reading Lists)
        """)
    
    with col2:
        st.markdown("""
        #### ✨ Key Features
        
        - **Explainable Search:** Understand *why* a paper is relevant
        - **Smart Suggestions:** Get related topic ideas
        - **Citation Generator:** APA, MLA, IEEE, BibTeX
        - **Quality Indicators:** Open Access, DOI, Abstract status
        - **Similar Papers:** AI-powered recommendations
        """)
    
    st.markdown("---")
    st.markdown("### 🚀 Get Started")
    st.info("👈 Use the sidebar to navigate. Start by searching for a topic like 'Artificial Intelligence' or explore research gaps!")

# SEARCH PAPERS 

elif page == "🔍 Search Papers":
    st.sidebar.markdown("---")
    st.sidebar.header("⚙️ Search Settings")
    
    search_query = st.sidebar.text_input("Enter a topic:", value=st.session_state['search_query'])
    num_results = st.sidebar.slider("Number of papers:", 5, 20, 5, 5)
    search_button = st.sidebar.button("🔍 Search", use_container_width=True)

    # SMART SUGGESTIONS 
    if search_query:
        with st.sidebar.expander("💡 Smart Suggestions"):
            suggestions = get_search_suggestions(search_query)
            if suggestions:
                for sug in suggestions:
                    if st.button(sug, key=f"sug_{sug}", use_container_width=True):
                        st.session_state['search_query'] = sug
                        st.rerun()
            else:
                st.write("No suggestions found.")

    if search_button and search_query:
        with st.spinner("Fetching and analyzing papers..."):
            papers = search_papers(search_query, limit=num_results)
            for paper in papers:
                paper['relevance'] = get_similarity_score(search_query, paper['abstract'])
                paper['concepts'] = extract_matching_concepts(search_query, paper['abstract'] + " " + paper['title'])
            
            st.session_state['search_results'] = papers
            st.session_state['search_query'] = search_query
            st.rerun()

    if st.session_state['search_results']:
        papers = st.session_state['search_results']
        st.success(f"Found **{len(papers)}** papers for '{st.session_state['search_query']}'")
        
        for i, paper in enumerate(papers, 1):
            with st.container():
                st.markdown(f'<div class="paper-card"><p class="paper-title">{i}. {paper["title"]}</p></div>', unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1: st.markdown(f"<span class='secondary-text'>📅 **Year:**</span> {paper['publication_year']}", unsafe_allow_html=True)
                with col2: st.markdown(f"<span class='secondary-text'>📊 **Citations:**</span> {paper['cited_by_count']}", unsafe_allow_html=True)
                with col3: 
                    if paper['link'] != "No Link": st.markdown(f"**[🔗 Read Full Paper]({paper['link']})**")
                
                st.markdown(f"**🎯 Relevance Score:** {paper['relevance']}%")
                if paper['concepts']:
                    st.markdown(f"**💡 Matching Concepts:** {', '.join(paper['concepts'])}")
                    st.info(f"**Reason:** The paper discusses concepts related to **{', '.join(paper['concepts'])}** in its abstract and title.")
                
                with st.expander("📄 View Abstract"):
                    st.write(paper['abstract'])
                
                # QUALITY INDICATORS 
                st.markdown("**📊 Quality Indicators:**")
                qual_col1, qual_col2, qual_col3 = st.columns(3)
                with qual_col1:
                    oa_status = "✅ Yes" if paper.get('open_access') else "❌ No"
                    st.markdown(f"**Open Access:** {oa_status}")
                with qual_col2:
                    doi_status = "✅ Available" if paper['doi'] != "No DOI" else "❌ Missing"
                    st.markdown(f"**DOI:** {doi_status}")
                with qual_col3:
                    abs_status = "✅ Available" if paper['abstract'] != "Abstract not available for this paper." else "❌ Missing"
                    st.markdown(f"**Abstract:** {abs_status}")
                
                # SIMILAR PAPERS RECOMMENDATION
                if st.session_state['search_results']:
                    similar = find_similar_papers(paper, st.session_state['search_results'], top_n=2)
                    if similar:
                        with st.expander("🔗 You May Also Find These Papers Relevant"):
                            for sim_paper, score in similar:
                                st.markdown(f"- **{sim_paper['title']}** (Similarity: {score}%)")
                
                # CITATION GENERATOR 
                with st.expander("📝 Cite this Paper"):
                    cit_col1, cit_col2 = st.columns([1, 2])
                    with cit_col1:
                        cit_style = st.selectbox("Format:", ["APA", "MLA", "IEEE", "BibTeX"], key=f"style_{i}")
                    with cit_col2:
                        citation_text = generate_citation(paper, cit_style)
                        st.code(citation_text, language="text")
                
                # --- FEATURE 8: Folder Selection for Saving ---
                save_folder = st.text_input("Save to folder:", value="Default List", key=f"folder_{i}")
                
                col_save, col_compare = st.columns(2)
                with col_save:
                    if st.button("💾 Save", key=f"save_{i}", use_container_width=True):
                        if save_paper(paper, st.session_state['username'], save_folder):
                            st.success(f"Paper saved to '{save_folder}'!")
                        else:
                            st.warning("Already saved in this folder.")
                with col_compare:
                    if st.button("⚖️ Add to Compare", key=f"compare_{i}", use_container_width=True):
                        if paper not in st.session_state['compare_list']:
                            st.session_state['compare_list'].append(paper)
                            st.success("Added to compare list!")
                        else:
                            st.warning("Already in compare list.")
                st.markdown("<br>", unsafe_allow_html=True)
    
    elif not search_query and not st.session_state['search_results']:
        st.info("👈 Enter a topic in the sidebar and click **Search** to get started.")

# TOPIC EXPLORER 

elif page == "🗺️ Topic Explorer":
    st.header("🗺️ Research Topic Explorer")
    st.markdown("Enter a broad topic to discover related research areas.")
    
    topic_query = st.text_input("Enter a broad topic:", placeholder="e.g. Artificial Intelligence")
    
    if st.button("Explore Topics"):
        if topic_query:
            with st.spinner("Discovering related topics..."):
                related = get_related_topics(topic_query)
                st.session_state['explored_topics'] = related
                st.session_state['explored_query'] = topic_query
                st.session_state['selected_topic'] = None
                st.rerun()
    
    if st.session_state['selected_topic']:
        selected = st.session_state['selected_topic']
        st.markdown(f"### Searching papers for: **{selected}**")
        
        with st.spinner("Fetching papers..."):
            papers = search_papers(selected, limit=5)
            for paper in papers:
                paper['relevance'] = get_similarity_score(selected, paper['abstract'])
                paper['concepts'] = extract_matching_concepts(selected, paper['abstract'] + " " + paper['title'])
        
        if papers:
            for i, paper in enumerate(papers, 1):
                with st.container():
                    st.markdown(f'<div class="paper-card"><p class="paper-title">{i}. {paper["title"]}</p></div>', unsafe_allow_html=True)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1: st.markdown(f"<span class='secondary-text'>📅 **Year:**</span> {paper['publication_year']}", unsafe_allow_html=True)
                    with col2: st.markdown(f"<span class='secondary-text'>📊 **Citations:**</span> {paper['cited_by_count']}", unsafe_allow_html=True)
                    with col3:
                        if paper['link'] != "No Link": st.markdown(f"**[🔗 Read Full Paper]({paper['link']})**")
                    
                    st.markdown(f"**🎯 Relevance Score:** {paper['relevance']}%")
                    if paper['concepts']:
                        st.markdown(f"**💡 Matching Concepts:** {', '.join(paper['concepts'])}")
                    
                    with st.expander("📄 View Abstract"):
                        st.write(paper['abstract'])
                    
                    folder = st.text_input("Save to folder:", value="Default List", key=f"topic_folder_{i}")
                    if st.button("💾 Save", key=f"topic_save_{i}", use_container_width=True):
                        if save_paper(paper, st.session_state['username'], folder):
                            st.success(f"Paper saved to '{folder}'!")
                        else:
                            st.warning("Already saved.")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
        else:
            st.warning("No papers found for this topic.")
        
        if st.button("🔙 Back to Topics"):
            st.session_state['selected_topic'] = None
            st.rerun()
    
    elif st.session_state['explored_topics']:
        st.markdown(f"### Related topics for **{st.session_state['explored_query']}**")
        st.info("Click on any topic below to search for papers related to it.")
        
        cols = st.columns(3)
        for idx, topic in enumerate(st.session_state['explored_topics']):
            with cols[idx % 3]:
                if st.button(f"📌 {topic}", key=f"topic_{idx}", use_container_width=True):
                    st.session_state['selected_topic'] = topic
                    st.rerun()
    
    elif st.session_state['explored_topics'] == [] and st.session_state['explored_query']:
        st.warning("No related topics found. Try a broader term.")

#  RESEARCH GAP EXPLORATION 

elif page == "📊 Research Gaps":
    st.header("📊 Research Gap Exploration")
    st.markdown("Enter a broad research area to analyze publication trends and identify gaps.")
    
    gap_query = st.text_input("Enter a research area:", placeholder="e.g. Artificial Intelligence in Healthcare")
    
    if st.button("Analyze Research Gaps"):
        if gap_query:
            with st.spinner("Analyzing research landscape... (This may take a moment)"):
                papers = search_papers(gap_query, limit=20)
                
                if papers:
                    analysis = analyze_research_gaps(papers)
                    st.session_state['gap_analysis'] = analysis
                    st.session_state['gap_query'] = gap_query
                    st.session_state['gap_papers'] = papers
                else:
                    st.warning("No papers found for this topic.")
                st.rerun()
    
    if st.session_state['gap_analysis']:
        analysis = st.session_state['gap_analysis']
        st.markdown(f"### Analysis for: **{st.session_state['gap_query']}**")
        st.markdown("---")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Papers Analyzed", analysis['total_papers'])
        with col2:
            st.metric("Average Citations", analysis['avg_citations'])
        with col3:
            st.metric("Max Citations", analysis['max_citations'])
        
        st.markdown("---")
        
        st.subheader("📅 Publication Year Distribution")
        year_data = analysis['year_counts']
        if year_data:
            for year, count in year_data.items():
                bar = "█" * count
                st.markdown(f"**{year}:** {bar} ({count} papers)")
        else:
            st.write("No year information available.")
        
        st.markdown("---")
        
        st.subheader("🔑 Research Focus Areas (Top Keywords)")
        st.info("These are the most common terms in the papers, indicating where most research is concentrated.")
        if analysis['top_keywords']:
            for kw, count in analysis['top_keywords']:
                st.markdown(f"- **{kw}** — appeared {count} times")
        
        st.markdown("---")
        
        st.subheader("🔍 Potential Research Gaps")
        st.info("Based on the analysis, here are areas that appear less frequently in the literature.")
        
        less_common = [kw for kw, count in analysis['top_keywords'] if count <= 2]
        if less_common:
            st.write("These terms appear less frequently in the papers, suggesting they may be under-explored:")
            for kw in less_common[:5]:
                st.markdown(f"- **{kw}**")
        else:
            st.write("All identified keywords are well-represented in the literature.")
        
        st.markdown("---")
        
        with st.expander("📄 View All Analyzed Papers"):
            for i, paper in enumerate(st.session_state['gap_papers'], 1):
                st.markdown(f"{i}. **{paper['title']}** ({paper['publication_year']})")

# COMPARE PAPERS (Feature 2 - Smart Comparison)

elif page == "⚖️ Compare Papers":
    st.header("⚖️ Smart Research Paper Comparison")
    st.markdown("Compare 2 or 3 papers side-by-side with AI-powered analysis.")
    
    if not st.session_state['compare_list']:
        st.info("Your compare list is empty. Go to **Search Papers** and click **'⚖️ Add to Compare'** on any paper.")
    else:
        st.write(f"You have **{len(st.session_state['compare_list'])}** papers in your compare list.")
        
        if st.button("🗑️ Clear Compare List"):
            st.session_state['compare_list'] = []
            st.rerun()
            
        st.markdown("---")
        
        # Comparison Table (Basic Info)
        st.subheader("📋 Basic Information")
        cols = st.columns(len(st.session_state['compare_list']))
        for idx, paper in enumerate(st.session_state['compare_list']):
            with cols[idx]:
                st.markdown(f"#### Paper {idx+1}")
                st.markdown(f"**Title:** {paper['title']}")
                st.markdown(f"**Year:** {paper['publication_year']}")
                st.markdown(f"**Citations:** {paper['cited_by_count']}")
                authors = ", ".join(paper['authors'][:2]) if paper['authors'] else "N/A"
                st.markdown(f"**Authors:** {authors}")
                st.markdown(f"**DOI:** {paper.get('doi', 'N/A')}")
                oa = "✅ Yes" if paper.get('open_access') else "❌ No"
                st.markdown(f"**Open Access:** {oa}")
                with st.expander("View Abstract"):
                    st.write(paper['abstract'])
        
        st.markdown("---")
        
        # AI Comparison Analysis
        st.subheader("🤖 AI Comparison Analysis")
        
        papers = st.session_state['compare_list']
        
        # 2 papers for full comparison
        if len(papers) == 2:
            result = compare_two_papers(papers[0], papers[1])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Semantic Similarity", f"{result['similarity']}%")
            with col2:
                st.metric("Abstract Length A", f"{result['abstract_length_a']} words")
            with col3:
                st.metric("Abstract Length B", f"{result['abstract_length_b']} words")
            
            st.markdown("---")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**💡 Common Research Concepts**")
                if result['common_concepts']:
                    for c in result['common_concepts']:
                        st.markdown(f"- {c}")
                else:
                    st.write("No common concepts found.")
            with col_b:
                st.markdown("**🔍 Unique Concepts**")
                st.markdown("*Paper A:*")
                if result['unique_to_a']:
                    st.markdown(", ".join(result['unique_to_a']))
                else:
                    st.write("None")
                st.markdown("*Paper B:*")
                if result['unique_to_b']:
                    st.markdown(", ".join(result['unique_to_b']))
                else:
                    st.write("None")
            
            st.markdown("---")
            st.info("**Note:** The similarity score does not mean one paper is scientifically better than another. It only indicates how similar their language and concepts are.")
        
        # 3 papers for pairwise comparison
        elif len(papers) == 3:
            st.markdown("### Pairwise Similarity")
            
            result_ab = compare_two_papers(papers[0], papers[1])
            result_ac = compare_two_papers(papers[0], papers[2])
            result_bc = compare_two_papers(papers[1], papers[2])
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Paper A ↔ Paper B", f"{result_ab['similarity']}%")
            with col2:
                st.metric("Paper A ↔ Paper C", f"{result_ac['similarity']}%")
            with col3:
                st.metric("Paper B ↔ Paper C", f"{result_bc['similarity']}%")
            
            st.markdown("---")
            
            st.markdown("### Common Concepts (All Papers)")
            all_words = []
            for p in papers:
                text = p.get('title', '') + " " + p.get('abstract', '')
                words = set(re.findall(r'\b[a-zA-Z]{4,}\b', text.lower()))
                all_words.append(words)
            
            common_all = all_words[0].intersection(all_words[1]).intersection(all_words[2])
            stop_words = {'the', 'and', 'for', 'with', 'from', 'using', 'based', 'this', 'that', 'study', 'analysis', 'research', 'paper', 'review', 'novel', 'approach', 'method', 'system', 'data', 'learning', 'model', 'models', 'results', 'new', 'towards', 'application', 'applications', 'can', 'are', 'was', 'were', 'has', 'have', 'been', 'its', 'our', 'their', 'these', 'those', 'they', 'will', 'would', 'could', 'should', 'also', 'such', 'than', 'then', 'them', 'some', 'into', 'more', 'other'}
            
            concepts = [w.capitalize() for w in common_all if w not in stop_words][:10]
            if concepts:
                for c in concepts:
                    st.markdown(f"- {c}")
            else:
                st.write("No common concepts across all three papers.")
        
        else:
            st.warning("Please select 2 or 3 papers for comparison.")
        
        st.markdown("---")
        
        # Export Report (Text)
        with st.expander("📄 Export Comparison Report"):
            report = "# Research Paper Comparison Report\n\n"
            for i, p in enumerate(papers, 1):
                report += f"## Paper {i}: {p['title']}\n"
                report += f"- Year: {p['publication_year']}\n"
                report += f"- Authors: {', '.join(p['authors'][:3])}\n"
                report += f"- Citations: {p['cited_by_count']}\n"
                report += f"- DOI: {p.get('doi', 'N/A')}\n"
                report += f"- Abstract: {p['abstract']}\n\n"
            
            if len(papers) == 2:
                result = compare_two_papers(papers[0], papers[1])
                report += f"## AI Analysis\n- Similarity: {result['similarity']}%\n"
                report += f"- Common Concepts: {', '.join(result['common_concepts'])}\n"
            
            st.download_button(
                label="📥 Download Report (TXT)",
                data=report,
                file_name="comparison_report.txt",
                mime="text/plain"
            )

# ==========================================
# PAGE 3: SAVED PAPERS (Feature 8)
# ==========================================
elif page == "💾 Saved Papers":
    st.header("💾 Your Reading Lists")
    
    saved_papers = get_saved_papers(st.session_state['username'])
    
    if not saved_papers:
        st.info("You haven't saved any papers yet. Go to **Search Papers** and save some!")
    else:
        folders = {}
        for p in saved_papers:
            folder = p.folder_name if p.folder_name else "Default List"
            if folder not in folders:
                folders[folder] = []
            folders[folder].append(p)
        
        st.write(f"You have **{len(saved_papers)}** saved paper(s) in **{len(folders)}** folder(s).")
        st.markdown("---")
        
        for folder_name, papers_in_folder in folders.items():
            with st.expander(f"📁 {folder_name} ({len(papers_in_folder)} papers)", expanded=True):
                for paper in papers_in_folder:
                    with st.container():
                        st.markdown(f'<div class="paper-card"><p class="paper-title">{paper.title}</p></div>', unsafe_allow_html=True)
                        
                        col1, col2, col3 = st.columns(3)
                        with col1: st.markdown(f"<span class='secondary-text'>📅 **Year:**</span> {paper.publication_year}", unsafe_allow_html=True)
                        with col2: st.markdown(f"<span class='secondary-text'>📊 **Citations:**</span> {paper.cited_by_count}", unsafe_allow_html=True)
                        with col3:
                            if paper.link != "No Link": st.markdown(f"**[🔗 Read Full Paper]({paper.link})**")
                        
                        st.markdown(f"<span class='secondary-text'>👥 **Authors:**</span> {paper.authors}", unsafe_allow_html=True)
                        
                        with st.expander("📄 View Abstract"):
                            st.write(paper.abstract)
                        
                        if st.button("🗑️ Delete", key=f"delete_{paper.id}", use_container_width=True):
                            if delete_paper(paper.id, st.session_state['username']):
                                st.success("Paper deleted successfully.")
                                st.rerun()
                        
                        st.markdown("<br>", unsafe_allow_html=True)