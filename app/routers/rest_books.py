from fastapi import APIRouter, HTTPException

from app.database import get_connection
from app.schemas import BookResponse

router = APIRouter()


@router.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int):
    print(11)

    connection = get_connection()

    try:
        row = connection.execute(
            "SELECT id, title, author FROM books WHERE id = ?",
            (book_id,),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return dict(row)