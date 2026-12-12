from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# Database file path (will be created inside the data folder)
DATABASE_URL = "sqlite:///data/research_papers.db"

# Create engine and session
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

# Base class
Base = declarative_base()

# Table structure (Model)
class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    folder_name = Column(String, default="Default List")  # New column for folders
    title = Column(String, index=True)
    authors = Column(Text)
    publication_year = Column(String)
    cited_by_count = Column(Integer)
    doi = Column(String)
    link = Column(String)
    abstract = Column(Text)

# Create database and tables
Base.metadata.create_all(bind=engine)

# --- Helper Functions ---

def save_paper(paper_data, username, folder_name="Default List"):
    """Save a new paper in the database (specific to user and folder)."""
    session = SessionLocal()
    try:
        # Check if the user has already saved this paper in this folder
        existing = session.query(Paper).filter(
            Paper.title == paper_data['title'], 
            Paper.username == username,
            Paper.folder_name == folder_name
        ).first()
        
        if existing:
            return False
        
        authors_str = ", ".join(paper_data['authors']) if isinstance(paper_data['authors'], list) else paper_data['authors']
        
        new_paper = Paper(
            username=username,
            folder_name=folder_name,  # Save the folder name
            title=paper_data['title'],
            authors=authors_str,
            publication_year=str(paper_data['publication_year']),
            cited_by_count=paper_data['cited_by_count'],
            doi=paper_data['doi'],
            link=paper_data['link'],
            abstract=paper_data['abstract']
        )
        session.add(new_paper)
        session.commit()
        return True
    except Exception as e:
        print(f"Error saving paper: {e}")
        session.rollback()
        return False
    finally:
        session.close()


def get_saved_papers(username):
    """Retrieve saved papers for a specific user."""
    session = SessionLocal()
    try:
        papers = session.query(Paper).filter(Paper.username == username).all()
        return papers
    finally:
        session.close()


def delete_paper(paper_id, username):
    """Delete a paper from the database (only if it belongs to the user)."""
    session = SessionLocal()
    try:
        paper = session.query(Paper).filter(
            Paper.id == paper_id, 
            Paper.username == username
        ).first()
        
        if paper:
            session.delete(paper)
            session.commit()
            return True
        return False
    finally:
        session.close()