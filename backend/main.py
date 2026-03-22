from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
from database import Book, Concept, Session, engine, init_db

# initialize DB on startup
init_db()

app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class BookInput(BaseModel):
    title: str
    author: str


def extract_concepts(subjects: list[str]) -> list[str]:
    noise = {"fiction", "nonfiction", "books", "accessible book", "protected daisy"}
    
    cleaned = []
    for s in subjects:
        s = s.lower().strip()
        if s not in noise and len(s) > 3:
            cleaned.append(s)
    
    cleaned.sort(key=len)
    return cleaned[2:8]

@app.get("/")
def root():
    return {"message": "BookMind is alive"}

@app.post("/books/enrich")
async def enrich_book(book: BookInput):
    search_url = "https://openlibrary.org/search.json"
    params = {
        "title": book.title,
        "author": book.author,
        "limit": 1,
        "fields": "title,author_name,subject,first_publish_year"
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(search_url, params=params, timeout=10)

    if response.status_code != 200:
        raise HTTPException(status_code=502, detail="Open Library unreachable")

    data = response.json()
    docs = data.get("docs", [])

    if not docs:
        raise HTTPException(status_code=404, detail="Book not found")

    doc = docs[0]

    subjects = doc.get("subject", [])[:20]
    concepts = extract_concepts(subjects)

    enriched = {
        "title": doc.get("title", book.title),
        "author": doc.get("author_name", [book.author])[0],
        "year": doc.get("first_publish_year"),
        "subjects": subjects,
        "concepts": concepts
    }

    # Save to database
    with Session(engine) as session:
        # Check if book already exists
        existing = session.query(Book).filter_by(title=enriched["title"]).first()
        if existing:
            return {**enriched, "saved": False, "message": "Already in your library"}

        # Create concept nodes (reuse if they already exist)
        concept_objs = []
        for c in concepts:
            concept = session.query(Concept).filter_by(name=c).first()
            if not concept:
                concept = Concept(name=c)
            concept_objs.append(concept)

        # Create the book and link concepts
        book_obj = Book(
            title=enriched["title"],
            author=enriched["author"],
            year=enriched["year"],
            concepts=concept_objs
        )
        session.add(book_obj)
        session.commit()

    enriched["saved"] = True

    return enriched

@app.get("/graph")
def get_graph():
    with Session(engine) as session:
        books = session.query(Book).all()
        
        nodes = []
        edges = []
        
        # Add book nodes
        for b in books:
            nodes.append({
                "id": f"book-{b.id}",
                "label": b.title,
                "type": "book"
            })
            # Add concept nodes + edges
            for c in b.concepts:
                concept_node_id = f"concept-{c.id}"
                
                # Only add concept node if not already added
                if not any(n["id"] == concept_node_id for n in nodes):
                    nodes.append({
                        "id": concept_node_id,
                        "label": c.name,
                        "type": "concept"
                    })
                
                # Edge between book and concept
                edges.append({
                    "source": f"book-{b.id}",
                    "target": concept_node_id
                })
        
        return {"nodes": nodes, "edges": edges}