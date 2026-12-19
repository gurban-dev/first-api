# Python classes inherit from a built-in parent class named
# object.

# Writing (object) is unnecessary because all classes implicitly
# inherit from object.


# Represents a book resource in the application.
# Maps to a table in sqlite.
class Book(object):
    # This constructor method accepts three parameters.

    # self, which references the instance of this class
    # that invokes the constructor method, is automatically
    # provided an argument.

    def __init__(self, title, author):
        # self.title is the instance method.

        # title is the parameter.
        self.title = title

        self.author = author


# Only run the code inside the if block if this file is directly
# run with:
# python book.py

# This is done so that if this file is imported in another file,
# a random Book object will not be created.
if __name__ == "__main__":

    # Keyword arguments:
    # • Parameters and arguments.
    book_1984 = Book(
        title="1984",
        author="George Orwell"
    )

    # Positional arguments:
    # • No parameters. Just arguments.
    # Book("1984", "George Orwell")