# 41-Minute Live Demonstration: A Book API in VS Code

## Demonstration goal

Use **Visual Studio Code** as the main tool. Demonstrate a professional
workflow: orient in a real Python project, trace one request through
FastAPI into SQLite, inspect the validation and response path, make an
HTTP request, and explain a resource-oriented REST design. Be precise
about the current project: it has working API patterns to discuss, but
the book CRUD URLs are currently action-oriented and the CRUD routes do
not yet declare response models. Present the REST version as a deliberate
design improvement, not as a feature already implemented.

## Before the interview

Prepare these items before sharing your screen:

- Open the project folder `first-api` in VS Code. Close unrelated tabs
  and hide personal notifications.
- Increase editor font size enough for screen sharing. Keep the Explorer,
  editor, and integrated terminal visible without crowding the code.
- Have these files easy to open: `app/main.py`,
  `app/routers/books.py`, `app/routers/pages.py`, `app/schemas.py`,
  `app/database.py`, and `lesson-notes/rest-get-example.md`.
- Have a terminal in the project root. Confirm your Python environment
  is active and dependencies are installed. Start with
  `uvicorn app.main:app --reload` if that is how you normally run this
  project. Keep the server running during the walkthrough.
- Open `http://127.0.0.1:8000/docs` in a browser tab. Swagger UI is
  generated from the current FastAPI routes. The current book routes
  are `/create-book`, `/replace-book/{book_id}`,
  `/update-book/{book_id}`, and `/delete-book/{book_id}`. Do not describe
  `/books/{book_id}` as a live route; it is the REST design shown in the
  markdown example, not currently registered in the application.
- If the database has no sample record, create one through the existing
  POST endpoint in `/docs` or use the project's UI. The title and author
  are `Clean Code` and `Robert C. Martin`. Keep the generated ID visible.
- Avoid deleting or updating a record you need later. Use a disposable
  local database if you want to demonstrate writes.

Bracketed text such as `[switch to ...]` is a stage direction, not
spoken narration. The spoken script is written to be read aloud. The
timings total exactly 41 minutes; slow down for code inspection and let
the screen actions breathe instead of racing through the words.

---

## 0:00–2:00 | Opening and plan

[Share the VS Code window. Keep the project Explorer visible.]

“Hello, and thank you for the opportunity. For this demonstration I’m
using Visual Studio Code to walk through a small book service built with
Python, FastAPI, Pydantic, and SQLite.

I chose this project because it lets me show more than syntax. I can
trace a request from its HTTP method and URL, through FastAPI and
validation, into a parameterized SQL statement, and back to the client
as a response. I’ll also show how I evaluate an API contract and improve
it without confusing a proposed design with what the code currently
does.

I’ll start by orienting us in the project, then trace the application
startup and database setup. After that, I’ll inspect a route and its
Pydantic schema, make a request in the interactive API documentation,
and finish with a REST design review, tradeoffs, and next steps.

The central resource is a book. A book has a stable ID, a title, and an
author. The server owns validation and persistence. A client uses the
HTTP contract and does not need to know that the storage layer is
SQLite.”

## 2:00–5:00 | Orient in VS Code and explain the project layout

[Point at the Explorer. Expand `app`, `app/routers`, and
`lesson-notes`.]

“I’ll orient by responsibilities rather than opening files at random.
`app/main.py` creates the FastAPI application and connects routers.
`app/routers` groups endpoints by purpose. `schemas.py` defines
request-side validation models. `database.py` owns the SQLite connection
and table initialization. The `lesson-notes` directory contains the
design review and the REST GET example.

This separation makes it easier to answer a practical question: where
should a change go? A URL and HTTP behavior belong in a router. An input
shape belongs in a Pydantic schema. Table creation and connection setup
belong in the database module. Application assembly belongs in
`main.py`.

I’m using the editor as an inspection tool here. The file tree gives me
the project map, the symbol navigation can take me to definitions, and
the integrated terminal lets me run the same app without leaving the
workspace. In a larger codebase, I’d use search and go-to-definition to
follow a symbol across modules, and I’d use the Git view to review the
exact diff before committing.

This repository is intentionally small, so there is no need to add
layers just for the sake of layers. The important thing is that each
module has a clear responsibility and that a route does not need to
know how the frontend renders a page.”

## 5:00–9:00 | Application entry point and startup lifecycle

[Open `app/main.py`. Show imports, `lifespan`, `FastAPI(...)`, then the
router includes.]

“Here is the application composition root. The application imports the
book, page, and example routers and includes each router. That means the
router modules define routes, while this file assembles the app.

