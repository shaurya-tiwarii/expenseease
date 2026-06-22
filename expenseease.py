import csv, os, shutil
from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from PIL import Image, ImageTk
import pandas as pd
import matplotlib.pyplot as plt

DATA="expenses.csv"; BUDGET="budget.txt"; ATTACH="attachments"
FIELDS=["id","date","category","description","amount","attachment"]

class ExpenseEase(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ExpenseEase - Expense Management")
        self.geometry("1050x680"); self.minsize(900,600)
        os.makedirs(ATTACH,exist_ok=True)
        self.ensure_data()
        self.build()
        self.refresh()
    def ensure_data(self):
        if not os.path.exists(DATA):
            pd.DataFrame(columns=FIELDS).to_csv(DATA,index=False)
        if not os.path.exists(BUDGET): open(BUDGET,"w").write("10000")
    def build(self):
        top=ttk.Frame(self,padding=12); top.pack(fill="x")
        ttk.Label(top,text="ExpenseEase",font=("Arial",22,"bold")).pack(side="left")
        ttk.Button(top,text="Add Expense",command=self.add).pack(side="right",padx=4)
        self.summary=ttk.Label(self,text="",padding=12); self.summary.pack(fill="x")
        cols=("id","date","category","description","amount")
        self.tree=ttk.Treeview(self,columns=cols,show="headings")
        for c in cols:self.tree.heading(c,text=c.title())
        self.tree.column("id",width=55); self.tree.column("amount",width=100)
        self.tree.pack(fill="both",expand=True,padx=12,pady=8)
        menu=ttk.Frame(self,padding=12);menu.pack(fill="x")
    def read(self): return pd.read_csv(DATA,dtype=str).fillna("")
    def refresh(self):
        for i in self.tree.get_children():self.tree.delete(i)
        df=self.read()
        for _,r in df.iterrows(): self.tree.insert("", "end", values=[r[c] for c in ("id","date","category","description","amount")])
        total=pd.to_numeric(df["amount"],errors="coerce").fillna(0).sum()
        budget=float(open(BUDGET).read().strip() or 0); remain=budget-total
        self.summary.config(text=f"Total spent: ₹{total:,.2f}   |   Budget: ₹{budget:,.2f}   |   Remaining: ₹{remain:,.2f}")
    def selected(self):
        s=self.tree.selection()
        if not s:return None
        vals=self.tree.item(s[0],"values");df=self.read()
        m=df[df.id.astype(str)==str(vals[0])]
        return m.iloc[0].to_dict() if len(m) else None
    def add(self):self.form("Add Expense")

if __name__=="__main__":
    ExpenseEase().mainloop()
