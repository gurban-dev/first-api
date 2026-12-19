# API, REST, and HTTP Requests: Project Review

This guide connects APIs, REST, and HTTP to the book application. It
traces a `POST` request from the browser to SQLite and outlines how to
build another resource-oriented API.

## Learning goals

By the end, you should be able to:

-   Explain APIs, web APIs, FastAPI, and REST APIs.
-   Explain how URLs and HTTP methods identify operations on resources.
-   Trace a browser request into a SQLite row and back.
-   Distinguish an HTML page route from a JSON API route.
-   Plan and build a small resource-oriented API.

## What is an API?

An **API (Application Programming Interface)** defines how one piece of
software can request information or a service from another. It describes
the available requests and the results to expect.

An API does not have to use the web. A Python package has an API through
its functions and classes. A **web API** is accessed over a network,
commonly using HTTP.

### What is FastAPI?

**FastAPI** is a Python web framework for building HTTP APIs and web
applications. It:

-   Connects HTTP methods and URLs to Python functions using route
    decorators.
-   Reads request data, including JSON, and converts it into Python
    values.
-   Uses Pydantic models to validate request data.
-   Converts returned Python data into HTTP responses, commonly JSON.
-   Produces error responses for validation failures and raised
    `HTTPException`s.

FastAPI is the tool used to build the API. It is not the API or the
database.

# What Makes an API a REST API?

## 1. Understanding REST

**REST** stands for **Representational State Transfer**. It is an
architectural style for designing networked applications.

A **REST API** is designed around REST's architectural constraints. In
everyday web development, the term commonly refers to APIs that identify
resources with URLs and use standard HTTP methods to interact with them.

Imagine a library application that lets users create, retrieve, update,
and delete books.

An action-oriented design might use:

``` http
GET    /view-books
GET    /view-book?id=1
POST   /create-book
DELETE /delete-book?id=1
```

The term action-based API design means the URLs explicitly describe
the action that the API endpoint performs.

A more resource-oriented design uses:

``` http
GET    /books
GET    /books/1
POST   /books
DELETE /books/1
```

REST separates the resource from the operation: the URL identifies the
resource, and the HTTP method describes what the client wants to do.

### What is a resource?

A **resource** is information or an object that an API lets a client
access or manage. In simpler terms, it is something the application
manages or provides information about.

In the library application:

-   A book is a resource.
-   `/books` identifies the collection of books.
-   `/books/1` identifies the book with ID `1`.

Common HTTP methods include:

  Method     Purpose
  ---------- -----------------------------
  `GET`      Retrieve a resource
  `POST`     Create a resource
  `PUT`      Replace a resource
  `PATCH`    Partially update a resource
  `DELETE`   Delete a resource

### API versus REST API

An API is a general software interface. REST is one architectural style
for designing networked APIs. Every REST API is an API, but not every
API is a REST API.

It's called an interface because it is a defined way for two things to
interact with each other.

An ATM's screen and keypad provide an interface for interacting with
the banking system.

A networked API is an API that allows separate applications or computers
to communicate over a network.

A network is simply a group of connected devices that can communicate
with one another.

For example, a Python library API exposes functions and classes to other
Python code, but it is not a REST API because it is not a network
interface designed around REST.

REST is not a programming language, database, or framework like FastAPI.
It is a set of guidelines for designing APIs.

REST APIs often use JSON to send and receive data, but JSON is not
required. Other data formats can be used as well.

### Why is REST chosen over action-based APIs?

REST is widely used because it:

• Provides a familiar and consistent way to structure APIs.
• Organizes APIs around resources and uses standard HTTP methods to
  interact with them.
• Makes APIs easier for developers to understand, use, and maintain.
• Allows developers to apply familiar conventions when working with
  different APIs.

Action-based APIs can also be consistent, but REST provides a widely
adopted approach that developers already understand.

## 2. REST principles in a FastAPI application

These principles are a practical starting point for a resource-oriented
API.

### 1. Resources and database structure

Model the things the application manages, such as books, students, or
courses.

A **database model** describes how information is organized and stored.
With Python's built-in `sqlite3` module, the table can be defined using
SQL:

```python
connection.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL
    )
""")
```

This creates a `books` table with three columns.

The Pydantic models in `app/schemas.py` are **not** database models:

-   `BookCreate` validates data submitted when creating a book.
-   `BookPatch` validates data submitted when partially updating a book.
-   `BookResponse` defines the structure of data returned to the client.

The SQLite table defines how information is stored. Pydantic schemas
define how information is exchanged through the API.

### 2. Resource URLs

Use URLs to identify a collection or an individual resource:

``` http
/books
/books/12
```

Use nouns to identify resources rather than putting operations in the
URL.

-   `/books` is the noun that identifies the collection.
-   `/books/12` identifies book `12`.