The lifespan context manager calls `initialize_database()` at startup.
The setup is done before the `yield`, which is where FastAPI takes over
and serves requests. If we needed shutdown cleanup, the code after the
yield would be the place to put it. In this project, each database
operation opens and closes its own connection, so the startup hook is
used to ensure the table exists rather than holding a connection for the
entire server lifetime.

The static mount handles frontend assets under `/static`. The page
router is separate from the JSON API router. That distinction matters:
an HTML page endpoint may query books and render a template; a JSON API
endpoint returns a representation intended for different clients.

FastAPI also creates OpenAPI documentation from the registered routes.
I’ll use that in a moment to inspect what the server actually exposes.
Keeping the docs generated from the same route declarations reduces the
chance that a hand-maintained endpoint list drifts away from the code.

One practical startup detail is the import path in
`uvicorn app.main:app`. It tells Uvicorn to import the `app` package,
then the `main` module, then the object named `app`. Running from the
project root makes that package path resolvable.”

## 9:00–14:00 | SQLite resource and database boundary

[Open `app/database.py`. Show `DATABASE_PATH`, `get_connection()`, and
`initialize_database()`.]

“The resource represented here is a book, stored as a row in the
`books` table. The table defines an integer primary key that SQLite
generates, plus non-null text columns for title and author.

The ID is important because it gives clients a stable way to address one
record. The client should not choose an ID during creation. The database
generates it and the API can return it.

`get_connection()` creates a SQLite connection and sets
`row_factory` to `sqlite3.Row`. That means a fetched row can be accessed
by column name and converted to a dictionary. `initialize_database()`
uses `CREATE TABLE IF NOT EXISTS`, commits the schema setup, and closes
the connection. Startup can safely ensure the table exists without
recreating existing data.

In the route, SQL uses placeholders and passes values separately. For
example, the insert route passes title and author as a tuple alongside
question-mark placeholders. This is parameterized SQL: input values are
not pasted into the SQL string. That protects the query structure and is
the right default for user-provided values.

SQLite is a reasonable fit for a small local learning project. If this
service needed concurrent writes across multiple application instances,
operational backups, or managed production availability, I would
re-evaluate the database choice. The API contract can remain stable
while the persistence layer changes. That separation is useful to both
the client and the team maintaining the service.

I also notice that `DATABASE_PATH` is defined as an absolute path, while
`get_connection()` currently opens the relative string `books.db`. That
is a concrete improvement opportunity: use `DATABASE_PATH` in the
connection call so the database location does not depend on the
process's current working directory. I would make that change in a
reviewable commit and verify startup from the supported launch
directory.”

## 14:00–19:00 | Pydantic validation and request shapes

[Open `app/schemas.py`. Show `BookCreate` and `BookPatch`.]

“These classes inherit from Pydantic’s `BaseModel`. FastAPI uses them to
parse and validate request bodies before calling route logic.

`BookCreate` requires a title and author. Both are strings, title has a
maximum of 200 characters, and author has a maximum of 120. The model
configuration strips leading and trailing whitespace. Because the
minimum length is one, an empty value is rejected after whitespace is
stripped. Invalid JSON shape or invalid field values produce a
`422 Unprocessable Entity` response before database code runs.

`BookPatch` allows either field to be omitted. The route uses
`model_dump(exclude_unset=True)` to distinguish a field the client did
not send from one it did send. It then applies an application rule that
exactly one non-null field must be supplied. That rule is more specific
than basic type validation, so it lives in route logic here.

There are two separate concepts: a database structure and an API
schema. The SQLite table says how values are stored. A Pydantic model
says which values a client may submit or which shape the API returns.
They can evolve for different reasons. For instance, a response could
include a computed link without adding a database column.

One gap in this project is that it defines input schemas but does not
yet define a `BookResponse` schema for the book CRUD routes. A response
model makes the output contract explicit and lets FastAPI validate the
shape we return. The REST example note shows an appropriate
`BookResponse` with `id`, `title`, and `author`. I’ll be careful to call
that a design example rather than claim that the route already uses it.

Another good design decision is omitting the ID from `BookCreate`.
Clients send the fields they own; the database generates the identifier.
The server then returns the created resource, including its ID.”

## 19:00–25:00 | Trace a route from HTTP to SQL and back

[Open `app/routers/books.py`. Start at `create_book`, then inspect the
SQL and returned dictionary. Scroll to `replace_book` and `update_book`.]

“This router currently exposes CRUD behavior. I’ll trace the create
path first because it shows the complete data flow.

