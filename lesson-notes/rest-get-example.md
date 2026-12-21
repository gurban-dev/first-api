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

# GET One Book in a Resource-Oriented FastAPI

This example shows how a client retrieves one particular book. It uses
`GET /books/{book_id}`: the URL identifies the book, and the HTTP method
says the client wants to read it.

The GET route is one part of a complete books API. Requirements about
creating, replacing, partially updating, and deleting books are met by
the other methods on the same resource URLs, shown below.

## Resource and database

The application manages books. SQLite stores them in a table with a
stable, database-generated ID:

```sql
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL
)
```

The SQL table is the database structure. Pydantic schemas describe data
that comes into and goes out of the API; they are separate from the
table definition.

Term      What it is                  Responsibility
SQL	      Query language	            Defines database operations.
SQLite	  Database management system  Stores and manages data.
sqlite3	  Python module	              Allows Python to interact with SQLite.

## Define the response schema

A response schema defines the structure and validation rules for the
data your API sends back to a client.

Add a response schema to `app/schemas.py`. A client does not submit the
ID when creating a book because SQLite creates it. The ID is included
when a book is returned:

```python
from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=120)


class BookResponse(BaseModel):
    id: int
    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=120)
```

`BookCreate` validates submitted fields and their lengths. `BookResponse`
defines the consistent JSON shape returned for a book.

## Add the single-book GET route

In `app/routers/books.py`, import `BookResponse` and add this route:

```python
from fastapi import APIRouter, HTTPException

from app.database import get_connection
from app.schemas import BookResponse

router = APIRouter()


@router.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int):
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
```

The parameter `book_id: int` makes FastAPI check that the path value is
an integer. A value such as `/books/not-a-number` gets a `422
Unprocessable Entity` response. The SQL placeholder keeps the ID as a
query parameter rather than combining it into SQL text. The response
model makes FastAPI validate and serialize the returned book.

.fetchone() is a method provided by Python's sqlite3 module. It
retrieves the next single row from the results of a SQL query.

Since an SQL query can return multiple rows, and .fetchone()
allows you to retrieve those rows one at a time.

Suppose the following tuple is returned by SQLite and assigned to `row`:

```python
(1, "The Hobbit", "J.R.R. Tolkien")
```

By default, SQLite returns query results as tuples, meaning you must access individual values using numerical indexes (e.g., `row[0]`, `row[1]`, and `row[2]`).

Converting the SQLite row into a Python dictionary makes the data easier to work with because you can access values using meaningful column names (e.g., `book["id"]`, `book["title"]`, and `book["author"]`).

This also makes it convenient for FastAPI and Pydantic to work with the returned data. FastAPI can validate the dictionary against the `BookResponse` schema and serialize it into JSON before sending it to the client.

## Make a request

Suppose the database has this row:

```text
id = 12, title = "Clean Code", author = "Robert C. Martin"
```

The client can request it with HTTP:

```http
GET /books/12 HTTP/1.1
Host: example.test
Accept: application/json
```

Or with `curl` against a local server:

```bash
curl -i http://127.0.0.1:8000/books/12
```

A successful response is `200 OK` with JSON:

```json
{
  "id": 12,
  "title": "Clean Code",
  "author": "Robert C. Martin"
}
```

If ID `12` does not exist, the response is `404 Not Found`. GET does not
need a request body: the URL contains the information needed to identify
the book.

## Resource URLs and methods for the complete API

Use the same resource URLs for the relevant methods:

| Method | URL | Purpose | Typical result |
| --- | --- | --- | --- |
| `GET` | `/books` | List books | `200 OK` and JSON list |
| `GET` | `/books/{book_id}` | Retrieve one book | `200 OK`, or `404 Not Found` |
| `POST` | `/books` | Create a book | `201 Created` and the new book |
| `PUT` | `/books/{book_id}` | Replace a book | `200 OK` with the book, or `404` |
| `PATCH` | `/books/{book_id}` | Partially update a book | `200 OK` with the book, or `404` |
| `DELETE` | `/books/{book_id}` | Delete a book | `204 No Content`, or `404` |

For example, a POST request body contains only client-supplied fields:

```json
{
  "title": "Clean Code",
  "author": "Robert C. Martin"
}
```

It omits `id`, which the database generates. Pydantic validates request
bodies such as POST, PUT, and PATCH; the GET request has no submitted
book fields to validate. Invalid body fields or types produce `422`.
Return `201` after creation, `200` for successful retrieval or an
update that returns a representation, `204` for successful deletion
with no response body, and `404` when the requested book is absent.

## How the design meets the checklist

- **Resources and database:** `books` is the managed resource, SQLite
  stores it in a `books` table, and each row has an automatically
  generated stable ID. SQL structure and Pydantic schemas are distinct.
- **Resource URLs:** `/books` names the collection and `/books/12`
  names one book. URLs use nouns; methods express the operation.
- **HTTP methods:** GET reads, POST creates, PUT replaces, PATCH makes a
  partial update, and DELETE removes. The collection and individual
  resource URLs are reused where appropriate.
- **Representations and validation:** JSON is returned consistently.
  Pydantic validates submitted data and defines response shape; fields
  have types and length bounds. The database supplies IDs. Use `200`,
  `201`, `204`, `404`, and `422` for the outcomes described above.
- **Stateless requests:** `/books/12` identifies the resource on every
  request. A write request carries its data in its own body. If the API
  later requires authentication, each protected request must carry its
  credentials; book lookup does not depend on remembered client session
  state.
- **Client-server separation:** The frontend displays book information
  and sends HTTP requests. FastAPI validates input, applies application
  rules, and reads or changes SQLite. Clients use the documented HTTP
  contract and JSON schemas without needing to know the database layout.

The GET example demonstrates retrieval of one book. The checklist items
for POST, PUT, PATCH, and DELETE apply to their corresponding routes in
the complete API, not to a GET request alone.