### 3. Standard HTTP methods

Use the method to describe the operation:

  Method     Endpoint      Operation
  ---------- ------------- --------------------------
  `GET`      `/books`      Retrieve all books
  `GET`      `/books/12`   Retrieve book 12
  `POST`     `/books`      Create a book
  `PUT`      `/books/12`   Replace book 12
  `PATCH`    `/books/12`   Partially update book 12
  `DELETE`   `/books/12`   Delete book 12

FastAPI provides decorators such as `@app.get()`, `@app.post()`,
`@app.put()`, `@app.patch()`, and `@app.delete()`.

### 4. Representations

A representation is the information about a resource exchanged between
the client and server. JSON (JavaScript Object Notation) is common.

The client might send:

``` json
{
    "title": "Clean Code",
    "author": "Robert C. Martin"
}
```

The server might respond:

``` json
{
    "id": 12,
    "title": "Clean Code",
    "author": "Robert C. Martin"
}
```

Use Pydantic schemas to validate incoming data and define outgoing
response structures.

### 5. Stateless requests

Each request must contain the information the server needs to process
it.

For example:

``` http
PATCH /books/12
```

``` json
{
    "title": "Clean Architecture"
}
```

The URL identifies the book, and the body contains the change. The
server should not need to remember a previous request from that client
to process the current one.

Stateless does not mean the server cannot store data. The server can
still save books in an SQLite database. It simply means that each
request must contain the information the server needs to process it.
The server does not depend on remembering information from previous
requests.

### 6. Client-server separation

Keep frontend and backend responsibilities separate.

**Frontend (client):** - Displays the user interface and forms. - Sends
HTTP requests. - Displays responses and errors.

**Backend (server):** - Receives requests and validates data. - Executes
application logic. - Communicates with the database. - Returns HTTP
responses.

They communicate through an API: an agreed-upon set of rules that
defines how the frontend and backend exchange information.

# FastAPI REST API Implementation Checklist

Inspect your code and check each item that applies.

## A. Resources and database

-   [ ] Have I identified the resources my application manages?
-   [ ] Have I created the corresponding SQLite tables?
-   [ ] Does each record have a stable identifier, such as an
    automatically generated ID?
-   [ ] Have I kept database structure separate from Pydantic schemas?
-   [ ] Do my Pydantic schemas validate input and structure responses?

## B. Resource URLs

-   [ ] Do URLs identify resources rather than operations?
-   [ ] Do collection URLs use nouns, such as `/books`?
-   [ ] Do individual resource URLs include an ID, such as `/books/12`?
-   [ ] Have I avoided operation-oriented paths such as `/create-book`
    and `/delete-book`?

## C. HTTP methods

-   [ ] Does `GET` retrieve resources?
-   [ ] Does `POST` create resources?
-   [ ] Does `PUT` replace an existing resource?
-   [ ] Does `PATCH` partially update a resource?
-   [ ] Does `DELETE` remove a resource?
-   [ ] Do different methods operate on the same resource URL where
    appropriate?

## D. Representations and validation

-   [ ] Do Pydantic schemas validate incoming request data?
-   [ ] Have I defined appropriate response schemas?
-   [ ] Do I return resource data in a consistent format, commonly JSON?
-   [ ] Do I validate required fields, data types, and field lengths?
-   [ ] Can clients avoid supplying values generated by the database,
    such as IDs?
-   [ ] Do I return appropriate status codes, such as `200`, `201`,
    `204`, `404`, and `422`?

## E. Stateless requests

-   [ ] Does each request contain the information needed to process it?
-   [ ] Do I identify resources through URL parameters rather than
    relying on previous requests?
-   [ ] Does the request body contain submitted data when needed?
-   [ ] If authentication is used, does each protected request include
    the required credentials?
-   [ ] Do I avoid relying on server-side client session state between
    requests?

## F. Client-server separation

-   [ ] Is the frontend responsible for presenting the interface?
-   [ ] Is the backend responsible for validation, application logic,
    and database operations?
-   [ ] Can the frontend use the API without knowing how the database
    works?
-   [ ] Is the API contract consistent for different clients?

## G. Additional considerations

-   [ ] Have I considered which `GET` responses can safely be cached?
-   [ ] Have I considered intermediary components such as proxies and
    load balancers?
-   [ ] Do I understand the REST uniform interface and HATEOAS at a
    basic level?

## Final assessment

Before considering the application complete, be able to explain:

1.  What resources does my application manage?
2.  How do my URLs identify those resources?
3.  Why do I use HTTP methods instead of putting operations in URLs?
4.  How do Pydantic schemas validate and structure API data?
5.  How does the application keep requests stateless?
6.  How are frontend and backend responsibilities separated?

