"""Library inventory system for the terminal."""

import csv
import os
from datetime import date
from decimal import Decimal
from pathlib import Path

from models import Book, DigitalMedia, Magazine

FOLDER = Path(__file__).parent
ITEMS = FOLDER / "items.csv"
HISTORY = FOLDER / "history.csv"

KINDS = {"Book": Book, "Magazine": Magazine, "Digital": DigitalMedia}
NAMES = {kind: name for name, kind in KINDS.items()}

# What to ask for when the user adds an item of each kind.
QUESTIONS = {
    "Book": ("Author: ", "Number of pages: "),
    "Magazine": ("Issue, such as March 2026: ", "Number of pages: "),
    "Digital": ("Format, such as Film or Audiobook: ", "Number of minutes: "),
}

COLUMNS = ["Code", "Type", "Title", "Detail", "Length", "Price", "Borrower", "Borrow Date"]
EVENTS = ["Date", "Action", "Code", "Title", "Person", "Fee"]

MENU = """
1. Show all items
2. Find an item
3. Add an item
4. Remove an item
5. Check out an item
6. Return an item
7. Audit report
8. Quit"""


def read(path):
    """Read a CSV file into a list of rows."""
    with open(path, newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def write(path, columns, rows):
    """Write a new copy first, so a problem cannot damage the old file."""
    copy = path.with_suffix(".tmp")
    with open(copy, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, columns)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(copy, path)


def short(value, width):
    """Cut long text so the table stays straight."""
    return value if len(value) <= width else value[:width - 3] + "..."


class Manager:
    """Keeps all the items and a history of what happened to them."""

    def __init__(self):
        self.__items = {}
        self.__history = []

    def __len__(self):
        return len(self.__items)

    def __iter__(self):
        return iter(self.__items.values())

    def __contains__(self, item):
        return item in self.__items.values()

    def __repr__(self):
        return f"Manager({len(self)} items)"

    def load(self, items, history):
        """Read the items and the history from their files."""
        for row in read(items):
            if row["Type"] not in KINDS:
                raise ValueError(f"{row['Type']} is not a type of item.")
            item = KINDS[row["Type"]](row["Code"], row["Title"], row["Price"],
                                      row["Detail"], row["Length"])
            if row["Borrower"]:
                item.checkout(row["Borrower"], date.fromisoformat(row["Borrow Date"]))
            self.__store(item)
        if history.exists():
            self.__history = read(history)

    def save(self, items, history):
        """Write the items and the history to their files."""
        write(items, COLUMNS, [{
            "Code": item.code,
            "Type": NAMES[type(item)],
            "Title": item.title,
            "Detail": item.detail,
            "Length": len(item),
            "Price": item.price,
            "Borrower": item.borrower or "",
            "Borrow Date": item.borrow_date or "",
        } for item in self])
        write(history, EVENTS, self.__history)

    def __store(self, item):
        if item in self:
            raise ValueError(f"The code {item.code} is already used.")
        self.__items[item.code] = item

    def __record(self, action, item, person="", fee=""):
        self.__history.append({
            "Date": date.today().isoformat(), "Action": action, "Code": item.code,
            "Title": item.title, "Person": person, "Fee": fee,
        })

    def code(self, name):
        """Make the next free code, such as B4. Old codes are not used again."""
        letter = name[0]
        used = list(self.__items) + [row["Code"] for row in self.__history]
        numbers = [int(code[1:]) for code in used
                   if code[0] == letter and code[1:].isdecimal()]
        return f"{letter}{max(numbers, default=0) + 1}"

    def add(self, item):
        """Add a new item to the library."""
        self.__store(item)
        self.__record("Added", item)

    def get(self, code):
        """Find one item by its code."""
        code = code.strip().upper()
        if code not in self.__items:
            raise ValueError("There is no item with that code.")
        return self.__items[code]

    def search(self, words):
        """Find items by code, title, author, issue or format."""
        words = words.strip().lower()
        return [item for item in self if words in str(item).lower()]

    def remove(self, code):
        """Take an item out of the library. It must not be on loan."""
        item = self.get(code)
        if item.borrower:
            raise ValueError(f"{item.title} is on loan to {item.borrower}. Return it first.")
        del self.__items[item.code]
        self.__record("Removed", item)
        return item

    def checkout(self, code, person):
        """Lend an item to a person."""
        item = self.get(code)
        item.checkout(person)
        self.__record("Checked out", item, item.borrower)
        return item

    def giveback(self, code):
        """Take an item back and return it with the fee."""
        item = self.get(code)
        person = item.borrower
        fee = item.giveback()
        self.__record("Returned", item, person, f"{fee:.2f}")
        return item, fee

    def report(self):
        """Make the audit report as a table, with totals and recent activity."""
        line = "=" * 92
        rows = [line, "AUDIT REPORT".center(92), line,
                f"{'Code':<6}{'Type':<10}{'Title':<28}{'Price':>9}  "
                f"{'Borrower':<14}{'Since':<12}{'Days':>4}{'Fee':>7}"]
        for item in self:
            loan = f"{'In the library':<14}"
            if item.borrower:
                loan = (f"{short(item.borrower, 13):<14}{item.borrow_date!s:<12}"
                        f"{item.days:>4}{item.calculate_fee():>7.2f}")
            rows.append(f"{item.code:<6}{NAMES[type(item)]:<10}{short(item.title, 27):<28}"
                        f"{item.price:>9,.2f}  {loan}")

        loans = sum(1 for item in self if item.borrower)
        value = sum(item.price for item in self)
        due = sum(item.calculate_fee() for item in self)
        paid = sum(Decimal(row["Fee"]) for row in self.__history if row["Fee"])
        rows += [line, f"Items: {len(self)}", f"On loan: {loans}",
                 f"Total value: ${value:,.2f}", f"Fees due so far: ${due:,.2f}",
                 f"Fees from returned items: ${paid:,.2f}"]

        if self.__history:
            rows += ["", "Last 10 changes",
                     f"{'Date':<12}{'Action':<13}{'Code':<6}{'Title':<28}{'Person':<14}{'Fee':>7}"]
            rows += [f"{row['Date']:<12}{row['Action']:<13}{row['Code']:<6}"
                     f"{short(row['Title'], 27):<28}{short(row['Person'], 13):<14}"
                     f"{row['Fee']:>7}".rstrip() for row in self.__history[-10:]]
        return "\n".join(rows)


def find(manager):
    """Show the full details of each item that matches."""
    words = input("Type a code, title, author, issue or format: ")
    matches = manager.search(words) if words.strip() else []
    if not matches:
        print("Nothing was found.")
    for item in matches:
        print()
        print(item.display_metadata())


def add(manager):
    """Ask for the details of a new item."""
    name = input("Type book, magazine or digital: ").strip().capitalize()
    if name not in KINDS:
        raise ValueError("That is not a type of item.")
    title = input("Title: ")
    detail, length = (input(question) for question in QUESTIONS[name])
    price = input("Price: ").strip().replace("$", "").replace(",", "")
    item = KINDS[name](manager.code(name), title, price, detail, length)
    manager.add(item)
    print(f"Added {item}")


def act(manager, choice):
    """Do what the user picked. Return True if something changed."""
    if choice == "1":
        for item in manager:
            print(item)
        print(f"Number of items: {len(manager)}")
    elif choice == "2":
        find(manager)
    elif choice == "3":
        add(manager)
        return True
    elif choice == "4":
        print(f"Removed {manager.remove(input('Code of the item: '))}")
        return True
    elif choice == "5":
        item = manager.checkout(input("Code of the item: "), input("Name of the person: "))
        print(f"{item.title} is now on loan to {item.borrower}.")
        return True
    elif choice == "6":
        item, fee = manager.giveback(input("Code of the item: "))
        print(f"{item.title} is back. The fee is ${fee:,.2f}.")
        return True
    elif choice == "7":
        print(manager.report())
    else:
        print("Please type a number from 1 to 8.")
    return False


def main():
    """Load the library and show the menu until the user quits."""
    manager = Manager()
    try:
        manager.load(ITEMS, HISTORY)
    except FileNotFoundError:
        print(f"I cannot find {ITEMS.name}, so the library starts empty.")
    except (ValueError, KeyError, TypeError) as error:
        print(f"There is a mistake in {ITEMS.name} or {HISTORY.name}: {error}")
        return

    print("Welcome to the library inventory system")
    while True:
        print(MENU)
        choice = input("\nPick a number: ").strip()
        print()
        if choice == "8":
            print("Goodbye.")
            return
        try:
            if act(manager, choice):
                manager.save(ITEMS, HISTORY)
        except ValueError as error:
            print(error)
        except OSError:
            print("Could not save. Close the CSV files if they are open. "
                  "The next change will try to save again.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram stopped. Goodbye.")
