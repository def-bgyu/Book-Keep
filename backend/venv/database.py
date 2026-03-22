from sqlalchemy import create_engine, Column, String, Integer, Table, ForeignKey
from sqlalchemy.orm import DeclarativeBase, relationship, Session

engine = create_engine("sqlite:///bookmind.db")

class Base(DeclarativeBase):
    pass

# This table links books to concepts (many-to-many)
book_concepts = Table(
    "book_concepts",
    Base.metadata,
    Column("book_id", Integer, ForeignKey("books.id")),
    Column("concept_id", Integer, ForeignKey("concepts.id"))
)

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    author = Column(String)
    year = Column(Integer)
    concepts = relationship("Concept", secondary=book_concepts, back_populates="books")

class Concept(Base):
    __tablename__ = "concepts"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    books = relationship("Book", secondary=book_concepts, back_populates="concepts")

def init_db():
    Base.metadata.create_all(engine)