The goal is not simply to build CRUD operations. You should understand
why the URLs, HTTP methods, representations, and request-handling
approach follow REST-oriented design principles.

# HTTP Requests and Responses

An HTTP request usually contains:

1.  **Method:** The requested operation.
2.  **Path:** The page or resource being requested.
3.  **Headers:** Metadata about the request or its content. JSON
    requests commonly use `Content-Type: application/json`.
4.  **Body:** Optional data, such as a new book's title and author.

An HTTP response contains a **status code**, optional headers, and often
a body. The body may contain JSON or an error message.

## HTTP methods and resource operations

  --------------------------------------------------------------------------
  Method            Typical purpose   Example              Request body
  ----------------- ----------------- -------------------- -----------------
  `GET`             Retrieve a        `GET /books`         Usually none
                    resource or                            
                    collection                             

  `POST`            Create a resource `POST /books`        New resource
                                                           fields

  `PUT`             Replace a         `PUT /books/12`      Full replacement
                    resource                               

  `PATCH`           Partially update  `PATCH /books/12`    Fields to change
                    a resource                             

  `DELETE`          Remove a resource `DELETE /books/12`   Usually none
  --------------------------------------------------------------------------

`GET` should retrieve data without changing it. `PUT` and `DELETE` are
idempotent: repeating the operation should leave the resource in the
same final state, although the response may differ. `PATCH` may or may
not be idempotent, depending on the change. `POST` is not generally
idempotent; repeating a create request can create multiple resources.

# The Routes in This Project

The router is included in `app/main.py` using
`app.include_router(books.router)` without a URL prefix. The paths below
are therefore the paths the browser calls.

  -----------------------------------------------------------------------------------
  Method and path                   What it does              Response
  --------------------------------- ------------------------- -----------------------
  `GET /view-books`                 `pages.py` reads book     HTML page
                                    rows and renders          
                                    `templates/index.html`.   

  `POST /create-book`               Validates and inserts a   JSON with new ID,
                                    book.                     title, and author;
                                                              currently `200`

  `PUT /replace-book/{book_id}`     Replaces the title and    Updated book as JSON;
                                    author for the selected   `404` if missing
                                    ID.                       

  `PATCH /update-book/{book_id}`    Updates one of the title  Updated book as JSON;
                                    or author fields, as      `404` if missing, `422`
                                    enforced by the route.    if invalid

  `DELETE /delete-book/{book_id}`   Deletes the selected row. JSON success message;
                                                              `404` if missing
  -----------------------------------------------------------------------------------

`GET /view-books` is a **page route**, not a JSON endpoint. It returns
HTML rendered with a Jinja template. The project currently has no
`GET /books` endpoint that returns the collection as JSON.

The current API uses action-oriented paths such as `/create-book` and
`/replace-book/{book_id}`. It uses standard HTTP methods for CRUD
operations, but its paths are less resource-oriented than these
conventional REST-style routes:

  Operation                     Resource-oriented route
  ----------------------------- -------------------------
  List books                    `GET /books`
  Create a book                 `POST /books`
  Replace book 12               `PUT /books/12`
  Change one field of book 12   `PATCH /books/12`
  Delete book 12                `DELETE /books/12`

This is a design example, not a description of the current routes. The
FastAPI route decorator and frontend `fetch()` URL must match exactly.

# How a POST Request Creates a Database Row

When a user adds a book from the current page, the request follows this
path:

``` text
Browser form
  -> app.js sends POST /create-book with JSON
  -> FastAPI matches the route and validates BookCreate
  -> create_book() inserts a row into SQLite
  -> SQLite assigns an ID and the application commits
  -> FastAPI returns the new book as JSON
  -> app.js adds the book to the page
```

## Step by step

1.  **The user submits the form.** `static/js/app.js` handles the
    `submit` event, prevents normal page navigation, trims the title and
    author, and checks that both are present.

2.  **The browser sends the request.** JavaScript calls
    `fetch("/create-book", ...)` with method `POST`, the
    `Content-Type: application/json` header, and a JSON body:

    ``` json
    {
        "title": "Why Nations Fail",
        "author": "Daron Acemoglu and James Robinson"
    }
    ```

    `JSON.stringify()` converts the JavaScript object into text for the
    request body. The browser does not connect directly to SQLite.

3.  **FastAPI routes and validates the request.** `app/main.py` includes
    `books.router`. FastAPI matches `POST /create-book` to
    `create_book()` in `app/routers/books.py`. The parameter
    `book: BookCreate` tells FastAPI to validate the JSON using the
    Pydantic model in `app/schemas.py`. Invalid data produces a `422`
    response and is not inserted.

