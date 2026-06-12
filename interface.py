"""
LOAN EXPERT SYSTEM — SIMPLE TKINTER INTERFACE
==============================================
A clean, single-window interface to query the Prolog expert system.

How it works:
  1. Pick a customer from the sidebar list
  2. Python calls: swipl -q -l loan_risk_expert_system.pl -g "analyze_customer(john)" -t halt
  3. Prolog prints the analysis to stdout
  4. Python parses the output and shows it in the main panel

Requirements:
  - Python 3.8+  (no extra packages needed — all stdlib)
  - SWI-Prolog installed: https://www.swi-prolog.org/download/stable
  - loan_risk_expert_system.pl in the same folder as this file

Run:
  python loan_interface.py
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
import subprocess
import os
import sys
import re


# ─────────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────────

PROLOG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "loan_risk_expert_system.pl"
)

def load_customers():
    customers = []
    try:
        with open(PROLOG_FILE, "r") as f:
            for line in f:
                m = re.match(r"^customer_age\(([^,]+),", line)
                if m:
                    customers.append(m.group(1).strip())
    except Exception:
        pass
    # Remove duplicates but keep order
    unique_customers = []
    for c in customers:
        if c not in unique_customers:
            unique_customers.append(c)
    return unique_customers if unique_customers else ["john", "mary", "david", "sarah", "mike"]

CUSTOMERS = load_customers()

# Colour palette (Light Theme)
C = {
    "bg":         "#F5F5F7",
    "sidebar":    "#E8E8EB",
    "panel":      "#FFFFFF",
    "card":       "#FFFFFF",
    "border":     "#D1D1D6",
    "accent":     "#9A7B4F",   # dark gold
    "accent2":    "#007AFF",   # blue
    "green":      "#34C759",
    "red":        "#FF3B30",
    "text":       "#1C1C1E",
    "muted":      "#8E8E93",
    "label":      "#505050",
}


# ─────────────────────────────────────────────
#  PROLOG BRIDGE  (the actual connection layer)
# ─────────────────────────────────────────────

def run_prolog(customer: str) -> str:
    """
    Call SWI-Prolog as a subprocess and return its printed output.
    The command is:  swipl -q -l <file> -g analyze_customer(<customer>) -t halt
    """
    swipl_exe = "swipl"
    if os.name == 'nt' and os.path.exists(r"C:\Program Files\swipl\bin\swipl.exe"):
        swipl_exe = r"C:\Program Files\swipl\bin\swipl.exe"
        
    try:
        result = subprocess.run(
            [swipl_exe, "-q",
             "-l", PROLOG_FILE,
             "-g", f"analyze_customer({customer})",
             "-t", "halt"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout
    except FileNotFoundError:
        return "ERROR: SWI-Prolog not found. Install from https://www.swi-prolog.org"
    except subprocess.TimeoutExpired:
        return "ERROR: Prolog query timed out."


def parse_output(raw: str) -> dict:
    """
    Turn Prolog's printed lines into a dict.
    Lines look like:  "  Age               : 35 years"
    """
    data = {}
    for line in raw.splitlines():
        if ":" in line and not line.strip().startswith("="):
            key, _, val = line.partition(":")
            k = key.strip().lstrip("-").strip()
            v = val.strip()
            if k and v:
                data[k] = v
    return data


def analyze(customer: str) -> dict:
    raw = run_prolog(customer)
    d = parse_output(raw)
    d["_raw"] = raw
    return d

def run_prolog_lists() -> str:
    swipl_exe = "swipl"
    if os.name == 'nt' and os.path.exists(r"C:\Program Files\swipl\bin\swipl.exe"):
        swipl_exe = r"C:\Program Files\swipl\bin\swipl.exe"
        
    try:
        result = subprocess.run(
            [swipl_exe, "-q",
             "-l", PROLOG_FILE,
             "-g", "approved_list(A), write('Approved List : '), write(A), nl, rejected_list(R), write('Rejected List : '), write(R), nl",
             "-t", "halt"],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout
    except Exception as e:
        return str(e)

def analyze_lists() -> dict:
    raw = run_prolog_lists()
    d = parse_output(raw)
    d["_raw"] = raw
    return d


# ─────────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────────

class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Loan Expert System")
        self.geometry("820x580")
        self.configure(bg=C["bg"])
        self.resizable(True, True)
        self.minsize(640, 480)

        self._selected = tk.StringVar()
        self._build_ui()

        # Auto-select first customer
        self.after(100, lambda: self._select(CUSTOMERS[0]))

    # ── Build UI ─────────────────────────────

    def _build_ui(self):
        # Root is split: sidebar (left) | main panel (right)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main()

    def _build_sidebar(self):
        sb = tk.Frame(self, bg=C["sidebar"], width=200)
        sb.grid(row=0, column=0, sticky="ns")
        sb.grid_propagate(False)

        # Title
        tk.Label(
            sb, text="LOAN\nEXPERT\nSYSTEM",
            bg=C["sidebar"], fg=C["accent"],
            font=("Georgia", 15, "bold"),
            justify="left", padx=20, pady=24
        ).pack(anchor="w")

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", padx=16)

        tk.Label(
            sb, text="CUSTOMERS",
            bg=C["sidebar"], fg=C["muted"],
            font=("Courier", 9), padx=20, pady=14
        ).pack(anchor="w")

        # One button per customer
        self._btns = {}
        self._customer_list_frame = tk.Frame(sb, bg=C["sidebar"])
        self._customer_list_frame.pack(fill="x")
        self._render_sidebar_customers()

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", padx=16, pady=(10, 10))

        btn = tk.Button(
            sb,
            text="  ➕ New Customer",
            bg=C["sidebar"], fg=C["accent2"],
            activebackground=C["card"],
            activeforeground=C["text"],
            relief="flat", anchor="w",
            font=("Georgia", 11, "bold"),
            padx=16, pady=9,
            cursor="hand2",
            command=self._show_new_customer_form
        )
        btn.pack(fill="x")
        self._new_cust_btn = btn

        btn_lists = tk.Button(
            sb,
            text="  📋 View Arrays/Lists",
            bg=C["sidebar"], fg=C["accent"],
            activebackground=C["card"],
            activeforeground=C["text"],
            relief="flat", anchor="w",
            font=("Georgia", 11, "bold"),
            padx=16, pady=9,
            cursor="hand2",
            command=self._show_arrays_view
        )
        btn_lists.pack(fill="x")
        self._lists_btn = btn_lists

        # Bottom: Prolog tag
        tk.Label(
            sb, text="⚙  SWI-Prolog bridge",
            bg=C["sidebar"], fg=C["muted"],
            font=("Courier", 8), padx=20
        ).pack(side="bottom", anchor="w", pady=16)

    def _render_sidebar_customers(self):
        for widget in self._customer_list_frame.winfo_children():
            widget.destroy()
        self._btns = {}
        for name in CUSTOMERS:
            btn = tk.Button(
                self._customer_list_frame,
                text=f"  {name.capitalize()}",
                bg=C["sidebar"], fg=C["label"],
                activebackground=C["card"],
                activeforeground=C["text"],
                relief="flat", anchor="w",
                font=("Georgia", 11),
                padx=16, pady=9,
                cursor="hand2",
                command=lambda n=name: self._select(n)
            )
            btn.pack(fill="x")
            self._btns[name] = btn

    def _build_main(self):
        main = tk.Frame(self, bg=C["bg"])
        main.grid(row=0, column=1, sticky="nsew")
        main.rowconfigure(1, weight=1)
        main.columnconfigure(0, weight=1)

        # Top bar
        topbar = tk.Frame(main, bg=C["panel"], pady=12, padx=20)
        topbar.grid(row=0, column=0, sticky="ew")

        self._title_lbl = tk.Label(
            topbar, text="Select a customer",
            bg=C["panel"], fg=C["text"],
            font=("Georgia", 14, "bold")
        )
        self._title_lbl.pack(side="left")

        self._badge = tk.Label(
            topbar, text="",
            bg=C["panel"], fg=C["panel"],
            font=("Courier", 10, "bold"),
            padx=12, pady=4
        )
        self._badge.pack(side="right")

        # Scrollable result area
        scroll_outer = tk.Frame(main, bg=C["bg"])
        scroll_outer.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        scroll_outer.rowconfigure(0, weight=1)
        scroll_outer.columnconfigure(0, weight=1)

        canvas = tk.Canvas(scroll_outer, bg=C["bg"], highlightthickness=0)
        vsb = tk.Scrollbar(scroll_outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)

        vsb.grid(row=0, column=1, sticky="ns")
        canvas.grid(row=0, column=0, sticky="nsew")

        self._content = tk.Frame(canvas, bg=C["bg"])
        cw = canvas.create_window((0, 0), window=self._content, anchor="nw")

        def _resize(e):
            canvas.itemconfig(cw, width=e.width)
        def _scroll_cfg(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
        def _wheel(e):
            canvas.yview_scroll(int(-1*(e.delta/120)), "units")

        canvas.bind("<Configure>", _resize)
        self._content.bind("<Configure>", _scroll_cfg)
        canvas.bind_all("<MouseWheel>", _wheel)

        # Status bar
        self._status = tk.StringVar(value="Ready.")
        tk.Label(
            main, textvariable=self._status,
            bg=C["border"], fg=C["muted"],
            font=("Courier", 9), padx=12, pady=4, anchor="w"
        ).grid(row=2, column=0, sticky="ew")

    # ── Interaction ──────────────────────────

    def _show_arrays_view(self):
        # Highlight Lists button
        for btn in self._btns.values():
            btn.config(bg=C["sidebar"], fg=C["label"])
        if hasattr(self, '_new_cust_btn'):
            self._new_cust_btn.config(bg=C["sidebar"], fg=C["accent2"])
        if hasattr(self, '_lists_btn'):
            self._lists_btn.config(bg=C["card"], fg=C["accent"])

        self._title_lbl.config(text="System Arrays & Lists")
        self._badge.config(text="", bg=C["panel"])
        self._status.set("Querying Prolog for predefined arrays...")
        self.update_idletasks()

        # Clear previous content
        for w in self._content.winfo_children():
            w.destroy()

        data = analyze_lists()

        p = 20
        pad = {"padx": p, "pady": (0, 14)}

        self._section(self._content, "PREDEFINED USER LISTS", pad)

        grid = tk.Frame(self._content, bg=C["bg"])
        grid.pack(fill="x", padx=p, pady=(0, 16))

        for key in ["Approved List", "Rejected List"]:
            val = data.get(key, "[]")
            row = tk.Frame(grid, bg=C["card"])
            row.pack(fill="x", pady=2)

            tk.Label(row, text=key, width=26, anchor="w",
                     bg=C["card"], fg=C["label"],
                     font=("Courier", 10, "bold"), padx=10, pady=7
                     ).pack(side="left")

            tk.Frame(row, bg=C["border"], width=1).pack(side="left", fill="y")

            tk.Label(row, text=val, anchor="w",
                     bg=C["card"], fg=C["text"],
                     font=("Courier", 11), padx=10
                     ).pack(side="left", fill="x", expand=True)

        raw = data.get("_raw", "")
        if raw:
            self._section(self._content, "RAW PROLOG OUTPUT", pad)
            raw_text = tk.Text(self._content, bg=C["card"], fg=C["text"], font=("Courier", 9),
                               height=8, wrap="word", bd=1, relief="solid", highlightthickness=0)
            raw_text.pack(fill="x", padx=p, pady=(0, 20))
            raw_text.insert("1.0", raw)
            raw_text.config(state="disabled")

        self._status.set("Done — loaded predefined arrays.")

    def _select(self, name: str):
        # Highlight the active sidebar button
        for n, btn in self._btns.items():
            if n == name:
                btn.config(bg=C["card"], fg=C["accent"])
            else:
                btn.config(bg=C["sidebar"], fg=C["label"])

        if hasattr(self, '_new_cust_btn'):
            self._new_cust_btn.config(bg=C["sidebar"], fg=C["accent2"])
        if hasattr(self, '_lists_btn'):
            self._lists_btn.config(bg=C["sidebar"], fg=C["accent"])

        self._title_lbl.config(text=name.capitalize())
        self._badge.config(text="", bg=C["panel"])
        self._status.set(f"Querying Prolog:  analyze_customer({name})  …")
        self.update_idletasks()

        data = analyze(name)
        self._render(data)

        decision = data.get("Decision", "")
        if "approv" in decision.lower():
            self._badge.config(text=" APPROVED ", bg=C["green"], fg="#0A2010")
        elif "reject" in decision.lower() or "denied" in decision.lower():
            self._badge.config(text=" REJECTED ", bg=C["red"], fg="#2A0808")

        self._status.set(f"Done — Prolog returned {len(data)-1} fields for {name}.")

    def _show_new_customer_form(self):
        # Highlight New Customer button
        for btn in self._btns.values():
            btn.config(bg=C["sidebar"], fg=C["label"])
        if hasattr(self, '_new_cust_btn'):
            self._new_cust_btn.config(bg=C["card"], fg=C["accent2"])
        if hasattr(self, '_lists_btn'):
            self._lists_btn.config(bg=C["sidebar"], fg=C["accent"])

        self._title_lbl.config(text="Add New Customer")
        self._badge.config(text="", bg=C["panel"])
        self._status.set("Enter customer details to add them to the expert system.")
        self.update_idletasks()

        # Clear previous content
        for w in self._content.winfo_children():
            w.destroy()

        p = 20
        pad = {"padx": p, "pady": (0, 10)}

        self._section(self._content, "CUSTOMER DETAILS", pad)
        
        form_frame = tk.Frame(self._content, bg=C["bg"])
        form_frame.pack(fill="x", padx=p, pady=(0, 16))
        
        fields = [
            ("Name (lowercase, no spaces):", "name", tk.Entry),
            ("Age:", "age", tk.Entry),
            ("Monthly Income ($):", "income", tk.Entry),
            ("Credit Score (300-850):", "score", tk.Entry),
            ("Employment Status:", "emp", ("employed", "self_employed", "unemployed")),
            ("Existing Debt ($):", "debt", tk.Entry),
            ("Loan Amount Requested ($):", "loan", tk.Entry),
            ("Loan Purpose:", "purpose", ("home", "business", "education", "vehicle", "personal"))
        ]

        self._form_vars = {}

        for r, field in enumerate(fields):
            label_text, key, widget_type = field
            
            tk.Label(form_frame, text=label_text, width=28, anchor="w",
                     bg=C["bg"], fg=C["label"], font=("Courier", 10)).grid(row=r, column=0, pady=6, sticky="w")
            
            var = tk.StringVar()
            self._form_vars[key] = var
            
            if widget_type == tk.Entry:
                w = tk.Entry(form_frame, textvariable=var, font=("Georgia", 11), bg=C["card"], fg=C["text"], relief="solid", bd=1)
                w.grid(row=r, column=1, pady=6, sticky="ew")
            else:
                # OptionMenu for tuples
                options = widget_type
                var.set(options[0])
                w = ttk.Combobox(form_frame, textvariable=var, values=options, state="readonly", font=("Georgia", 11))
                w.grid(row=r, column=1, pady=6, sticky="ew")
        
        form_frame.columnconfigure(1, weight=1)
        
        # Error Label
        self._form_error_var = tk.StringVar()
        tk.Label(self._content, textvariable=self._form_error_var, fg=C["red"], bg=C["bg"], font=("Courier", 10)).pack(anchor="w", padx=p)

        # Submit button
        submit_btn = tk.Button(self._content, text="Save & Analyze", bg=C["accent2"], fg="white",
                               activebackground="#0056b3", activeforeground="white",
                               font=("Georgia", 11, "bold"), relief="flat", cursor="hand2",
                               padx=20, pady=10, command=self._save_new_customer)
        submit_btn.pack(anchor="w", padx=p, pady=16)

    def _save_new_customer(self):
        name = self._form_vars["name"].get().strip().lower()
        if not name or not name.isalpha():
            self._form_error_var.set("Error: Name must be alphabetic and no spaces.")
            return
        
        if name in CUSTOMERS:
            self._form_error_var.set(f"Error: Customer '{name}' already exists.")
            return

        try:
            age = int(self._form_vars["age"].get())
            income = int(self._form_vars["income"].get())
            score = int(self._form_vars["score"].get())
            debt = int(self._form_vars["debt"].get())
            loan = int(self._form_vars["loan"].get())
        except ValueError:
            self._form_error_var.set("Error: Age, Income, Score, Debt, and Loan must be integers.")
            return

        emp = self._form_vars["emp"].get()
        purpose = self._form_vars["purpose"].get()

        # Append to prolog file
        facts = f"\n% CUSTOMER: {name}\n"
        facts += f"customer_age({name},{age}).\n"
        facts += f"customer_income({name},{income}).\n"
        facts += f"customer_credit_score({name},{score}).\n"
        facts += f"customer_employment({name},{emp}).\n"
        facts += f"customer_existing_debt({name},{debt}).\n"
        facts += f"loan_amount_requested({name},{loan}).\n"
        facts += f"loan_purpose({name},{purpose}).\n"

        try:
            with open(PROLOG_FILE, "a") as f:
                f.write(facts)
        except Exception as e:
            self._form_error_var.set(f"Error saving to file: {e}")
            return
        
        # Update global list
        CUSTOMERS.append(name)
        
        # Update UI
        self._render_sidebar_customers()
        self._select(name)

    # ── Render result cards ──────────────────

    def _render(self, data: dict):
        # Clear previous content
        for w in self._content.winfo_children():
            w.destroy()

        p = 20
        pad = {"padx": p, "pady": (0, 14)}

        # ── Decision reason ──
        reason = data.get("Reason", "")
        if reason:
            self._section(self._content, "DECISION", pad)
            tk.Label(
                self._content, text=reason,
                bg=C["bg"], fg=C["text"],
                font=("Georgia", 11, "italic"),
                wraplength=540, justify="left", anchor="w"
            ).pack(fill="x", **pad)

        # ── Key financials ──
        fields = [
            ("Customer Name",     "Customer"),
            ("Monthly Income",    "Income"),
            ("Debt-to-Income (%)","DTI (%)"),
            ("Credit Risk",       "Credit Risk"),
        ]

        self._section(self._content, "FINANCIAL PROFILE", pad)
        grid = tk.Frame(self._content, bg=C["bg"])
        grid.pack(fill="x", padx=p, pady=(0, 16))

        for i, (label, key) in enumerate(fields):
            val = data.get(key, "—")
            row = tk.Frame(grid, bg=C["card"])
            row.pack(fill="x", pady=2)

            tk.Label(row, text=label, width=26, anchor="w",
                     bg=C["card"], fg=C["label"],
                     font=("Courier", 10), padx=10, pady=7
                     ).pack(side="left")

            tk.Frame(row, bg=C["border"], width=1).pack(side="left", fill="y")

            tk.Label(row, text=val, anchor="w",
                     bg=C["card"], fg=C["text"],
                     font=("Georgia", 10), padx=10
                     ).pack(side="left", fill="x", expand=True)

        raw = data.get("_raw", "")

        # ── Raw Output Section ──
        self._section(self._content, "RAW PROLOG OUTPUT", pad)
        raw_text = tk.Text(self._content, bg=C["card"], fg=C["text"], font=("Courier", 9),
                           height=16, wrap="word", bd=1, relief="solid", highlightthickness=0)
        raw_text.pack(fill="x", padx=p, pady=(0, 20))
        raw_text.insert("1.0", raw)
        raw_text.config(state="disabled")

    def _section(self, parent, title: str, pad: dict):
        """A small section heading with an accent underline."""
        f = tk.Frame(parent, bg=C["bg"])
        f.pack(fill="x", padx=pad["padx"], pady=(16, 6))
        tk.Label(f, text=title, bg=C["bg"], fg=C["accent"],
                 font=("Courier", 9, "bold")).pack(anchor="w")
        tk.Frame(f, bg=C["border"], height=1).pack(fill="x", pady=(4, 0))


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    if not os.path.exists(PROLOG_FILE):
        print(f"\nCannot find: {PROLOG_FILE}")
        print("Put loan_risk_expert_system.pl in the same folder as this script.\n")
        sys.exit(1)

    App().mainloop()