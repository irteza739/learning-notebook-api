import random
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class Note(BaseModel):
    term: str
    definition: str
    js_equivalent: str | None = None
    tags: list[str] = []
    learned: bool = False


notes = [
    {"id": 1, "term": "Variable", "definition": "A way to store data.", "tags": ["python", "basics"], "learned": True},
    {"id": 2, "term": "List", "definition": "A collection of items.", "tags": ["python", "basics"], "learned": True},
    {"id": 3, "term": "Dict", "definition": "A collection of key-value pairs.", "tags": ["python", "basics"], "learned": True},
    {"id": 4, "term": "Function", "definition": "A block of reusable code.", "tags": ["python", "basics"], "learned": True},
]
class NoteUpdate(BaseModel):
    term: str | None = None
    definition: str | None = None
    js_equivalent: str | None = None
    tags: list[str] | None = None
    learned: bool | None = None

@app.get("/")
def home():
    return {"message": "Hello World"}


@app.get("/terms")
def get_terms(tag: str | None = None, q: str | None = None):
    result = []

    for note in notes:
        if tag is not None and tag not in note["tags"]:
            continue
        if q is not None and q.lower() not in note["term"].lower():
            continue
        result.append(note)

    return result
@app.get("/terms/random")
def random_term():
    if len(notes) == 0:
        raise HTTPException(status_code=404, detail="No terms yet")

    return random.choice(notes)

@app.get("/terms/{term_id}")
def get_term(term_id: int):
    for note in notes:
        if note["id"] == term_id:
            return note
    raise HTTPException(status_code=404, detail="Term not found")

@app.post("/terms", status_code=201)
def add_term(note: Note):
    for existing in notes:
        if existing["term"].strip().lower() == note.term.strip().lower():
            raise HTTPException(
                status_code=409,
                detail="Term already exists",
            )

    new_id = max((item["id"] for item in notes), default=0) + 1
    new_note = {"id": new_id}
    new_note.update(note.model_dump())
    notes.append(new_note)
    return new_note

@app.patch("/terms/{term_id}")
def update_term(term_id: int, changes: NoteUpdate):
    for note in notes:
        if note["id"] == term_id:
            note.update(changes.model_dump(exclude_unset=True))
            return note
    raise HTTPException(status_code=404, detail="Term not found")

@app.delete("/terms/{term_id}", status_code=204)
def delete_term(term_id: int):
    for note in notes:
        if note["id"] == term_id:
            notes.remove(note)
            return

    raise HTTPException(status_code=404, detail="Term not found")

@app.get("/stats")
def get_stats():
    learned = 0
    by_tag = {}

    for note in notes:
        if note["learned"]:
            learned += 1

        for tag in note["tags"]:
            by_tag[tag] = by_tag.get(tag, 0) + 1

    return {"total": len(notes), "learned": learned, "by_tag": by_tag}