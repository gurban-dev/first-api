# How deleting a book works

[View this on GitHub](https://github.com/gurban-dev/first-api/blob/main/lesson-notes/delete.md)

The DELETE feature is intentionally not implemented in the app yet. Use this guide to add it. The snippets show the code and the project areas they belong in; your job is to place the snippets and connect the steps.

## Find the right files

- `templates/index.html` renders books and their PUT/PATCH action buttons. Add a DELETE action beside them.
- `static/js/app.js` builds a new book item after a successful POST. Add the same DELETE action there so newly added books can also be deleted.
- `static/js/books.js` stores the selected book, handles clicks, sends PUT/PATCH requests, and updates the page. Extend its click handler and request/response logic for DELETE. It imports the shared list element from `static/js/dom.js`.
- `app/routers/books.py` contains the book API routes. Add the DELETE route there.
- `app/database.py` provides `get_connection()` and creates the `books` table, whose unique `id` identifies the row to delete.

`app/main.py` already imports and registers `books.router` with `app.include_router(books.router)`. The imports `HTTPException` and `get_connection`, and the `router = APIRouter()` object, already exist in `app/routers/books.py`; no new router or main-app registration is needed.

The `/view-books` page is served by `app/routers/pages.py`. It fetches book rows and renders `templates/index.html`, which receives each book's ID, title, and author. The DELETE API route is separate from that page route: browser JavaScript calls it when the user clicks the new action.

This guide uses the endpoint naming pattern already used by this app, `/delete-book/{book_id}`. `lesson-notes/http-methods-template.md` is a separate practice template that uses `/books/{book_id}` for its TODO routes; don't mix those paths. The route declaration and the URL in `fetch()` must use the same path.

## The flow at a glance

```text
Click a book -> click Delete Book
  -> JavaScript reads the selected book ID
  -> fetch sends DELETE /delete-book/{id}
  -> FastAPI matches the route and calls delete_book(id)
  -> SQLite deletes the matching row
  -> FastAPI returns JSON (or a 404 error)
  -> JavaScript removes the book from the page and updates the count
```

## 1. The page identifies each book

In `templates/index.html`, every book is rendered with its ID in a data attribute:

```html
<button
    type="button"
    class="book-list-item"
    data-book-id="{{ book.id }}"
    data-title="{{ book.title }}"
    data-author="{{ book.author }}"
>
    <span class="book-list-title">{{ book.title }}</span>
    <span class="book-list-author">{{ book.author }}</span>
</button>
```

Add the **Delete Book** action inside the existing `.book-actions` element, beside the PUT and PATCH buttons:

```html
<button type="button" data-action="delete">
    Delete Book <span>(DELETE request)</span>
</button>
```

When JavaScript creates a new book after a POST request, add the delete button in `addBookToList(book)` in `static/js/app.js`. Find where `patchButton` is created, then put this code immediately after its setup and before the existing `actions.append(...)` line:

```javascript
const deleteButton = document.createElement("button");
deleteButton.type = "button";
deleteButton.className = "delete-book-button";
deleteButton.dataset.action = "delete";
deleteButton.textContent = "Delete Book (DELETE request)";

actions.append(putButton, patchButton, deleteButton);
```

Replace the existing `actions.append(putButton, patchButton)` line with the three-button version shown above; don't leave both append calls. The `deleteButton.className = "delete-book-button"` line is optional: it gives CSS a class name to target when styling this button. This class name is a **CSS hook**; for example, a `.delete-book-button` rule could make the button red. The project does not currently define styles for that class, so the delete action still works if you omit the line. Keep `deleteButton.dataset.action = "delete"`; `books.js` uses that value to recognize the delete action.

The book ID is important: titles and authors can repeat, but the database ID identifies one particular row. Clicking a book first reveals its actions and stores its ID in `selectedBook` in `static/js/books.js`.

## 2. JavaScript handles the click

`books.js` registers one click listener on the list. This is called **event delegation**: clicks on buttons inside the list bubble up to the list, where the handler checks which button was clicked.

The selected book is saved when its title button is clicked:

```javascript
selectedBook = {
    id: Number(button.dataset.bookId),
    title: button.dataset.title,
    author: button.dataset.author
};
```

The current click handler has a guard that allows only `put` and `patch`. Update it to also allow `delete`, then add a DELETE branch in the existing `bookList` listener:

```javascript
if (!actionButton || !selectedBook) {
    return;
}

if (!["put", "patch", "delete"].includes(actionButton.dataset.action)) {
    return;
}

if (actionButton.dataset.action === "delete") {
    sendUpdate("DELETE", null);
    return;
}
```

The early `return` keeps a delete click from opening or submitting either edit form.

The `sendUpdate("DELETE", null)` call uses the selected book's ID. The `null` means this request has no JSON body; its URL identifies the book to delete.

## 3. `fetch` sends the HTTP request

Inside `sendUpdate`, JavaScript maps the method to the endpoint name and constructs the URL. The current code maps PUT to `replace-book` and PATCH to `update-book`; extend it so DELETE maps to `delete-book`:

```javascript
const endpoint = method === "PUT"
    ? "replace-book"
    : method === "PATCH"
        ? "update-book"
        : "delete-book";

const options = { method };
const response = await fetch(`/${endpoint}/${selectedBook.id}`, options);
const data = await response.json();
```

The complete DELETE-specific part of this request builder can also be written directly, which may be easier to understand in a first exercise:

```javascript
const response = await fetch(`/delete-book/${selectedBook.id}`, {
    method: "DELETE"
});
const data = await response.json();
```

For a selected book whose ID is `12`, the browser sends:

```http
DELETE /delete-book/12
```

There is no request body and no `Content-Type` header. The `await` pauses this function until the server responds. `response.json()` reads the response body as JSON.

The current `sendUpdate` adds a JSON header and body only when `body !== null`, so calling it with `sendUpdate("DELETE", null)` sends a bodyless DELETE request. Keep its `response.ok` check so a 404 is handled as an error.

## 4. FastAPI matches the route

In `app/routers/books.py`, FastAPI connects the URL and HTTP method to a Python function:

```python
@router.delete("/delete-book/{book_id}")
def delete_book(book_id: int):
```

`{book_id}` is a path parameter. For `/delete-book/12`, FastAPI converts `12` to an integer and calls `delete_book(book_id=12)`. The `@router.delete` decorator means this function handles DELETE requests for that path.

## 5. The route asks SQLite to delete one row

The route opens a database connection and executes a parameterized SQL statement:

```python
connection = get_connection()
cursor = connection.execute(
    "DELETE FROM books WHERE id = ?",
    (book_id,)
)
```

`WHERE id = ?` limits the deletion to the row with the requested ID. The question mark is a placeholder; `(book_id,)` supplies its value safely. Without the `WHERE` condition, a `DELETE` could remove every row in the table.

The cursor reports how many rows were affected. If no row matched, the API returns a 404 response. Otherwise, it commits the change so it is saved in the database, closes the connection, and returns JSON:

```python
if cursor.rowcount == 0:
    connection.close()
    raise HTTPException(status_code=404, detail="Book not found")

connection.commit()
connection.close()

return {"id": book_id, "message": "Book deleted successfully"}
```

Here is the complete endpoint to add to `app/routers/books.py`, alongside the existing create, replace, and update routes. The file already imports `HTTPException` and `get_connection`, so these imports are ready to use:

```python
@router.delete("/delete-book/{book_id}")
def delete_book(book_id: int):
    connection = get_connection()
    cursor = connection.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,)
    )

    if cursor.rowcount == 0:
        connection.close()
        raise HTTPException(status_code=404, detail="Book not found")

    connection.commit()
    connection.close()

    return {"id": book_id, "message": "Book deleted successfully"}
```

For a successful deletion, FastAPI serializes the returned dictionary as a JSON response with status `200 OK`:

```json
{
  "id": 12,
  "message": "Book deleted successfully"
}
```

If the ID does not exist, FastAPI sends status `404 Not Found` and an error body similar to:

```json
{"detail": "Book not found"}
```

## 6. JavaScript handles the response

After parsing the response, JavaScript checks `response.ok`. A status outside the successful range becomes an error message displayed on the page:

```javascript
if (!response.ok) {
    const message = typeof data.detail === "string"
        ? data.detail
        : `Request failed (${response.status}).`;
    throw new Error(message);
}
```

For success, the DELETE branch removes the matching book item from the page, reduces the displayed count, and shows an empty-state message if no books remain. It also clears the selected book and reports success. The database change happens on the server; removing the list item updates the current page without requiring a full reload.

The existing `sendUpdate` function is shared by PUT and PATCH. After checking `response.ok`, it currently treats the response as a book object containing `id`, `title`, and `author`. A DELETE response contains `id` and `message` instead. Add the DELETE handling before the generic `selectedBook = data` update code. After handling deletion, return so the function does not try to update the title and author from the DELETE response.

The UI update happens only after the server responds successfully. Add a DELETE-specific branch after the response succeeds and the selected `bookButton` is found, but before the generic code that copies `data.title` and `data.author` into the page. The essential code is:

```javascript
if (method === "DELETE") {
    bookButton.closest(".book-item").remove();

    const bookCount = document.getElementById("book-count");
    const newCount = Number(bookCount.dataset.count) - 1;
    bookCount.dataset.count = newCount;
    bookCount.textContent = newCount === 0
        ? "There are no books in your collection yet."
        : `${newCount} book${newCount === 1 ? "" : "s"} in your collection.`;

    if (newCount === 0) {
        const emptyMessage = document.createElement("li");
        emptyMessage.id = "empty-books-message";
        emptyMessage.textContent = "There are no books in your collection yet.";
        bookList.append(emptyMessage);
    }

    selectedBook = null;
    hideEditPanels();
    updateStatus.textContent = "Book deleted successfully.";
    return;
}
```

That `return` is important: the remaining PUT/PATCH response code expects `data.title` and `data.author`, which the DELETE response does not contain.

You can optionally add a red button style to `static/css/styles.css`; styling does not perform the deletion:

```css
.delete-book-button {
    background: #b42318;
}

.delete-book-button:hover:not(:disabled) {
    background: #912018;
}
```

## Implementation checklist

Try implementing this flow in a small practice route or another resource before copying the existing code. Check that your solution:

1. Gives each rendered item a unique ID the browser can read.
2. Sends a DELETE request to a URL containing that ID when the delete action is clicked.
3. Defines a FastAPI DELETE route with a typed path parameter.
4. Executes a parameterized SQL `DELETE` with a `WHERE` condition.
5. Returns 404 when no row was deleted; otherwise commits and returns a useful response.
6. Checks the HTTP response in JavaScript and updates the page only after success.

### Questions to check understanding

- Why does the request put the book ID in the URL?
- Why is `DELETE FROM books WHERE id = ?` safer and more precise than deleting without a condition?
- What does `cursor.rowcount == 0` tell the route?
- What is the difference between deleting the database row and removing its HTML element?
- If the server returns 404, should JavaScript remove the item from the page? Why?

## Suggested manual checks after implementation

1. Delete an existing book. Expect a successful JSON response, the book to disappear from the list, and the displayed count to decrease.
2. Delete the final book. Expect the empty-collection message to appear.
3. Send DELETE for an ID that is not in the database, such as through `/docs`. Expect `404 Not Found` and verify that the page did not remove any book.
