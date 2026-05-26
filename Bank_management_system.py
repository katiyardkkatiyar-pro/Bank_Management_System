import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime


DB_NAME = "advanced_bank.db"


class BankSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Bank Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#eaf4f4")

        try:
            self.root.state("zoomed")
        except:
            pass

        self.create_database()

        self.admin_username = "admin"
        self.admin_password = "1234"

        self.current_customer_acc = None
        self.current_customer_name = None

        self.login_screen()

    def create_database(self):
        self.conn = sqlite3.connect(DB_NAME)
        self.cur = self.conn.cursor()

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                acc_no INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                father_name TEXT,
                mobile TEXT,
                address TEXT,
                aadhaar TEXT,
                account_type TEXT,
                balance REAL DEFAULT 0,
                username TEXT UNIQUE,
                password TEXT
            )
        """)

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                trans_id INTEGER PRIMARY KEY AUTOINCREMENT,
                acc_no INTEGER,
                trans_type TEXT,
                amount REAL,
                trans_date TEXT
            )
        """)

        self.conn.commit()

    def clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def style_setup(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TLabel", font=("Segoe UI", 11), background="#eaf4f4")
        style.configure("TButton", font=("Segoe UI", 11), padding=8)
        style.configure("TEntry", font=("Segoe UI", 11), padding=6)
        style.configure("TCombobox", font=("Segoe UI", 11), padding=6)
        style.configure("Treeview.Heading", font=("Segoe UI", 11, "bold"))
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure(
            "Header.TLabel",
            font=("Segoe UI", 24, "bold"),
            background="#eaf4f4",
            foreground="#1f3c88")
            
        style.configure(
            "SubHeader.TLabel",
            font=("Segoe UI", 13, "bold"),
            background="#eaf4f4"
        )

    def logout(self):
        self.current_customer_acc = None
        self.current_customer_name = None
        self.login_screen()

    def get_next_account_number(self):
        self.cur.execute("SELECT MAX(acc_no) FROM customers")
        result = self.cur.fetchone()[0]

        if result is None:
            return 1001
        return result + 1

    def login_screen(self):
        self.clear_root()
        self.style_setup()

        ttk.Label(
            self.root,
            text="Advanced Bank Management System",
            style="Header.TLabel"
        ).pack(pady=30)

        main_frame = tk.Frame(self.root, bg="white", bd=2, relief="solid")
        main_frame.pack(pady=40, ipadx=20, ipady=20)

        ttk.Label(
            main_frame,
            text="Login Type",
            style="SubHeader.TLabel"
        ).grid(row=0, column=0, columnspan=2, pady=15)

        ttk.Label(main_frame, text="Select Role").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.role_var = tk.StringVar()
        role_combo = ttk.Combobox(main_frame, textvariable=self.role_var, state="readonly", width=25)
        role_combo["values"] = ("Admin", "Customer")
        role_combo.grid(row=1, column=1, padx=10, pady=10)
        role_combo.current(0)

        ttk.Label(main_frame, text="Username").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.login_user_entry = ttk.Entry(main_frame, width=28)
        self.login_user_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(main_frame, text="Password").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.login_pass_entry = ttk.Entry(main_frame, width=28, show="*")
        self.login_pass_entry.grid(row=3, column=1, padx=10, pady=10)

        self.show_pass_var = tk.BooleanVar()
        ttk.Checkbutton(
            main_frame,
            text="Show Password",
            variable=self.show_pass_var,
            command=self.toggle_login_password
        ).grid(row=4, column=1, sticky="w", padx=10)

        ttk.Button(main_frame, text="Login", command=self.check_login).grid(
            row=5, column=0, columnspan=2, pady=20
        )

    def toggle_login_password(self):
        if self.show_pass_var.get():
            self.login_pass_entry.config(show="")
        else:
            self.login_pass_entry.config(show="*")

    def check_login(self):
        role = self.role_var.get()
        username = self.login_user_entry.get().strip()
        password = self.login_pass_entry.get().strip()

        if role == "Admin":
            if username == self.admin_username and password == self.admin_password:
                messagebox.showinfo("Success", "Admin login successful")
                self.admin_dashboard()
            else:
                messagebox.showerror("Error", "Invalid admin credentials")

        elif role == "Customer":
            self.cur.execute(
                "SELECT acc_no, name FROM customers WHERE username=? AND password=?",
                (username, password)
            )
            result = self.cur.fetchone()

            if result:
                self.current_customer_acc = result[0]
                self.current_customer_name = result[1]
                messagebox.showinfo("Success", f"Welcome {self.current_customer_name}")
                self.customer_dashboard()
            else:
                messagebox.showerror("Error", "Invalid customer credentials")

    def admin_dashboard(self):
        self.clear_root()
        self.style_setup()

        top = tk.Frame(self.root, bg="#1f3c88", height=70)
        top.pack(fill="x")

        tk.Label(
            top,
            text="Admin Dashboard",
            font=("Segoe UI", 22, "bold"),
            bg="#1f3c88",
            fg="white"
        ).pack(side="left", padx=20, pady=15)

        ttk.Button(top, text="Logout", command=self.logout).pack(side="right", padx=20, pady=15)

        container = tk.Frame(self.root, bg="#eaf4f4")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        left = tk.Frame(container, bg="white", bd=2, relief="solid")
        left.pack(side="left", fill="y", padx=(0, 10))

        right = tk.Frame(container, bg="white", bd=2, relief="solid")
        right.pack(side="right", fill="both", expand=True)

        buttons = [
            ("Create Account", self.create_account_window),
            ("Deposit", self.deposit_window),
            ("Withdraw", self.withdraw_window),
            ("Check Balance", self.balance_window),
            ("View Customers", self.view_customers),
            ("Search Customer", self.search_customer_window),
            ("Update Customer", self.update_customer_window),
            ("Delete Account", self.delete_account_window),
            ("Transaction History", self.transaction_history_window),
        ]

        for text, cmd in buttons:
            ttk.Button(left, text=text, command=cmd, width=25).pack(padx=15, pady=12)

        info = tk.Label(
            right,
            text="Welcome Admin\n\nUse the left-side menu to manage accounts, transactions, search, update, and deletion.",
            font=("Segoe UI", 16),
            bg="white",
            fg="#333",
            justify="center"
        )
        info.place(relx=0.5, rely=0.5, anchor="center")

    def customer_dashboard(self):
        self.clear_root()
        self.style_setup()

        top = tk.Frame(self.root, bg="#146c94", height=70)
        top.pack(fill="x")

        tk.Label(
            top,
            text=f"Customer Dashboard - {self.current_customer_name}",
            font=("Segoe UI", 20, "bold"),
            bg="#146c94",
            fg="white"
        ).pack(side="left", padx=20, pady=15)

        ttk.Button(top, text="Logout", command=self.logout).pack(side="right", padx=20, pady=15)

        main = tk.Frame(self.root, bg="#eaf4f4")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        card = tk.Frame(main, bg="white", bd=2, relief="solid")
        card.pack(pady=30, ipadx=30, ipady=20)

        ttk.Button(card, text="Check My Balance", width=30, command=self.customer_balance).pack(pady=15)
        ttk.Button(card, text="View My Transactions", width=30, command=self.customer_transactions).pack(pady=15)

    def customer_balance(self):
        self.cur.execute(
            "SELECT name, balance, account_type FROM customers WHERE acc_no=?",
            (self.current_customer_acc,)
        )
        result = self.cur.fetchone()

        if result:
            messagebox.showinfo(
                "My Balance",
                f"Name: {result[0]}\nAccount Type: {result[2]}\nBalance: ₹{result[1]:.2f}"
            )

    def customer_transactions(self):
        win = tk.Toplevel(self.root)
        win.title("My Transactions")
        win.geometry("700x400")

        tree = ttk.Treeview(win, columns=("ID", "Type", "Amount", "Date"), show="headings")
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for col in ("ID", "Type", "Amount", "Date"):
            tree.heading(col, text=col)
            tree.column(col, width=150)

        self.cur.execute(
            "SELECT trans_id, trans_type, amount, trans_date FROM transactions WHERE acc_no=?",
            (self.current_customer_acc,)
        )
        rows = self.cur.fetchall()

        for row in rows:
            tree.insert("", "end", values=row)

    def create_account_window(self):
        win = tk.Toplevel(self.root)
        win.title("Create Account")
        win.geometry("520x680")
        win.configure(bg="#f8f9fa")

        next_acc_no = self.get_next_account_number()

        ttk.Label(win, text="Create New Account", style="SubHeader.TLabel").grid(
            row=0, column=0, columnspan=2, pady=15
        )

        ttk.Label(win, text="Account Number (Auto Generated)").grid(row=1, column=0, padx=12, pady=10, sticky="w")
        acc_no_label = ttk.Label(win, text=str(next_acc_no), font=("Segoe UI", 11, "bold"))
        acc_no_label.grid(row=1, column=1, padx=12, pady=10, sticky="w")

        fields = {}

        labels = [
            "Name", "Father Name", "Mobile", "Address",
            "Aadhaar", "Initial Balance", "Username", "Password"
        ]

        for i, label in enumerate(labels, start=2):
            ttk.Label(win, text=label).grid(row=i, column=0, padx=12, pady=10, sticky="w")
            entry = ttk.Entry(win, width=30)
            entry.grid(row=i, column=1, padx=12, pady=10)
            fields[label] = entry

        ttk.Label(win, text="Account Type").grid(row=10, column=0, padx=12, pady=10, sticky="w")
        account_type_var = tk.StringVar()
        account_type_combo = ttk.Combobox(win, textvariable=account_type_var, state="readonly", width=27)
        account_type_combo["values"] = ("Savings", "Current", "Salary", "Fixed Deposit")
        account_type_combo.grid(row=10, column=1, padx=12, pady=10)
        account_type_combo.current(0)

        show_var = tk.BooleanVar()

        def toggle_password():
            fields["Password"].config(show="" if show_var.get() else "*")

        fields["Password"].config(show="*")
        ttk.Checkbutton(
            win,
            text="Show Password",
            variable=show_var,
            command=toggle_password
        ).grid(row=11, column=1, sticky="w", padx=12)

        def save_account():
            try:
                acc_no = self.get_next_account_number()
                name = fields["Name"].get().strip()
                father_name = fields["Father Name"].get().strip()
                mobile = fields["Mobile"].get().strip()
                address = fields["Address"].get().strip()
                aadhaar = fields["Aadhaar"].get().strip()
                balance_text = fields["Initial Balance"].get().strip()
                username = fields["Username"].get().strip()
                password = fields["Password"].get().strip()
                account_type = account_type_var.get()

                if not name or not father_name or not username or not password:
                    messagebox.showerror("Error", "Name, Father Name, Username and Password are required")
                    return

                if len(mobile) != 10 or not mobile.isdigit():
                    messagebox.showerror("Error", "Mobile number must be 10 digits")
                    return

                if len(aadhaar) != 12 or not aadhaar.isdigit():
                    messagebox.showerror("Error", "Aadhaar must be 12 digits")
                    return

                balance = float(balance_text)
                if balance < 0:
                    messagebox.showerror("Error", "Balance cannot be negative")
                    return

                self.cur.execute("""
                    INSERT INTO customers
                    (acc_no, name, father_name, mobile, address, aadhaar, account_type, balance, username, password)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    acc_no, name, father_name, mobile, address, aadhaar,
                    account_type, balance, username, password
                ))

                if balance > 0:
                    self.cur.execute("""
                        INSERT INTO transactions (acc_no, trans_type, amount, trans_date)
                        VALUES (?, ?, ?, ?)
                    """, (
                        acc_no, "Initial Deposit", balance,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ))

                self.conn.commit()

                messagebox.showinfo(
                    "Success",
                    f"Account created successfully\n\nGenerated Account No: {acc_no}"
                )
                win.destroy()

            except sqlite3.IntegrityError as e:
                if "customers.acc_no" in str(e):
                    messagebox.showerror("Error", "Account number already exists")
                else:
                    messagebox.showerror("Error", "Username already exists")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numeric values")

        ttk.Button(win, text="Create Account", command=save_account).grid(
            row=12, column=0, columnspan=2, pady=20
        )

    def deposit_window(self):
        self.money_window("Deposit")

    def withdraw_window(self):
        self.money_window("Withdraw")

    def money_window(self, action):
        win = tk.Toplevel(self.root)
        win.title(f"{action} Money")
        win.geometry("400x280")

        ttk.Label(win, text="Account Number").pack(pady=10)
        acc_entry = ttk.Entry(win, width=30)
        acc_entry.pack(pady=5)

        ttk.Label(win, text=f"{action} Amount").pack(pady=10)
        amount_entry = ttk.Entry(win, width=30)
        amount_entry.pack(pady=5)

        def submit():
            try:
                acc_no = int(acc_entry.get())
                amount = float(amount_entry.get())

                if amount <= 0:
                    messagebox.showerror("Error", "Amount must be greater than 0")
                    return

                self.cur.execute("SELECT balance FROM customers WHERE acc_no=?", (acc_no,))
                result = self.cur.fetchone()

                if not result:
                    messagebox.showerror("Error", "Account not found")
                    return

                old_balance = result[0]

                if action == "Deposit":
                    new_balance = old_balance + amount
                else:
                    if amount > old_balance:
                        messagebox.showerror("Error", "Insufficient balance")
                        return
                    new_balance = old_balance - amount

                self.cur.execute("UPDATE customers SET balance=? WHERE acc_no=?", (new_balance, acc_no))
                self.cur.execute("""
                    INSERT INTO transactions (acc_no, trans_type, amount, trans_date)
                    VALUES (?, ?, ?, ?)
                """, (acc_no, action, amount, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

                self.conn.commit()
                messagebox.showinfo("Success", f"{action} successful\nNew Balance: ₹{new_balance:.2f}")
                win.destroy()

            except ValueError:
                messagebox.showerror("Error", "Please enter valid inputs")

        ttk.Button(win, text=action, command=submit).pack(pady=20)

    def balance_window(self):
        win = tk.Toplevel(self.root)
        win.title("Check Balance")
        win.geometry("400x250")

        ttk.Label(win, text="Account Number").pack(pady=15)
        acc_entry = ttk.Entry(win, width=30)
        acc_entry.pack(pady=5)

        def check():
            try:
                acc_no = int(acc_entry.get())
                self.cur.execute(
                    "SELECT name, account_type, balance FROM customers WHERE acc_no=?",
                    (acc_no,)
                )
                result = self.cur.fetchone()

                if result:
                    messagebox.showinfo(
                        "Balance Details",
                        f"Name: {result[0]}\nAccount Type: {result[1]}\nBalance: ₹{result[2]:.2f}"
                    )
                else:
                    messagebox.showerror("Error", "Account not found")
            except ValueError:
                messagebox.showerror("Error", "Enter valid account number")

        ttk.Button(win, text="Check", command=check).pack(pady=20)

    def view_customers(self):
        win = tk.Toplevel(self.root)
        win.title("All Customers")
        win.geometry("1150x500")

        tree = ttk.Treeview(
            win,
            columns=("Acc No", "Name", "Father Name", "Mobile", "Address", "Aadhaar", "Type", "Balance", "Username"),
            show="headings"
        )
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        cols = ("Acc No", "Name", "Father Name", "Mobile", "Address", "Aadhaar", "Type", "Balance", "Username")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        self.cur.execute("""
            SELECT acc_no, name, father_name, mobile, address, aadhaar, account_type, balance, username
            FROM customers
        """)
        rows = self.cur.fetchall()

        for row in rows:
            tree.insert("", "end", values=row)

    def search_customer_window(self):
        win = tk.Toplevel(self.root)
        win.title("Search Customer")
        win.geometry("900x450")

        top = tk.Frame(win, bg="white")
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="Enter Account No / Name / Mobile").pack(side="left", padx=10)
        search_entry = ttk.Entry(top, width=35)
        search_entry.pack(side="left", padx=10)

        tree = ttk.Treeview(
            win,
            columns=("Acc No", "Name", "Mobile", "Type", "Balance", "Username"),
            show="headings"
        )
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for col in ("Acc No", "Name", "Mobile", "Type", "Balance", "Username"):
            tree.heading(col, text=col)
            tree.column(col, width=140)

        def search():
            value = search_entry.get().strip()

            for item in tree.get_children():
                tree.delete(item)

            query = """
                SELECT acc_no, name, mobile, account_type, balance, username
                FROM customers
                WHERE CAST(acc_no AS TEXT) LIKE ? OR name LIKE ? OR mobile LIKE ?
            """
            like_value = f"%{value}%"
            self.cur.execute(query, (like_value, like_value, like_value))
            rows = self.cur.fetchall()

            if rows:
                for row in rows:
                    tree.insert("", "end", values=row)
            else:
                messagebox.showinfo("Search", "No matching customer found")

        ttk.Button(top, text="Search", command=search).pack(side="left", padx=10)

    def update_customer_window(self):
        win = tk.Toplevel(self.root)
        win.title("Update Customer")
        win.geometry("550x700")

        ttk.Label(win, text="Enter Account No").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        acc_entry = ttk.Entry(win, width=30)
        acc_entry.grid(row=0, column=1, padx=10, pady=10)

        labels = ["Name", "Father Name", "Mobile", "Address", "Aadhaar", "Balance", "Username", "Password"]
        fields = {}

        for i, label in enumerate(labels, start=1):
            ttk.Label(win, text=label).grid(row=i, column=0, padx=10, pady=10, sticky="w")
            ent = ttk.Entry(win, width=30)
            ent.grid(row=i, column=1, padx=10, pady=10)
            fields[label] = ent

        ttk.Label(win, text="Account Type").grid(row=9, column=0, padx=10, pady=10, sticky="w")
        account_type_var = tk.StringVar()
        account_combo = ttk.Combobox(win, textvariable=account_type_var, state="readonly", width=27)
        account_combo["values"] = ("Savings", "Current", "Salary", "Fixed Deposit")
        account_combo.grid(row=9, column=1, padx=10, pady=10)
        account_combo.current(0)

        show_var = tk.BooleanVar()

        def toggle_password():
            fields["Password"].config(show="" if show_var.get() else "*")

        fields["Password"].config(show="*")
        ttk.Checkbutton(
            win,
            text="Show Password",
            variable=show_var,
            command=toggle_password
        ).grid(row=10, column=1, sticky="w", padx=10)

        def fetch_data():
            try:
                acc_no = int(acc_entry.get())

                self.cur.execute("""
                    SELECT name, father_name, mobile, address, aadhaar, account_type, balance, username, password
                    FROM customers WHERE acc_no=?
                """, (acc_no,))
                result = self.cur.fetchone()

                if result:
                    fields["Name"].delete(0, tk.END)
                    fields["Name"].insert(0, result[0])

                    fields["Father Name"].delete(0, tk.END)
                    fields["Father Name"].insert(0, result[1])

                    fields["Mobile"].delete(0, tk.END)
                    fields["Mobile"].insert(0, result[2])

                    fields["Address"].delete(0, tk.END)
                    fields["Address"].insert(0, result[3])

                    fields["Aadhaar"].delete(0, tk.END)
                    fields["Aadhaar"].insert(0, result[4])

                    account_type_var.set(result[5])

                    fields["Balance"].delete(0, tk.END)
                    fields["Balance"].insert(0, result[6])

                    fields["Username"].delete(0, tk.END)
                    fields["Username"].insert(0, result[7])

                    fields["Password"].delete(0, tk.END)
                    fields["Password"].insert(0, result[8])
                else:
                    messagebox.showerror("Error", "Account not found")

            except ValueError:
                messagebox.showerror("Error", "Enter valid account number")

        def update_data():
            try:
                acc_no = int(acc_entry.get())
                name = fields["Name"].get().strip()
                father_name = fields["Father Name"].get().strip()
                mobile = fields["Mobile"].get().strip()
                address = fields["Address"].get().strip()
                aadhaar = fields["Aadhaar"].get().strip()
                account_type = account_type_var.get()
                balance = float(fields["Balance"].get())
                username = fields["Username"].get().strip()
                password = fields["Password"].get().strip()

                if not name or not father_name or not username or not password:
                    messagebox.showerror("Error", "Required fields cannot be empty")
                    return

                if len(mobile) != 10 or not mobile.isdigit():
                    messagebox.showerror("Error", "Mobile number must be 10 digits")
                    return

                if len(aadhaar) != 12 or not aadhaar.isdigit():
                    messagebox.showerror("Error", "Aadhaar must be 12 digits")
                    return

                self.cur.execute("""
                    UPDATE customers
                    SET name=?, father_name=?, mobile=?, address=?, aadhaar=?, account_type=?, balance=?, username=?, password=?
                    WHERE acc_no=?
                """, (
                    name, father_name, mobile, address, aadhaar,
                    account_type, balance, username, password, acc_no
                ))

                self.conn.commit()
                messagebox.showinfo("Success", "Customer details updated successfully")
                win.destroy()

            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username already exists")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid data")

        ttk.Button(win, text="Fetch Data", command=fetch_data).grid(row=11, column=0, pady=20)
        ttk.Button(win, text="Update", command=update_data).grid(row=11, column=1, pady=20)

    def delete_account_window(self):
        win = tk.Toplevel(self.root)
        win.title("Delete Account")
        win.geometry("400x250")

        ttk.Label(win, text="Account Number").pack(pady=20)
        acc_entry = ttk.Entry(win, width=30)
        acc_entry.pack(pady=5)

        def delete_account():
            try:
                acc_no = int(acc_entry.get())

                self.cur.execute("SELECT name FROM customers WHERE acc_no=?", (acc_no,))
                result = self.cur.fetchone()

                if not result:
                    messagebox.showerror("Error", "Account not found")
                    return

                confirm = messagebox.askyesno("Confirm Delete", f"Delete account of {result[0]}?")

                if confirm:
                    self.cur.execute("DELETE FROM transactions WHERE acc_no=?", (acc_no,))
                    self.cur.execute("DELETE FROM customers WHERE acc_no=?", (acc_no,))
                    self.conn.commit()

                    messagebox.showinfo("Success", "Account deleted successfully")
                    win.destroy()

            except ValueError:
                messagebox.showerror("Error", "Enter valid account number")

        ttk.Button(win, text="Delete Account", command=delete_account).pack(pady=20)

    def transaction_history_window(self):
        win = tk.Toplevel(self.root)
        win.title("Transaction History")
        win.geometry("900x500")

        top = tk.Frame(win, bg="white")
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="From Date (YYYY-MM-DD)").pack(side="left", padx=8)
        from_entry = ttk.Entry(top, width=15)
        from_entry.pack(side="left", padx=5)

        ttk.Label(top, text="To Date (YYYY-MM-DD)").pack(side="left", padx=8)
        to_entry = ttk.Entry(top, width=15)
        to_entry.pack(side="left", padx=5)

        tree = ttk.Treeview(win, columns=("ID", "Acc No", "Type", "Amount", "Date"), show="headings")
        tree.pack(fill="both", expand=True, padx=10, pady=10)

        for col in ("ID", "Acc No", "Type", "Amount", "Date"):
            tree.heading(col, text=col)
            tree.column(col, width=150)

        def load_transactions(rows):
            for item in tree.get_children():
                tree.delete(item)
            for row in rows:
                tree.insert("", "end", values=row)

        def show_all():
            self.cur.execute("SELECT * FROM transactions")
            rows = self.cur.fetchall()
            load_transactions(rows)

        def filter_by_date():
            from_date = from_entry.get().strip()
            to_date = to_entry.get().strip()

            try:
                datetime.strptime(from_date, "%Y-%m-%d")
                datetime.strptime(to_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Date format must be YYYY-MM-DD")
                return

            query = """
                SELECT * FROM transactions
                WHERE date(trans_date) BETWEEN ? AND ?
            """
            self.cur.execute(query, (from_date, to_date))
            rows = self.cur.fetchall()
            load_transactions(rows)

            if not rows:
                messagebox.showinfo("Filter", "No transactions found for this date range")

        ttk.Button(top, text="Filter", command=filter_by_date).pack(side="left", padx=10)
        ttk.Button(top, text="Show All", command=show_all).pack(side="left", padx=10)

        show_all()


if __name__ == "__main__":
    root = tk.Tk()
    app = BankSystem(root)
    root.mainloop()