4.  **The route inserts the row.** `create_book()` calls
    `get_connection()` from `app/database.py` and executes:

    ``` python
    cursor = connection.execute(
        "INSERT INTO books (title, author) VALUES (?, ?)",
        (book.title, book.author)
    )
    ```

    The `?` characters are parameter placeholders. SQLite receives the
    values separately from the SQL statement, avoiding SQL string
    concatenation with user input. The table's auto-incrementing `id` is
    generated by SQLite.

5.  **The change is committed.** `connection.commit()` saves the
    transaction. The route reads the generated ID from
    `cursor.lastrowid`, closes the connection, and returns a dictionary
    containing the ID, title, and author.

6.  **FastAPI sends the response.** FastAPI converts the dictionary to
    JSON. The route currently returns the default `200 OK`; a successful
    creation commonly uses `201 Created`, which this project has not
    explicitly set.

7.  **The browser updates the page.** `app.js` checks the response. On
    success, `addBookToList(data)` creates the new book's HTML elements
    and updates the displayed count. The database row was created by the
    server; the DOM update makes it visible immediately.

# Where Is the Database?

The **server** is the computer or environment running the FastAPI
process. During local development, the browser and server may be on the
same computer (`127.0.0.1`). In a deployed application, the server may
run on another machine or in a container.

SQLite is an embedded database. Its data is stored in a file opened by
the server-side Python process. The browser does not store or directly
access that file. `initialize_database()` in `app/database.py` creates
the `books` table when the application starts.

## Database path in the current project

There is an important path difference:

-   `app/database.py` defines `DATABASE_PATH` as `app/books.db`, beside
    `database.py`.
-   However, `get_connection()` currently calls
    `sqlite3.connect("books.db")`, which resolves the path relative to
    the server's **current working directory**, not `DATABASE_PATH`.
-   `lesson-notes/getting-started.md` says to start the server from
    `app/`, which opens `app/books.db`.
-   `lesson-notes/project-structure.md` shows a command run from the
    project root, which opens `first-api/books.db`.

Both files exist in this checkout. Starting the app from different
directories can therefore show different data. To make the location
predictable, `get_connection()` can pass `DATABASE_PATH` to
`sqlite3.connect()`. This review describes the current behavior; it does
not change the code.

# Plan for Building Another Resource API

For a resource such as students or courses:

1.  **Define the resource and table.** Choose its fields and give each
    row a unique ID.
2.  **Choose resource paths.** Use a collection path, such as
    `/students`, and an individual path, such as
    `/students/{student_id}`.
3.  **Define request schemas.** Use Pydantic to validate input. Create
    and replace models generally require all fields; a patch model
    allows only fields that can change.
4.  **Implement the routes.** GET selects data, POST inserts a row, PUT
    replaces fields, PATCH updates supplied fields, and DELETE removes
    the selected row. Use parameterized SQL and `WHERE id = ?` for
    operations on one row.
5.  **Handle outcomes.** Commit successful writes, close database
    connections, return useful responses, use `404` for missing
    resources, and return appropriate validation errors.
6.  **Connect the router.** Put related routes in an `APIRouter` and
    include it in `app/main.py`.
7.  **Connect the client.** Use `fetch()` with the correct method, path,
    headers, and JSON body. Check `response.ok` before showing success.
8.  **Test each operation.** Try valid data, invalid data, an unknown
    ID, and repeated requests. Check both the HTTP response and database
    state.

## Suggested status codes

-   `200 OK`: The request succeeded and the response includes a
    representation or message.
-   `201 Created`: A resource was created.
-   `204 No Content`: The request succeeded and there is no response
    body, often used for DELETE.
-   `404 Not Found`: The requested resource does not exist.
-   `422 Unprocessable Content`: The request failed validation. FastAPI
    commonly uses `422` for validation errors.

Choose a response format and make the frontend match it. For example, if
DELETE returns `204 No Content`, JavaScript must not call
`response.json()`. If it returns a JSON message, the client can parse
and display that message.

# Review Questions

1.  Is every API a REST API? Explain.
2.  What does FastAPI do between receiving a POST request and calling
    `create_book()`?
3.  Why does the browser send JSON to FastAPI instead of opening the
    SQLite file?
4.  What does `connection.commit()` do, and why does the route read
    `cursor.lastrowid`?
5.  Why is `GET /view-books` different from a JSON `GET /books`
    endpoint?
6.  Which fields does this project's PUT request send? Which field does
    its PATCH request send?
7.  Where does `sqlite3.connect("books.db")` find the file, and why can
    different start commands open different databases?
8.  Design five routes for a resource of your choice. State the method,
    URL, body, and likely success or error status for each.

## Related notes

-   [HTTP basics](http.md)
-   [Five HTTP methods exercise template](http-methods-template.md)
-   [DELETE request walkthrough](delete.md)
-   [Project structure](project-structure.md)
