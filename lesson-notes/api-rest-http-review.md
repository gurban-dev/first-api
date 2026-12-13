# API, REST, and HTTP Requests: A Project Review

This review connects the ideas behind APIs, REST, and HTTP to the book application. It explains how a POST request travels from the browser to SQLite, and gives a practical plan for building another resource API.

## Learning goals

After reading this, you should be able to:

- Explain what an API, FastAPI, a web API, and a REST API are.
- Describe how HTTP methods and URLs identify an operation on a resource.
- Trace a POST request from a browser form into a database row and back.
- Describe the current book routes accurately, including the difference between an HTML page and a JSON API response.
- Plan and implement a small resource-oriented API of your own.

## What is an API?

An **API** (Application Programming Interface) is a defined way for one piece of software to request a service or information from another piece of software. It describes what requests can be made and what responses or results to expect.

An API does not have to use the web. A Python package has an API: its functions and classes are the ways another program can use it. An operating system also provides APIs. A **web API** is an API that software accesses over a network, commonly using HTTP.

### What is FastAPI?

**FastAPI** is a Python web framework for building HTTP APIs and web applications. In this project it:

- Connects an HTTP method and URL to a Python function using route decorators such as `@router.post(...)` and `@router.patch(...)`.
- Reads request data, including JSON, and converts it into Python values.
- Uses Pydantic models to validate request data.
- Converts returned Python dictionaries into JSON HTTP responses.
- Produces useful error responses when a route raises `HTTPException` or request validation fails.

FastAPI is the tool used to build the API; it is not itself the API or the database.

## What makes an API a REST API?

**REST** means **Representational State Transfer**. It is an architectural style for designing networked applications. A **REST API** is an API designed around REST's constraints. In everyday web development, people often use “REST API” to mean a web API that identifies resources with URLs and uses standard HTTP methods to operate on those resources.

An API is the general idea: a software interface. REST describes one particular way to design such an interface. Every REST API is an API, but not every API is a REST API. For example, a Python library API is an API but is not a REST API because it is not a network interface designed around REST.

REST is not a programming language, a database, or a framework like FastAPI. JSON is also not required by REST; it is simply a common format for sending a resource representation.

### REST ideas to apply in practice

- **Resources:** Model the things the API manages, such as books, students, or courses.
- **Resource URLs:** Use URLs to identify a collection or an individual resource. For example, `/books` can identify the collection and `/books/12` can identify book 12.
- **Standard methods:** Use HTTP methods to describe the operation instead of putting the operation in the URL.
- **Representations:** Send or receive a representation of the resource, commonly JSON.
- **Stateless requests:** Each request carries the information the server needs to handle it. For example, a book ID is in the URL and submitted book fields are in the request body. The server does not depend on remembering a previous request from that client.
- **Client and server separation:** The browser presents the interface; the server validates requests and works with the database. They communicate through the API contract.

REST also describes cacheable responses and layered systems; those ideas matter in larger applications but are not required to understand this book CRUD flow. A complete REST design involves more than choosing URLs and method names. The resource-oriented patterns below are a practical starting point.

## HTTP requests and responses

An HTTP request usually includes:

1. A **method**, which communicates the kind of operation requested.
2. A **path**, which identifies the page or resource.
3. Optional **headers**, which describe the request or its content. For JSON, the client commonly sends `Content-Type: application/json`.
4. An optional **body**, which carries data such as a new book's title and author.

The server sends an HTTP response containing a **status code**, optional headers, and often a response body. A success response may contain JSON; an error response may contain a message explaining what went wrong.

## HTTP methods used for resource operations

| Method | Typical purpose | Example resource-oriented path | Request body |
| --- | --- | --- | --- |
| GET | Retrieve a resource or collection | `GET /books` | Usually none |
| POST | Create a resource in a collection | `POST /books` | New resource fields |
| PUT | Replace a resource's representation | `PUT /books/12` | Full replacement fields |
| PATCH | Change part of a resource | `PATCH /books/12` | Fields to change |
| DELETE | Remove a resource | `DELETE /books/12` | Usually none |

