# How deleting a book works

[View this on GitHub](https://github.com/gurban-dev/first-api/blob/main/lesson-notes/delete.md)

This guide follows a DELETE request through the book app. The DELETE button, request, and API route are implemented in the project; use the walkthrough and code snippets to understand how the parts fit together and how to recreate the pattern for another resource.

## Find the right files

- `templates/index.html` renders each book with PUT, PATCH, and DELETE action buttons.
- `static/js/app.js` builds a new book item and adds the same three actions after a successful POST.
- `static/js/books.js` stores the selected book, handles all three actions, sends requests, and updates the page. It imports the shared list element from `static/js/dom.js`.
- `app/routers/books.py` contains the POST, PUT, PATCH, and DELETE API routes.
- `app/database.py` provides `get_connection()` and creates the `books` table, whose unique `id` identifies the row to delete.

`app/main.py` already imports and registers `books.router` with `app.include_router(books.router)`. The imports `HTTPException` and `get_connection`, and the `router = APIRouter()` object, already exist in `app/routers/books.py`; no new router or main-app registration is needed.

The `/view-books` page is served by `app/routers/pages.py`. It fetches book rows and renders `templates/index.html`, which receives each book's ID, title, and author. The DELETE API route is separate from that page route: browser JavaScript calls it when the user clicks the action.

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

In `templates/index.html`, the **Delete Book** action is inside the existing `.book-actions` element, beside the PUT and PATCH buttons:

```html
<button type="button" data-action="delete">
    Delete Book <span>(DELETE request)</span>
</button>
```

When JavaScript creates a new book after a POST request, it also creates the delete button in `addBookToList(book)` in `static/js/app.js`. Find where `patchButton` is created, then find this code immediately after its setup and before `actions.append(...)`:

```javascript
const deleteButton = document.createElement("button");
deleteButton.type = "button";
deleteButton.className = "delete-book-button";
deleteButton.dataset.action = "delete";
deleteButton.textContent = "Delete Book (DELETE request)";

actions.append(putButton, patchButton, deleteButton);
```

The final append call includes all three action buttons. The `deleteButton.className = "delete-book-button"` line is optional: it gives CSS a class name to target when styling this button. This class name is a **CSS hook**; for example, a `.delete-book-button` rule could make the button red. The project does not currently define styles for that class, so the delete action still works if you omit the line. Keep `deleteButton.dataset.action = "delete"`; `books.js` uses that value to recognize the delete action.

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

The click handler's guard accepts `put`, `patch`, and `delete`. Its DELETE branch calls `sendUpdate` with the method and no request body:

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

Inside `sendUpdate`, JavaScript maps each method to the matching endpoint name and constructs the URL:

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

Here is the complete DELETE endpoint in `app/routers/books.py`, alongside the create, replace, and update routes. The file already imports `HTTPException` and `get_connection`:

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

For success, the DELETE branch removes the matching book item from the page and updates the displayed count. The count paragraph is the single place that says “There are no books in your collection yet.” when the collection is empty. The selection guidance is shown only while at least one book is displayed. The database change happens on the server; removing the list item updates the current page without requiring a full reload.

The existing `sendUpdate` function is shared by PUT, PATCH, and DELETE. After checking `response.ok`, it finds the button for the selected book. It handles DELETE before the generic `selectedBook = data` update code. This order matters: a DELETE response contains `id` and `message`, while the PUT/PATCH response contains the book's `id`, `title`, and `author`.

The UI update happens only after the server responds successfully. In `static/js/books.js`, the DELETE-specific branch comes after the response succeeds and the selected `bookButton` is found, but before the generic code that copies `data.title` and `data.author` into the page:

```javascript
if (method === "DELETE") {
    bookButton.closest(".book-item").remove();

    const bookCount = document.getElementById("book-count");
    const newCount = Number(bookCount.dataset.count) - 1;
    bookCount.dataset.count = newCount;
    bookCount.textContent = newCount === 0
        ? "There are no books in your collection yet."
        : `${newCount} book${newCount === 1 ? "" : "s"} in your collection.`;
            document.getElementById("book-guidance").hidden = newCount === 0;

    selectedBook = null;
    hideEditPanels();
    updateStatus.textContent = data.message;
    return;
}
```

`bookButton` is the button that displays the selected book. Its closest ancestor with class `book-item` is the `<li>` containing both the book button and its action buttons. Calling `.remove()` on that `<li>` removes the deleted book entry from the page. It does not remove a tag from the `index.html` template; it removes the rendered instance from the browser's current DOM.

This runs only after `response.ok` is true, so a failed DELETE (such as a 404) leaves the book visible. After removing the item, JavaScript updates the displayed count and hides the `book-guidance` subtitle if no books remain. The count paragraph already displays the empty-state message, so no extra list item is created. JavaScript also clears the selection, displays the message returned by the API, and returns early. That `return` prevents the remaining PUT/PATCH response code from trying to read `data.title` and `data.author`, which the DELETE response does not contain.

The same guidance message is kept in sync when books are added. `index.html` initially hides it if the server renders an empty list, `app.js` shows it after a successful POST adds a book, and `books.js` hides it after deleting the last book.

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

To practice, recreate this flow for another resource. Check that your solution:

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
