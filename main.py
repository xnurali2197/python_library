import sqlite3
import time
from functools import wraps
import datetime

def timer_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"[DECORATOR] {func.__name__} — {end - start:.4f} soniya")
        return result
    return wrapper

class LibrarySystem:
    def __init__(self, library_name="Markaziy Kutubxona"):
        self._library_name = library_name
        self._create_db()

    @property
    def library_name(self):
        return self._library_name

    @library_name.setter
    def library_name(self, value):
        if len(value.strip()) < 3:
            raise ValueError("Kutubxona nomi kamida 3 harfdan iborat bo'lishi kerak!")
        self._library_name = value
        print(f"Kutubxona nomi yangilandi: {value}")

    def _create_db(self):
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT,
            status TEXT DEFAULT 'Available',
            borrower TEXT,
            borrow_date TEXT
        )''')
        conn.commit()
        conn.close()

    @timer_decorator
    def add_book(self, title, author):
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO books (title, author) VALUES (?, ?)", (title, author))
        conn.commit()
        conn.close()
        print(f"✅ Kitob qo'shildi: {title} ({author})")

    @timer_decorator
    def borrow_book(self, title, borrower):
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM books WHERE title = ?", (title,))
        book = cursor.fetchone()
        if not book:
            print("❌ Bunday kitob topilmadi!")
            conn.close()
            return
        if book[0] == "Borrowed":
            print("❌ Kitob allaqachon olingan!")
            conn.close()
            return
        now = datetime.datetime.now().strftime("%Y-%m-%d")
        cursor.execute("UPDATE books SET status='Borrowed', borrower=?, borrow_date=? WHERE title=?", 
                       (borrower, now, title))
        conn.commit()
        conn.close()
        print(f"📖 {borrower} kitobni oldi: {title}")

    @timer_decorator
    def return_book(self, title):
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE books SET status='Available', borrower=NULL, borrow_date=NULL WHERE title=?", (title,))
        conn.commit()
        conn.close()
        print(f"✅ Kitob qaytarildi: {title}")

    @timer_decorator
    def show_books(self):
        conn = sqlite3.connect("library.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books ORDER BY id")
        books = cursor.fetchall()
        conn.close()
        print(f"\n=== {self.library_name} — Kitoblar ro'yxati ===")
        if not books:
            print("Hozircha hech qanday kitob yo'q.")
            return
        for b in books:
            print(f"ID:{b[0]:<3} | {b[1]:<30} | Muallif: {b[2]:<20} | Holat: {b[3]}")

    def info(self):
        print(f"\n🏛️  Kutubxona: {self.library_name}")

if __name__ == "__main__":
    lib = LibrarySystem()
    print("=== Kutubxona Tizimi ===")
    while True:
        print("\n1. Kitob qo'shish\n2. Kitob olish\n3. Kitob qaytarish\n4. Barcha kitoblarni ko'rish\n5. Kutubxona nomini o'zgartirish\n6. Chiqish")
        choice = input("Tanlang (1-6): ").strip()
        if choice == "1":
            title = input("Kitob nomi: ").strip()
            author = input("Muallif: ").strip()
            if title and author:
                lib.add_book(title, author)
        elif choice == "2":
            title = input("Qaysi kitobni olasiz: ").strip()
            borrower = input("Ismingiz: ").strip()
            if title and borrower:
                lib.borrow_book(title, borrower)
        elif choice == "3":
            title = input("Qaytariladigan kitob: ").strip()
            if title:
                lib.return_book(title)
        elif choice == "4":
            lib.show_books()
        elif choice == "5":
            new_name = input("Yangi kutubxona nomi: ").strip()
            try:
                lib.library_name = new_name
            except ValueError as e:
                print(e)
        elif choice == "6":
            print("Dastur tugadi. Rahmat!")
            break
        else:
            print("Noto'g'ri tanlov!")