GET is intended to retrieve data without changing it. Repeating a GET should not create another resource. PUT and DELETE are defined as idempotent operations: repeating them should leave the resource in the same final state, although the response status can differ (for example, the second delete may return 404). PATCH can be idempotent or not, depending on what its requested change means. POST is not generally idempotent: repeating a create request can create multiple resources.

## The routes in this project

The router is included from `app/main.py` with `app.include_router(books.router)`, without a URL prefix. Therefore the route paths below are the paths the browser calls.

| Method and path | What this project does | Response |
| --- | --- | --- |
| `GET /view-books` | `pages.py` reads the book rows and renders `templates/index.html` as HTML. | HTML page |
| `POST /create-book` | Validates and inserts a new book. | JSON with the new ID, title, and author; currently status 200 |
| `PUT /replace-book/{book_id}` | Replaces both the title and author for the selected ID. | Updated book as JSON; 404 if the ID is missing |
| `PATCH /update-book/{book_id}` | Updates exactly one of title or author, as enforced by this route. | Updated book as JSON; 404 if missing, 422 if the request is invalid |
| `DELETE /delete-book/{book_id}` | Deletes the row for the selected ID. | JSON with the ID and success message; 404 if the ID is missing |

The `GET /view-books` route is a **page route**, not a JSON endpoint for retrieving the book collection. It returns HTML after putting database rows into the Jinja template. This app currently has no GET book-collection API such as `GET /books` that returns all books as JSON. A route shown in an exercise template is not automatically implemented in the application.

The book API uses action words in paths such as `/create-book` and `/replace-book/{book_id}`. Those are the actual paths in this project. A more resource-oriented REST design would usually use the noun `/books` and let the method describe the action:

The app uses standard HTTP methods for CRUD operations and demonstrates REST concepts, but its action-oriented route names are less resource-oriented than the conventional REST-style paths below.

| Operation | A conventional resource-oriented route |
| --- | --- |
| List books | `GET /books` |
| Create a book | `POST /books` |
| Replace book 12 | `PUT /books/12` |
| Change one field of book 12 | `PATCH /books/12` |
| Delete book 12 | `DELETE /books/12` |

This table is a design example, not a description of the current route paths. When implementing a route, its decorator and the frontend `fetch()` URL must agree exactly.

## How a POST request creates a database row

Here is the full flow when someone adds a book from the current page:

```text
Browser form
  -> app.js sends POST /create-book with JSON
  -> FastAPI matches the route and validates BookCreate
  -> create_book() executes an SQL INSERT through SQLite
  -> SQLite assigns an ID and the application commits
  -> FastAPI returns the new book as JSON
  -> app.js adds the returned book to the visible page
```

### Step by step

1. **The user submits the form.** `static/js/app.js` handles the form's `submit` event, prevents the browser's default page navigation, trims the title and author, and checks that both are present.

2. **The browser sends an HTTP request.** The JavaScript calls `fetch("/create-book", ...)` with method `POST`, the `Content-Type: application/json` header, and a JSON body such as:

   ```json
   {"title": "Why Nations Fail", "author": "Daron Acemoglu and James Robinson"}
   ```

   `JSON.stringify()` converts the JavaScript object into the text sent in the HTTP body. The browser does not connect directly to SQLite.

3. **FastAPI routes and validates the request.** `app/main.py` has included `books.router`. FastAPI sees `POST /create-book` and calls `create_book()` in `app/routers/books.py`. The parameter `book: BookCreate` tells FastAPI to validate the JSON using the Pydantic model in `app/schemas.py`. Invalid or missing fields produce a 422 response, and the route does not insert a row.

4. **The route asks SQLite to insert the row.** `create_book()` calls `get_connection()` from `app/database.py`, then runs:

   ```python
   cursor = connection.execute(
       "INSERT INTO books (title, author) VALUES (?, ?)",
       (book.title, book.author)
   )
   ```

   The `?` marks a parameter placeholder. SQLite receives the values separately from the SQL statement, which avoids building SQL by concatenating user input. The `books` table has an auto-incrementing integer `id`, so SQLite assigns a unique ID to this row.

5. **The change is committed.** `connection.commit()` saves the transaction to the database file. The route reads the generated ID from `cursor.lastrowid`, closes the connection, and returns a Python dictionary containing the ID, title, and author.