The `@router.post` decorator registers a POST endpoint. FastAPI reads the
JSON request body and validates it as `BookCreate`. If validation fails,
the function does not run. If it succeeds, the function opens a
connection, inserts title and author using placeholders, commits the
transaction, reads SQLite’s `lastrowid`, closes the connection, and
returns a dictionary. FastAPI serializes that dictionary as JSON.

This is a clear learning example of the path from an HTTP request to a
stored row and back. In a production version, I would add an explicit
`201 Created` status and a `BookResponse` model, and I’d consider
returning a `Location` header for the new resource. I would also use
`try/finally` or a context-managed database helper consistently so a
connection closes even if a database operation raises an exception.

The PUT route requires a full `BookCreate` body and updates both title
and author. It checks `rowcount` and returns a 404 when no row matched.
The PATCH route accepts a partial schema, checks the allowed update, and
reads the updated row to return it. The DELETE route similarly checks
whether a row existed before reporting success.

Those are useful method semantics: POST creates, PUT replaces, PATCH
changes part of a resource, and DELETE removes. But the current book
paths are `/create-book`, `/replace-book/{book_id}`,
`/update-book/{book_id}`, and `/delete-book/{book_id}`. They encode the
operation in the URL. A resource-oriented design would use `/books` for
the collection and `/books/{book_id}` for an individual book, letting
the HTTP method express the operation.

That distinction is not just naming polish. A consistent resource URL
is easier for clients to predict, document, and use. It also aligns
with how HTTP tooling groups operations by method and path.”

## 25:00–30:00 | Live request in Swagger UI

[Switch to the browser at `/docs`. Expand the existing POST route. If
needed, create a sample book and note the returned ID. Then show the
current PUT, PATCH, and DELETE routes without executing destructive
ones.]

“I’m switching from source to the running application. This docs page
is generated from the routes FastAPI registered. It lets me verify the
actual method and path, inspect request body formats, and send a real
request.

I’ll create one sample book using the current POST endpoint. The body
contains title and author only; it does not contain an ID. I’ll execute
the request and inspect the status code and JSON response. The returned
ID is assigned by SQLite and can be used to address that record later.

Now I’ll point out the key validation behavior. If I leave out `author`
or send a title that is too long, the request should be rejected with a
422 response from FastAPI’s validation layer. I won’t send invalid input
unless this database is disposable, but the schema visible in the docs
shows what is required.

The current project does not expose a single-book GET route for books.
The `/view-books` page is an HTML page route, and the `/hello`, `/greet`,
and `/square` routes are examples. The single-book REST GET in the
lesson note is a proposed implementation. I’m calling that out because
an accurate description of a running system is part of a good
engineering demonstration.

If I were implementing the REST change next, I would register
`@router.get("/books/{book_id}", response_model=BookResponse)`. The
handler would select by a parameterized ID, close the connection, return
404 when no row exists, and otherwise return the book representation.
Then `/docs` would show GET alongside PUT, PATCH, and DELETE on the same
`/books/{book_id}` path.”

## 30:00–34:00 | REST, API, statelessness, and client-server separation

[Return to `lesson-notes/rest-get-example.md`. Show the URL/method table
and the request/response example.]

“An API is a general contract that lets one piece of software interact
with another. It could be a Python library API, a web API, or another
kind of interface. A REST API is a web API designed around resources and
the constraints of REST. In everyday implementation, we commonly
recognize the resource-oriented URLs and standard HTTP methods.

Here, `/books/12` identifies a particular book. GET retrieves its
representation. POST to `/books` creates a book. PUT to
`/books/12` replaces it. PATCH changes part of it. DELETE removes it.
The URL says which resource; the method says what action is requested.

The request is stateless when each request carries the information
needed to handle it. `GET /books/12` identifies the record in its URL.
A write request includes its submitted values in its body. The server
may store books in a database; statelessness does not mean the server
stores no data. It means handling this request does not depend on
remembering a previous request from that client. If authentication is
required, the client sends the needed credentials with each protected
request.

The frontend presents the interface. It sends HTTP requests and renders
responses. The backend owns validation, application rules, and database
operations. A frontend can use this API without knowing the SQLite
schema. A mobile client or a command-line client can use the same
contract, which is why stable request and response formats matter.

For status codes, the common outcomes are `200` for a successful read or
an update with a representation, `201` after creation, `204` after a
successful delete with no body, `404` when a resource is not found, and
`422` when request validation fails. The status communicates the result
at the HTTP level; the JSON body can provide details.”

## 34:00–37:00 | Engineering judgment and improvement plan

[Show the code and notes side by side if screen space allows.]

