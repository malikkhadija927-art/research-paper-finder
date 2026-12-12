def format_authors_apa(authors):
    if not authors:
        return "Unknown Author"
    if len(authors) == 1:
        return authors[0]
    if len(authors) == 2:
        return f"{authors[0]}, & {authors[1]}"
    return f"{authors[0]}, et al."


def generate_citation(paper, style="APA"):
    """Generate citation for a paper in the specified style."""
    title = paper.get('title', 'No Title')
    year = paper.get('publication_year', 'n.d.')
    authors = paper.get('authors', [])
    doi = paper.get('doi', '')
    link = paper.get('link', '')
    
    # Clean the DOI link
    clean_doi = doi.replace("https://doi.org/", "") if doi != "No DOI" else ""

    if style == "APA":
        author_str = format_authors_apa(authors)
        if clean_doi:
            return f"{author_str} ({year}). {title}. https://doi.org/{clean_doi}"
        else:
            return f"{author_str} ({year}). {title}."

    elif style == "MLA":
        author_str = authors[0] if authors else "Unknown"
        return f'{author_str}. "{title}." ({year}).'

    elif style == "IEEE":
        author_str = ", ".join(authors[:3]) if authors else "Unknown"
        return f'{author_str}, "{title}," {year}.'

    elif style == "BibTeX":
        # Simple BibTeX format
        key = authors[0].split()[-1].lower() if authors else "unknown"
        key += str(year)
        author_bib = " and ".join(authors) if authors else "Unknown"
        return f"""@article{{{key},
  title={{{title}}},
  author={{{author_bib}}},
  year={{{year}}},
  doi={{{clean_doi}}}
}}"""
    return ""