import sqlite3
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.utils import platform
import os

def database_path():
    if platform == "android":
        from android.storage import app_storage_path
        return os.path.join(app_storage_path(), "expenses.db")
    return "expenses.db"

class ExpenseTracker(App):
    def build(self):
        self.db = database_path()
        with sqlite3.connect(self.db) as con:
            con.execute("""CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL, amount REAL NOT NULL, category TEXT NOT NULL)""")
        root=BoxLayout(orientation="vertical", padding=10, spacing=8)
        root.add_widget(Label(text="EXPENSE TRACKER", font_size=26, size_hint_y=None, height=48))
        self.title_in=TextInput(hint_text="Title (or ID for delete)", multiline=False, size_hint_y=None, height=44)
        self.amount_in=TextInput(hint_text="Amount", multiline=False, input_filter="float", size_hint_y=None, height=44)
        self.category_in=TextInput(hint_text="Category", multiline=False, size_hint_y=None, height=44)
        for w in (self.title_in,self.amount_in,self.category_in): root.add_widget(w)
        grid=GridLayout(cols=2, spacing=6, size_hint_y=None, height=210)
        actions=[("Add Expense",self.add),("View Expenses",self.view),("Total Expense",self.total),
                 ("Search",self.search),("Delete by ID",self.delete),("Clear",self.clear)]
        for label,fn in actions:
            btn=Button(text=label); btn.bind(on_press=lambda _b,f=fn:f()); grid.add_widget(btn)
        root.add_widget(grid)
        self.output=Label(text="Enter details and select an action.", halign="left", valign="top")
        self.output.bind(size=lambda obj,val:setattr(obj,"text_size",val))
        root.add_widget(self.output)
        return root

    def add(self):
        title=self.title_in.text.strip(); amount=self.amount_in.text.strip(); cat=self.category_in.text.strip()
        try:
            value=float(amount)
            if not title or not cat or value<=0: raise ValueError
        except ValueError:
            self.msg("Enter title, a positive amount and category."); return
        with sqlite3.connect(self.db) as con:
            con.execute("INSERT INTO expenses(title,amount,category) VALUES(?,?,?)",(title,value,cat))
        self.output.text="Expense added successfully!"
        self.clear()

    def view(self):
        with sqlite3.connect(self.db) as con: rows=con.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
        self.output.text="\\n".join([f"ID {r[0]} | {r[1]} | ₹{r[2]:g} | {r[3]}" for r in rows]) if rows else "No expenses found."

    def total(self):
        with sqlite3.connect(self.db) as con: total=con.execute("SELECT SUM(amount) FROM expenses").fetchone()[0]
        self.output.text=f"Total Expense: ₹{total or 0:g}"

    def search(self):
        key=self.title_in.text.strip() or self.category_in.text.strip()
        if not key: self.msg("Enter search text in Title or Category."); return
        with sqlite3.connect(self.db) as con:
            rows=con.execute("SELECT * FROM expenses WHERE title LIKE ? OR category LIKE ?",(f"%{key}%",f"%{key}%")).fetchall()
        self.output.text="\\n".join([f"ID {r[0]} | {r[1]} | ₹{r[2]:g} | {r[3]}" for r in rows]) if rows else "No match found."

    def delete(self):
        key=self.title_in.text.strip()
        if not key.isdigit(): self.msg("Enter the expense ID in the Title field."); return
        with sqlite3.connect(self.db) as con: cur=con.execute("DELETE FROM expenses WHERE id=?",(int(key),))
        self.output.text="Expense deleted!" if cur.rowcount else "Expense ID not found."

    def clear(self):
        self.title_in.text=""; self.amount_in.text=""; self.category_in.text=""

    def msg(self,text):
        Popup(title="Expense Tracker",content=Label(text=text),size_hint=(.85,.35)).open()

if __name__=="__main__":
    ExpenseTracker().run()