“I’ll summarize what I would change in a focused sequence.

First, I would move the book paths to `/books` and `/books/{book_id}`
and use the HTTP method consistently. Second, I would define
`BookResponse` and attach response models to routes. Third, I would set
explicit success status codes, especially 201 on creation and 204 on
deletion if the response body is removed. Fourth, I would make database
connections close reliably on exceptions and use the absolute
`DATABASE_PATH` already defined in the database module.

I would make these changes incrementally so the diff is easy to review.
I’d preserve the existing HTML page route unless its URL or purpose
needed a separate change. If there are existing clients using the
action-oriented endpoints, I’d plan a migration: document the new
contract, decide whether a compatibility period is needed, and remove
old paths only according to the product’s compatibility requirements.

I would also add automated tests around the contract: valid creation,
invalid input, reading an existing ID, reading a missing ID, full
replacement, partial update, and deletion. I have not run tests as part
of this presentation; I’m describing the verification I’d add as part
of the implementation work. In a real change, I’d run the relevant test
suite and inspect the final diff before calling it complete.

The key engineering habit I want to demonstrate is separating facts
from recommendations. The application currently validates input and
persists book CRUD operations. The route naming and response contracts
can be improved to meet a more conventional REST design. I can explain
both without overstating what is implemented.”

## 37:00–40:00 | Questions I may be asked

[Keep the project overview visible. Pause between each question.]

**“Why FastAPI?”**

“FastAPI maps Python functions to HTTP routes, uses type hints and
Pydantic models to validate data, and generates OpenAPI documentation.
For a small Python service, that gives a concise implementation and a
useful contract for clients. Framework choice should still follow the
team’s needs and operational constraints.”

**“Why use Pydantic if SQLite already has constraints?”**

“They protect different boundaries. SQLite constraints protect stored
data. Pydantic validates the API input shape before application logic
runs, and a response model can define output. I want both the API
contract and the database invariants to be explicit.”

**“Why is a GET request stateless?”**

“The method and path identify the requested resource, so this request
can be processed on its own. The server can query persistent storage;
it just doesn’t rely on conversational state from a prior request to
figure out which book was meant.”

**“What would you monitor in production?”**

“I’d capture request rates, latency, error rates, and structured logs
with a request identifier. I’d avoid logging sensitive request content.
For database operations, I’d monitor failures and slow queries. I’d
also define health checks and backup and restore procedures appropriate
to the chosen database.”

**“What would you do about authentication?”**

“I’d first clarify the access model and threat boundaries. If the API
has protected operations, each request would carry credentials, and
authorization would be checked for the specific resource. I wouldn’t
put secrets in URLs or assume that knowing a book ID grants access.”

**“What is the most important improvement here?”**

“I’d make the book API’s resource paths and response contract
consistent. That gives clients predictable URLs, explicit schemas, and
status codes that communicate outcomes. I’d pair the change with tests
and a migration plan if existing clients depend on the current paths.”

## 40:00–41:00 | Close

[Return to the project tree or the request flow.]

“To close, this walkthrough showed how I use VS Code to navigate a
Python service, trace FastAPI request handling, explain Pydantic
validation and SQLite persistence, and evaluate the HTTP contract from
the client’s point of view.

My approach is to make the behavior concrete, keep the boundaries clear,
and be honest about the state of the implementation. I can contribute
to the working code while also identifying a practical path toward a
more consistent, well-documented API. Thank you. I’m happy to discuss
any part of the design or workflow.”

---

## Timing and recovery notes

| Segment | Time | Focus |
| --- | ---: | --- |
| Opening | 2 min | Set the goal and agenda |
| Project layout | 3 min | VS Code and module responsibilities |
| App startup | 4 min | FastAPI composition, lifespan, routers |
| SQLite | 5 min | Table, IDs, parameterized SQL, persistence |
| Schemas | 5 min | Pydantic validation and response contract |
| Route trace | 6 min | Request to SQL and back; candid REST review |
| Swagger UI | 5 min | Live request and generated docs |
| REST concepts | 4 min | API distinction, methods, statelessness |
| Improvement plan | 3 min | Prioritized changes and verification |
| Interview questions | 3 min | Concise answers |
| Close | 1 min | Recap |
| **Total** | **41 min** | |

If the demo starts late, shorten the code tour and question section while
keeping the live request and the distinction between current behavior
and proposed REST design. If the server is unavailable, continue with
the source and explain the expected HTTP exchange without claiming that
it ran. If a request fails, narrate the status and inspect the route,
validation model, and server log systematically rather than hiding the
failure.
