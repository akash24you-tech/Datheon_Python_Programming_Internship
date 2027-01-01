"""The items a library can hold: books, magazines and digital media."""

from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal, InvalidOperation


def text(value, name):
    """Remove extra spaces and make sure some text is left."""
    value = " ".join(str(value).split())
    if not value:
        raise ValueError(f"The {name} cannot be empty.")
    return value


def whole(value, name):
    """Make sure the value is a whole number above zero."""
    try:
        number = int(str(value))
    except ValueError:
        number = 0
    if number < 1:
        raise ValueError(f"The {name} must be a whole number above zero.")
    return number


class LibraryItem(ABC):
    """The parts that every item shares. It cannot be used on its own."""

    def __init__(self, code, title, price):
        self.__code = text(code, "code").upper()
        self.__borrower = None
        self.__borrow_date = None
        self.title = title
        self.price = price

    @property
    def code(self):
        """The code never changes, so it has no setter."""
        return self.__code

    @property
    def title(self):
        return self.__title

    @title.setter
    def title(self, value):
        self.__title = text(value, "title")

    @property
    def price(self):
        return self.__price

    @price.setter
    def price(self, value):
        try:
            price = Decimal(str(value))
            valid = price.is_finite() and price >= 0
            price = price.quantize(Decimal("0.01")) if valid else price
        except InvalidOperation:
            valid = False
        if not valid:
            raise ValueError("The price must be a number, zero or more.")
        self.__price = price

    @property
    def borrower(self):
        """The person who has the item, or None. Use checkout to set it."""
        return self.__borrower

    @property
    def borrow_date(self):
        return self.__borrow_date

    @borrow_date.setter
    def borrow_date(self, value):
        if self.__borrower is None:
            raise ValueError("Only an item on loan can have a borrow date.")
        if not isinstance(value, date) or value > date.today():
            raise ValueError("The borrow date must be a date that is not in the future.")
        self.__borrow_date = value

    @property
    def days(self):
        """How many days the item has been on loan."""
        if self.__borrow_date is None:
            return 0
        return (date.today() - self.__borrow_date).days

    def checkout(self, person, day=None):
        """Lend the item to a person. The loan starts today if no day is given."""
        if self.__borrower is not None:
            raise ValueError(f"{self.title} is already on loan to {self.__borrower}.")
        self.__borrower = text(person, "name")
        try:
            self.borrow_date = day or date.today()
        except ValueError:
            self.__borrower = None
            raise

    def giveback(self):
        """End the loan and return the fee."""
        if self.__borrower is None:
            raise ValueError(f"{self.title} is not on loan.")
        fee = self.calculate_fee()
        self.__borrower = None
        self.__borrow_date = None
        return fee

    @property
    @abstractmethod
    def detail(self):
        """The one fact that only this kind of item has, such as the author."""

    @abstractmethod
    def calculate_fee(self):
        """Work out the fee for the loan so far."""

    @abstractmethod
    def display_metadata(self):
        """Return the facts about the item. Each kind adds its own lines."""
        status = "In the library"
        if self.borrower:
            status = f"On loan to {self.borrower} since {self.borrow_date}"
        return (f"Code: {self.code}\nTitle: {self.title}\n"
                f"Price: ${self.price:,.2f}\nStatus: {status}")

    @abstractmethod
    def __len__(self):
        """The length of the item in pages or minutes."""

    def __str__(self):
        return f"{self.code}: {self.title}, {self.detail}"

    def __repr__(self):
        return (f"{type(self).__name__}({self.code!r}, {self.title!r}, "
                f"{str(self.price)!r}, {self.detail!r}, {len(self)})")

    def __eq__(self, other):
        """Two items are the same if they have the same code."""
        if not isinstance(other, LibraryItem):
            return NotImplemented
        return self.code == other.code

    def __hash__(self):
        return hash(self.code)


def late(item, free, rate):
    """Charge for each day after the free days, but never more than the price."""
    return min(max(item.days - free, 0) * Decimal(rate), item.price)


class Book(LibraryItem):
    """A book is free for 14 days. After that it costs 10 cents a day."""

    def __init__(self, code, title, price, author, pages):
        super().__init__(code, title, price)
        self.author = author
        self.pages = pages

    @property
    def author(self):
        return self.__author

    @author.setter
    def author(self, value):
        self.__author = text(value, "author")

    @property
    def pages(self):
        return self.__pages

    @pages.setter
    def pages(self, value):
        self.__pages = whole(value, "number of pages")

    @property
    def detail(self):
        return self.author

    def calculate_fee(self):
        return late(self, 14, "0.10")

    def display_metadata(self):
        return (f"{super().display_metadata()}\n"
                f"Author: {self.author}\nPages: {self.pages}")

    def __len__(self):
        return self.pages


class Magazine(LibraryItem):
    """A magazine is free for 7 days. After that it costs 5 cents a day."""

    def __init__(self, code, title, price, issue, pages):
        super().__init__(code, title, price)
        self.issue = issue
        self.pages = pages

    @property
    def issue(self):
        return self.__issue

    @issue.setter
    def issue(self, value):
        self.__issue = text(value, "issue")

    @property
    def pages(self):
        return self.__pages

    @pages.setter
    def pages(self, value):
        self.__pages = whole(value, "number of pages")

    @property
    def detail(self):
        return self.issue

    def calculate_fee(self):
        return late(self, 7, "0.05")

    def display_metadata(self):
        return (f"{super().display_metadata()}\n"
                f"Issue: {self.issue}\nPages: {self.pages}")

    def __len__(self):
        return self.pages


class DigitalMedia(LibraryItem):
    """A film or audiobook has no free days. It costs 1 dollar for each week started."""

    def __init__(self, code, title, price, format, minutes):
        super().__init__(code, title, price)
        self.format = format
        self.minutes = minutes

    @property
    def format(self):
        return self.__format

    @format.setter
    def format(self, value):
        self.__format = text(value, "format")

    @property
    def minutes(self):
        return self.__minutes

    @minutes.setter
    def minutes(self, value):
        self.__minutes = whole(value, "number of minutes")

    @property
    def detail(self):
        return self.format

    def calculate_fee(self):
        if self.borrower is None:
            return Decimal(0)
        return Decimal(self.days // 7 + 1)

    def display_metadata(self):
        return (f"{super().display_metadata()}\n"
                f"Format: {self.format}\nMinutes: {self.minutes}")

    def __len__(self):
        return self.minutes
