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
        ttk.Button(top,text="Budget",command=self.set_budget).pack(side="right",padx=4)
        ttk.Button(top,text="Graph",command=self.graph).pack(side="right",padx=4)
        self.summary=ttk.Label(self,text="",padding=12); self.summary.pack(fill="x")
        cols=("id","date","category","description","amount")
        self.tree=ttk.Treeview(self,columns=cols,show="headings")
        for c in cols:self.tree.heading(c,text=c.title())
        self.tree.column("id",width=55); self.tree.column("amount",width=100)
        self.tree.pack(fill="both",expand=True,padx=12,pady=8)
        menu=ttk.Frame(self,padding=12);menu.pack(fill="x")
        ttk.Button(menu,text="Edit Selected",command=self.edit).pack(side="left",padx=4)
        ttk.Button(menu,text="Delete Selected",command=self.delete).pack(side="left",padx=4)
        ttk.Button(menu,text="Attach Image",command=self.attach).pack(side="left",padx=4)
        ttk.Button(menu,text="Export Report",command=self.report).pack(side="right",padx=4)
    def read(self): return pd.read_csv(DATA,dtype=str).fillna("")
    def refresh(self):
        for i in self.tree.get_children():self.tree.delete(i)
        df=self.read()
        for _,r in df.iterrows(): self.tree.insert("", "end", values=[r[c] for c in ("id","date","category","description","amount")])
        total=pd.to_numeric(df["amount"],errors="coerce").fillna(0).sum()
        budget=float(open(BUDGET).read().strip() or 0); remain=budget-total
        self.summary.config(text=f"Total spent: ₹{total:,.2f}   |   Budget: ₹{budget:,.2f}   |   Remaining: ₹{remain:,.2f}")
        if total>budget: messagebox.showwarning("Budget Alert","Spending has exceeded the configured budget.")
    def form(self,title,row=None):
        w=tk.Toplevel(self);w.title(title);w.geometry("430x430");w.grab_set()
        vars={}; labels=[("date","Date"),("category","Category"),("description","Description"),("amount","Amount")]
        for i,(k,l) in enumerate(labels):
            ttk.Label(w,text=l).pack(anchor="w",padx=20,pady=(10,2));v=tk.StringVar(value=(row.get(k,"") if row else (date.today().isoformat() if k=="date" else "")));vars[k]=v;ttk.Entry(w,textvariable=v).pack(fill="x",padx=20)
        ttk.Label(w,text="Image attachment (optional)").pack(anchor="w",padx=20,pady=(10,2)); path=tk.StringVar(value=row.get("attachment","") if row else "")
        ttk.Entry(w,textvariable=path).pack(fill="x",padx=20)
        def browse():
            f=filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg")])
            if f:path.set(f)
        ttk.Button(w,text="Browse",command=browse).pack(pady=8)
        def save():
            try: float(vars["amount"].get())
            except: messagebox.showerror("Error","Amount must be numeric.");return
            df=self.read()
            if row is None:
                nid=str((pd.to_numeric(df["id"],errors="coerce").max() if len(df) else 0)+1)
                data={"id":nid,**{k:v.get() for k,v in vars.items()},"attachment":""}
                if path.get():
                    dest=os.path.join(ATTACH,os.path.basename(path.get()));shutil.copy2(path.get(),dest);data["attachment"]=dest
                df=pd.concat([df,pd.DataFrame([data])],ignore_index=True)
            else:
                idx=df.index[df.id==row["id"]][0]
                for k,v in vars.items():df.loc[idx,k]=v.get()
            df.to_csv(DATA,index=False);w.destroy();self.refresh()
        ttk.Button(w,text="Save Expense",command=save).pack(pady=15)
    def selected(self):
        s=self.tree.selection()
        if not s:return None
        vals=self.tree.item(s[0],"values");df=self.read()
        m=df[df.id.astype(str)==str(vals[0])]
        return m.iloc[0].to_dict() if len(m) else None
    def add(self):self.form("Add Expense")
    def edit(self):
        r=self.selected()
        if r:self.form("Edit Expense",r)
    def delete(self):
        r=self.selected()
        if not r:return
        if messagebox.askyesno("Delete","Delete selected expense?"):
            df=self.read();df=df[df["id"].astype(str)!=str(r["id"])]
            df.to_csv(DATA,index=False);self.refresh()
    def attach(self):
        r=self.selected()
        if not r:return
        f=filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg")])
        if f:
            dest=os.path.join(ATTACH,os.path.basename(f));shutil.copy2(f,dest)
            df=self.read();df.loc[df.id==r["id"],"attachment"]=dest;df.to_csv(DATA,index=False);self.refresh()
    def set_budget(self):
        w=tk.simpledialog.askstring("Budget","Monthly budget:",initialvalue=open(BUDGET).read().strip(),parent=self)
        if w:
            try:float(w);open(BUDGET,"w").write(w);self.refresh()
            except:messagebox.showerror("Error","Enter a number.")
    def graph(self):
        df=self.read()
        if df.empty:return
        s=pd.to_numeric(df.amount,errors="coerce").fillna(0)
        df["amount_num"]=s
        by=df.groupby("category").amount_num.sum().sort_values(ascending=False)
        by.plot(kind="bar",title="Expenses by Category",ylabel="Amount")
        plt.tight_layout();plt.show()
    def report(self):
        out=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")])
        if out:self.read().to_csv(out,index=False);messagebox.showinfo("Report","Report exported.")

if __name__=="__main__":
    ExpenseEase().mainloop()
