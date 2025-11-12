import json
import os
from datetime import datetime, timedelta


# =========================
# 📚 Book Class
# =========================
class Book:
    def __init__(self, title, author, isbn, genre, quantity):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.genre = genre
        self.quantity = quantity

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "genre": self.genre,
            "quantity": self.quantity
        }


# =========================
# 👤 Borrower Class
# =========================
class Borrower:
    def __init__(self, name, contact, member_id):
        self.name = name
        self.contact = contact
        self.member_id = member_id

    def to_dict(self):
        return {
            "name": self.name,
            "contact": self.contact,
            "member_id": self.member_id
        }


# =========================
# 🏛️ Library Class
# =========================
class Library:
    def __init__(self):
        self.books = {}       # key: ISBN
        self.borrowers = {}   # key: Member ID
        self.transactions = {}  # key: Transaction ID

        self.data_dir = "library_data"
        os.makedirs(self.data_dir, exist_ok=True)

        self.load_data()

    # -------------------------
    # Book Management
    # -------------------------
    def add_book(self, book):
        self.books[book.isbn] = book
        self.save_data()
        print(f"✅ Book '{book.title}' added.")

    def update_book(self, isbn, title=None, author=None, genre=None, quantity=None):
        if isbn in self.books:
            book = self.books[isbn]
            if title:
                book.title = title
            if author:
                book.author = author
            if genre:
                book.genre = genre
            if quantity is not None:
                book.quantity = quantity
            self.save_data()
            print(f"📝 Book '{isbn}' updated successfully.")
        else:
            print(f"❌ Book with ISBN {isbn} not found.")

    def remove_book(self, isbn):
        if isbn in self.books:
            del self.books[isbn]
            self.save_data()
            print(f"🗑️ Book with ISBN {isbn} removed.")
        else:
            print(f"❌ Book not found.")

    # -------------------------
    # Borrower Management
    # -------------------------
    def add_borrower(self, borrower):
        self.borrowers[borrower.member_id] = borrower
        self.save_data()
        print(f"✅ Borrower '{borrower.name}' added.")

    def update_borrower(self, member_id, name=None, contact=None):
        if member_id in self.borrowers:
            borrower = self.borrowers[member_id]
            if name:
                borrower.name = name
            if contact:
                borrower.contact = contact
            self.save_data()
            print(f"📝 Borrower '{member_id}' updated successfully.")
        else:
            print(f"❌ Borrower not found.")

    def remove_borrower(self, member_id):
        if member_id in self.borrowers:
            del self.borrowers[member_id]
            self.save_data()
            print(f"🗑️ Borrower '{member_id}' removed.")
        else:
            print(f"❌ Borrower not found.")

    # -------------------------
    # Borrowing / Returning
    # -------------------------
    def borrow_book(self, member_id, isbn, days=7):
        if isbn not in self.books:
            print(f"❌ Book not found.")
            return
        if member_id not in self.borrowers:
            print(f"❌ Borrower not found.")
            return

        book = self.books[isbn]
        if book.quantity <= 0:
            print(f"⚠️ No copies available for '{book.title}'.")
            return

        transaction_id = f"TXN{len(self.transactions) + 1}"
        due_date = datetime.now() + timedelta(days=days)
        self.transactions[transaction_id] = {
            "member_id": member_id,
            "isbn": isbn,
            "borrow_date": str(datetime.now().date()),
            "due_date": str(due_date.date()),
            "returned": False
        }
        book.quantity -= 1
        self.save_data()
        print(f"📘 '{book.title}' borrowed successfully! Transaction ID: {transaction_id}")

    def return_book(self, transaction_id):
        if transaction_id not in self.transactions:
            print(f"❌ Invalid transaction ID.")
            return

        txn = self.transactions[transaction_id]
        if txn["returned"]:
            print("⚠️ Book already returned.")
            return

        isbn = txn["isbn"]
        self.books[isbn].quantity += 1
        txn["returned"] = True
        self.save_data()
        print(f"✅ Book '{self.books[isbn].title}' returned successfully.")

    # -------------------------
    # Search & Availability
    # -------------------------
    def search_books(self, keyword):
        print(f"\n🔍 Search results for '{keyword}':")
        found = False
        for book in self.books.values():
            if (keyword.lower() in book.title.lower() or
                    keyword.lower() in book.author.lower() or
                    keyword.lower() in book.genre.lower()):
                found = True
                print(f" - {book.title} by {book.author} | Genre: {book.genre} | Available: {book.quantity}")
        if not found:
            print("❌ No books found.")

    # -------------------------
    # Save & Load
    # -------------------------
    def save_data(self):
        with open(os.path.join(self.data_dir, "books.json"), "w") as f:
            json.dump({isbn: b.to_dict() for isbn, b in self.books.items()}, f, indent=4)

        with open(os.path.join(self.data_dir, "borrowers.json"), "w") as f:
            json.dump({mid: b.to_dict() for mid, b in self.borrowers.items()}, f, indent=4)

        with open(os.path.join(self.data_dir, "transactions.json"), "w") as f:
            json.dump(self.transactions, f, indent=4)

    def load_data(self):
        try:
            with open(os.path.join(self.data_dir, "books.json")) as f:
                self.books = {isbn: Book(**data) for isbn, data in json.load(f).items()}
            with open(os.path.join(self.data_dir, "borrowers.json")) as f:
                self.borrowers = {mid: Borrower(**data) for mid, data in json.load(f).items()}
            with open(os.path.join(self.data_dir, "transactions.json")) as f:
                self.transactions = json.load(f)
        except FileNotFoundError:
            pass


# =========================
# 🎬 Demo Function
# =========================
def demo():
    print("\n--- 📚 Library Management System Demo ---\n")
    lib = Library()

    # Add sample books
    lib.add_book(Book("The Pragmatic Programmer", "Andrew Hunt", "ISBN001", "Programming", 3))
    lib.add_book(Book("Clean Code", "Robert C. Martin", "ISBN002", "Programming", 2))

    # Add sample borrower
    lib.add_borrower(Borrower("Alice", "alice@example.com", "MEM001"))

    # Borrow book
    lib.borrow_book("MEM001", "ISBN001")

    # Search book
    lib.search_books("Code")

    # Return book
    lib.return_book("TXN1")

    print("\n--- ✅ Demo Completed ---\n")


# =========================
# 🏁 Entry Point
# =========================
if __name__ == "__main__":
    demo()