6. **FastAPI sends the response.** FastAPI converts the dictionary into JSON and sends it to the browser. This route currently returns the default status `200 OK`. A REST API commonly uses `201 Created` for a successful creation; this project has not set that status explicitly.

7. **The browser updates its page.** `app.js` reads and checks the response JSON. If the request succeeded, `addBookToList(data)` creates the new book's HTML elements and updates the displayed count. This DOM update makes the result visible immediately; the durable row was created by the server-side database operation.

## Where is the database?

The **server** is the computer or environment running the FastAPI Python process. During local development, the browser and the server may both be on the same computer (`127.0.0.1` means this computer). In a deployed application, the server may run on a different machine or in a container.

SQLite is an embedded database: the data is stored in a file that the server-side Python process opens. The browser does not store or directly access this database file. The `books` table is created by `initialize_database()` in `app/database.py` when the application starts.

There is an important path detail in the current project:

- `app/database.py` defines `DATABASE_PATH` as the `books.db` file beside `database.py` (`app/books.db`).
- However, `get_connection()` currently calls `sqlite3.connect("books.db")`, which uses a path relative to the server process's **current working directory**. It does not use `DATABASE_PATH`.
- `lesson-notes/getting-started.md` says to start the server after changing into `app/`; with that command, the connection opens `app/books.db`.
- `lesson-notes/project-structure.md` shows a command run from the project root; with that command, the same relative connection opens `first-api/books.db` instead.

Both files currently exist in this checkout, so starting the app from different directories can show different book data. To make the file location predictable, a developer can change `get_connection()` to pass `DATABASE_PATH` to `sqlite3.connect()`. This review describes the current behavior; it does not change the database code.

## A practical plan for creating another REST API

Use this sequence for a resource such as students or courses:

1. **Define the resource and table.** Decide what fields it has and give each row a stable unique ID.
2. **Choose resource paths.** A common design is a collection path (`/students`) and an individual path (`/students/{student_id}`). Use the HTTP method to say what should happen.
3. **Define request models.** Use Pydantic models to validate input. For example, create/replace models generally require all fields; a patch model allows only the fields that can change.
4. **Implement each route.** GET selects data, POST inserts a row, PUT replaces fields, PATCH updates supplied fields, and DELETE removes the selected row. Use parameterized SQL and include a `WHERE id = ?` for operations on one row.
5. **Handle outcomes.** Commit successful writes, close database connections, return useful representations or messages, use 404 for a missing resource, and let validation errors return an appropriate 4xx response.
6. **Connect the router.** Put related routes in an `APIRouter` and include that router in the FastAPI app in `app/main.py`.
7. **Connect the client.** Use `fetch()` with the correct method, path, headers, and JSON body. Check `response.ok` before updating the page to show a successful result.
8. **Check each operation.** Try valid data, invalid data, an unknown ID, and repeated requests. Confirm both the HTTP response and the resulting database state.

### Suggested status codes

- `200 OK`: request succeeded and the response includes a representation or message.
- `201 Created`: a new resource was created successfully.
- `204 No Content`: request succeeded and there is intentionally no response body, often used for DELETE.
- `404 Not Found`: the requested resource ID does not exist.
- `422 Unprocessable Content`: the request reached the application but failed validation (FastAPI commonly uses 422 for validation errors).

Choose one success-response design and make the frontend match it. For example, if DELETE returns `204 No Content`, JavaScript must not call `response.json()`; if it returns the JSON message used in this app, the client can parse and display that message.

## Review questions

1. Is every API a REST API? Explain the difference.
2. What does FastAPI do between receiving a POST request and calling `create_book()`?
3. Why does the browser send JSON to the FastAPI route instead of opening the SQLite file itself?
4. What does `connection.commit()` do, and why does the route read `cursor.lastrowid`?
5. Why is `GET /view-books` different from a JSON `GET /books` endpoint?
6. Which fields does this project's PUT request send? Which field does its PATCH request send?
7. Where does `sqlite3.connect("books.db")` find the file, and why can two start commands create or open different databases?
8. Design the five routes for a resource of your choice. State the method, URL, body, and likely success or error status for each.

## Related notes

- [HTTP basics](http.md)
- [Five HTTP methods exercise template](http-methods-template.md)
- [DELETE request walkthrough](delete.md)
- [Project structure](project-structure.md)
