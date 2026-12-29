# Transition the Existing POST Route to a REST Resource Route

This note explains the changes needed to make the existing add-book POST endpoint resource-oriented. It describes the edits only; the application source files have not been changed.

## What the project does now

The current request flow is:

```text
static/js/app.js
  -> POST /add-book with a JSON title and author
  -> app/routers/books.py validates BookCreate
  -> SQLite inserts the row and generates its ID
  -> the route commits and returns the new book as JSON
```

The live route path is `/add-book`, as declared by `@router.post("/add-book")` in `app/routers/books.py` and called by `fetch("/add-book", ...)` in `static/js/app.js`. The route function is named `create_book`, but that Python function name does not set the URL. The decorator string does.

The action-oriented URL `/add-book` includes the operation in the path. A resource-oriented design names the collection in the URL and uses the HTTP method to say what happens to it:

| Method and URL | Meaning |
|---|---|
| `GET /books/{book_id}` | Retrieve one book; already implemented in `app/routers/rest_books.py` |
| `POST /books` | Create a book; proposed route for this transition |

These routes can coexist: the method and full path together identify an endpoint. `POST /books` creates in the collection, while `GET /books/{book_id}` retrieves one member.

## Changes to make later

### 1. Change the POST route in `app/routers/books.py`

Keep the existing `create_book` function and its SQLite insert logic. Change the route decorator from `/add-book` to the collection path `/books`. The project already has `BookResponse` in `app/schemas.py`, so it can document and validate the response. A successful create should return `201 Created`.

The imports would need to include `status` and `BookResponse`:

```python
from fastapi import APIRouter, HTTPException, status

from app.database import get_connection
from app.schemas import BookCreate, BookPatch, BookResponse
```

The route declaration would become:

```python
@router.post(
    "/books",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_book(book: BookCreate):
    # Keep the current INSERT, commit, close, and return logic here.
    ...
```

The ellipsis marks the existing function body; it is not a replacement implementation. `BookCreate` still validates the incoming `title` and `author`. SQLite still creates the ID. The existing response dictionary already returns `id`, `title`, and `author`, matching `BookResponse`.

### 2. Change the browser request URL in `static/js/app.js`

The frontend must call the same path the backend declares. Change only the URL in its existing `fetch` call:

```javascript
const response = await fetch("/books", {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify({
        title: title,
        author: author
    })
});
```

The POST method, JSON header, and body stay the same. The form in `templates/index.html` does not need a route change because JavaScript handles its submission and sends the API request.

### 3. Keep the existing router registration in `app/main.py`

`app/main.py` already imports `books` and calls:

```python
app.include_router(books.router)
```

No new router or registration line is needed. `books.router` contains the POST route, and it is already attached to the running FastAPI app.

## What stays the same

- The request body remains JSON with `title` and `author`.
- `BookCreate` continues to validate the submitted values.
- The route continues to insert the row into SQLite, commit the transaction, and return the new book.
- The frontend continues to add the returned book to the page.
- The `create_book` Python function name can remain. REST resource naming applies to the URL; the function name is internal code.

## Check the change after implementation

After making the edits, use `/docs` to send a POST request to `/books` with a body such as:

```json
{
  "title": "Clean Code",
  "author": "Robert C. Martin"
}
```

Confirm that the response is `201 Created` and includes the new database ID, title, and author. Submit the browser form too, to confirm `static/js/app.js` uses the new URL and still updates the page. If no compatibility route is intentionally kept, `/add-book` should no longer be the endpoint used by the frontend.

## Documentation to align with the eventual code change

Several existing lesson files still mention `/create-book`, while the current application code uses `/add-book`. If the endpoint is changed later, update those references to `POST /books` so the lessons, code, and browser request agree:

- `lesson-notes/project-structure.md`
- `lesson-notes/project-review.md`
- `lesson-notes/http-methods-template.md`
- `lesson-notes/presentation.md`

This mismatch is why endpoint URLs should be checked in the route decorator and the frontend `fetch()` call, rather than inferred from the handler name or an older lesson description.
