import tkinter as tk
from tkinter import ttk
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

DATA_DIR = Path(__file__).parent.parent / "data"

COLORS = {
    "sidebar": "#0f0f1a",
    "bg": "#16162a",
    "card": "#1c1c3a",
    "accent": "#4f8cff",
    "success": "#2ecc71",
    "warning": "#f39c12",
    "danger": "#e74c3c",
    "text": "#e0e0e0",
    "text_muted": "#8899aa",
    "border": "#2a2a4a",
}

plt.rcParams.update({
    "axes.facecolor": "#1c1c3a", "figure.facecolor": "#16162a",
    "axes.edgecolor": "#3a3a5a", "axes.labelcolor": "#ccc",
    "xtick.color": "#8899aa", "ytick.color": "#8899aa",
    "text.color": "#e0e0e0", "legend.facecolor": "#1c1c3a",
    "legend.edgecolor": "#3a3a5a", "legend.fontsize": 9,
})


def fmt_money(v):
    if abs(v) >= 1e9: return f"${v/1e9:.2f}B"
    if abs(v) >= 1e6: return f"${v/1e6:.1f}M"
    if abs(v) >= 1e3: return f"${v/1e3:.0f}K"
    return f"${v:.0f}"


class InteractiveDashboard:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Sales Performance Dashboard — Interactive")
        self.root.geometry("1500x900")
        self.root.minsize(1200, 700)

        self.data_loaded = False
        self.df_sales = self.df_products = self.df_customers = self.df_stores = self.df_date = None
        self.current_page = None
        self.filtered_sales = None

        # filter states
        self.filters = {
            "year": "All",
            "category": "All",
            "region": "All",
            "segment": "All",
            "search": "",
        }

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # ---- SIDEBAR ----
        sidebar = ctk.CTkFrame(self.root, fg_color=COLORS["sidebar"], width=230, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nswe")
        sidebar.grid_propagate(False)

        logo = ctk.CTkFrame(sidebar, fg_color="transparent", height=70)
        logo.pack(fill="x", pady=(15, 5))
        ctk.CTkLabel(logo, text="📊  SALES DASH", font=("Segoe UI", 18, "bold"),
                      text_color=COLORS["accent"]).pack()
        ctk.CTkLabel(logo, text="Interactive Analytics", font=("Segoe UI", 9),
                      text_color=COLORS["text_muted"]).pack()

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=15, pady=5)

        # navigation
        self.nav_buttons = {}
        nav_items = [
            ("exec", "📈  Executive Summary"),
            ("product", "📦  Product Analysis"),
            ("region", "📍  Regional Analysis"),
            ("customer", "👥  Customer Analysis"),
        ]
        nav_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        nav_frame.pack(fill="x", pady=10)
        for key, label in nav_items:
            btn = ctk.CTkButton(nav_frame, text=label, anchor="w", height=40,
                                fg_color="transparent", text_color=COLORS["text"],
                                hover_color="#1a1a3a", font=("Segoe UI", 13),
                                command=lambda k=key: self.switch_page(k))
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn

        # ---- FILTERS SIDEBAR ----
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(sidebar, text="  F I L T E R S", font=("Segoe UI", 10, "bold"),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=15, pady=(5, 5))

        filter_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        filter_frame.pack(fill="x", padx=10, pady=5)

        # year filter
        ctk.CTkLabel(filter_frame, text="Year:", font=("Segoe UI", 10),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=5)
        self.year_var = ctk.StringVar(value="All")
        self.year_combo = ctk.CTkComboBox(filter_frame, values=["All"], variable=self.year_var,
                                           command=lambda e: self.apply_filters(),
                                           height=30, state="readonly")
        self.year_combo.pack(fill="x", padx=5, pady=(0, 8))

        # category filter
        ctk.CTkLabel(filter_frame, text="Category:", font=("Segoe UI", 10),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=5)
        self.cat_var = ctk.StringVar(value="All")
        self.cat_combo = ctk.CTkComboBox(filter_frame, values=["All"], variable=self.cat_var,
                                          command=lambda e: self.apply_filters(),
                                          height=30, state="readonly")
        self.cat_combo.pack(fill="x", padx=5, pady=(0, 8))

        # region filter
        ctk.CTkLabel(filter_frame, text="Region:", font=("Segoe UI", 10),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=5)
        self.region_var = ctk.StringVar(value="All")
        self.region_combo = ctk.CTkComboBox(filter_frame, values=["All"], variable=self.region_var,
                                            command=lambda e: self.apply_filters(),
                                            height=30, state="readonly")
        self.region_combo.pack(fill="x", padx=5, pady=(0, 8))

        # segment filter
        ctk.CTkLabel(filter_frame, text="Customer Segment:", font=("Segoe UI", 10),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=5)
        self.seg_var = ctk.StringVar(value="All")
        self.seg_combo = ctk.CTkComboBox(filter_frame, values=["All"], variable=self.seg_var,
                                          command=lambda e: self.apply_filters(),
                                          height=30, state="readonly")
        self.seg_combo.pack(fill="x", padx=5, pady=(0, 8))

        # search
        ctk.CTkLabel(filter_frame, text="Search Product:", font=("Segoe UI", 10),
                      text_color=COLORS["text_muted"], anchor="w").pack(fill="x", padx=5)
        self.search_entry = ctk.CTkEntry(filter_frame, placeholder_text="Type to search...", height=30)
        self.search_entry.pack(fill="x", padx=5, pady=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda e: self.apply_filters())

        # reset button
        ctk.CTkButton(filter_frame, text="↺  Reset Filters", height=32,
                       fg_color=COLORS["danger"], hover_color="#c0392b",
                       command=self.reset_filters, font=("Segoe UI", 11)).pack(fill="x", padx=5, pady=(5, 0))

        # status
        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=15, pady=(15, 5))
        self.status_indicator = ctk.CTkLabel(sidebar, text="●  Loading...",
                                              font=("Segoe UI", 10), text_color=COLORS["warning"])
        self.status_indicator.pack(side="bottom", pady=15)
        self.record_count = ctk.CTkLabel(sidebar, text="", font=("Segoe UI", 9),
                                          text_color=COLORS["text_muted"])
        self.record_count.pack(side="bottom")

        # ---- MAIN CONTENT ----
        self.content_container = ctk.CTkFrame(self.root, fg_color=COLORS["bg"], corner_radius=0)
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(0, weight=0)
        self.content_container.grid_rowconfigure(1, weight=1)

        # header
        header = ctk.CTkFrame(self.content_container, fg_color=COLORS["card"], height=56, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure((0, 1), weight=1)
        self.page_title = ctk.CTkLabel(header, text="Executive Summary",
                                        font=("Segoe UI", 16, "bold"), text_color=COLORS["text"])
        self.page_title.grid(row=0, column=0, padx=20, pady=15, sticky="w")
        self.time_label = ctk.CTkLabel(header, text=datetime.now().strftime("%B %d, %Y"),
                                        font=("Segoe UI", 11), text_color=COLORS["text_muted"])
        self.time_label.grid(row=0, column=1, padx=20, pady=15, sticky="e")

        # content
        self.content_frame = ctk.CTkFrame(self.content_container, fg_color=COLORS["bg"], corner_radius=0)
        self.content_frame.grid(row=1, column=0, sticky="nsew")
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        self.scroll_frame = ctk.CTkScrollableFrame(self.content_frame, fg_color=COLORS["bg"], corner_radius=0)
        self.scroll_frame.pack(fill="both", expand=True, padx=15, pady=15)
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        # active filter tags
        self.tag_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent", height=30)
        self.tag_frame.pack(fill="x", padx=15)
        self.tag_inner = ctk.CTkFrame(self.tag_frame, fg_color="transparent")
        self.tag_inner.pack(fill="x")

    def set_status(self, msg, status="warning"):
        colors = {"ok": COLORS["success"], "warning": COLORS["warning"], "error": COLORS["danger"]}
        self.status_indicator.configure(text=f"●  {msg}", text_color=colors.get(status, COLORS["warning"]))
        self.root.update_idletasks()

    def load_data(self):
        try:
            self.set_status("Loading...")
            files = {"fact_sales.csv": "df_sales", "dim_product.csv": "df_products",
                     "dim_customer.csv": "df_customers", "dim_store.csv": "df_stores",
                     "dim_date.csv": "df_date"}
            for fname, attr in files.items():
                path = DATA_DIR / fname
                if path.exists():
                    df = pd.read_csv(path)
                    df.columns = df.columns.str.lower()  # normalize to lowercase
                    setattr(self, attr, df)
            if self.df_sales is None:
                self.set_status("No data", "error")
                return
            for c in ["totalamount","profitamount","orderid","customerid","productid","storeid","quantity","orderdatekey"]:
                if c in self.df_sales.columns: self.df_sales[c] = pd.to_numeric(self.df_sales[c], errors="coerce")
            if "orderdate" in self.df_sales.columns:
                self.df_sales["orderdate"] = pd.to_datetime(self.df_sales["orderdate"], errors="coerce")
            if self.df_date is not None and "fulldate" in self.df_date.columns:
                self.df_date["fulldate"] = pd.to_datetime(self.df_date["fulldate"], errors="coerce")
            if self.df_stores is not None and "isactive" in self.df_stores.columns:
                self.df_stores["isactive"] = self.df_stores["isactive"].astype(bool)

            # populate filter dropdowns
            if self.df_date is not None and "year" in self.df_date.columns:
                years = sorted(self.df_date["year"].dropna().unique().astype(int))
                self.year_combo.configure(values=["All"] + [str(y) for y in years])
            if self.df_products is not None and "category" in self.df_products.columns:
                cats = sorted(self.df_products["category"].dropna().unique())
                self.cat_combo.configure(values=["All"] + list(cats))
            if self.df_stores is not None and "region" in self.df_stores.columns:
                regs = sorted(self.df_stores["region"].dropna().unique())
                self.region_combo.configure(values=["All"] + list(regs))
            if self.df_customers is not None and "customersegment" in self.df_customers.columns:
                segs = sorted(self.df_customers["customersegment"].dropna().unique())
                self.seg_combo.configure(values=["All"] + list(segs))

            self.data_loaded = True
            self.filtered_sales = self.df_sales.copy()
            self.set_status("Ready", "ok")
            self.switch_page("exec")
        except Exception as e:
            self.set_status(f"Error: {str(e)}", "error")

    def apply_filters(self, _=None):
        if not self.data_loaded:
            return
        df = self.df_sales.copy()
        active_filters = []

        # year
        y = self.year_var.get()
        if y != "All" and self.df_date is not None and "datekey" in df.columns and "year" in self.df_date.columns and "datekey" in self.df_date.columns:
            year_dates = self.df_date[self.df_date["year"] == int(y)]["datekey"].unique()
            df = df[df["datekey"].isin(year_dates)]
            active_filters.append(f"Year: {y}")

        # category
        c = self.cat_var.get()
        if c != "All" and self.df_products is not None and "productid" in df.columns:
            cat_ids = self.df_products[self.df_products["category"] == c]["productid"].unique()
            df = df[df["productid"].isin(cat_ids)]
            active_filters.append(f"Category: {c}")

        # region
        r = self.region_var.get()
        if r != "All" and self.df_stores is not None and "storeid" in df.columns:
            reg_ids = self.df_stores[self.df_stores["region"] == r]["storeid"].unique()
            df = df[df["storeid"].isin(reg_ids)]
            active_filters.append(f"Region: {r}")

        # segment
        s = self.seg_var.get()
        if s != "All" and self.df_customers is not None and "customerid" in df.columns:
            seg_ids = self.df_customers[self.df_customers["customersegment"] == s]["customerid"].unique()
            df = df[df["customerid"].isin(seg_ids)]
            active_filters.append(f"Segment: {s}")

        # search
        search = self.search_entry.get().strip().lower()
        if search and self.df_products is not None and "productid" in df.columns:
            prod_ids = self.df_products[self.df_products["productname"].str.lower().str.contains(search, na=False)]["productid"].unique()
            df = df[df["productid"].isin(prod_ids)]
            active_filters.append(f"Search: {search}")

        self.filtered_sales = df
        self.record_count.configure(text=f"{len(df):,} records")

        # update filter tags
        for w in self.tag_inner.winfo_children():
            w.destroy()
        for tag in active_filters:
            lbl = ctk.CTkLabel(self.tag_inner, text=f"  {tag}  ", fg_color=COLORS["accent"],
                                corner_radius=8, font=("Segoe UI", 9), text_color="white")
            lbl.pack(side="left", padx=3, pady=2)

        # re-render current page
        self.render_current_page()

    def reset_filters(self):
        self.year_var.set("All")
        self.cat_var.set("All")
        self.region_var.set("All")
        self.seg_var.set("All")
        self.search_entry.delete(0, "end")
        self.apply_filters()

    def switch_page(self, page):
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color="#1a1a3a" if k == page else "transparent",
                          text_color=COLORS["accent"] if k == page else COLORS["text"])
        pages = {"exec": "Executive Summary", "product": "Product Analysis",
                 "region": "Regional Analysis", "customer": "Customer Analysis"}
        self.page_title.configure(text=pages[page])
        self.current_page = page
        self.render_current_page()

    def render_current_page(self):
        for w in self.scroll_frame.winfo_children():
            w.destroy()
        if self.current_page == "exec":
            self.render_exec()
        elif self.current_page == "product":
            self.render_product()
        elif self.current_page == "region":
            self.render_region()
        elif self.current_page == "customer":
            self.render_customer()

    @property
    def _rev(self): return self.filtered_sales["totalamount"].sum() if self.filtered_sales is not None else 0
    @property
    def _prof(self): return self.filtered_sales["profitamount"].sum() if self.filtered_sales is not None else 0
    @property
    def _marg(self): return (self._prof / self._rev * 100) if self._rev else 0
    @property
    def _ord(self): return self.filtered_sales["orderid"].nunique() if self.filtered_sales is not None else 0

    def _kpi_row(self, parent, items):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=(0, 10))
        for i in range(len(items)):
            frame.grid_columnconfigure(i, weight=1)
        for i, (label, val, sub, color) in enumerate(items):
            card = ctk.CTkFrame(frame, fg_color=COLORS["card"], corner_radius=10,
                                border_width=1, border_color=COLORS["border"])
            card.grid(row=0, column=i, padx=4, pady=4, sticky="nsew")
            ctk.CTkLabel(card, text=val, font=("Segoe UI", 22, "bold"),
                          text_color=color).pack(pady=(10, 0))
            ctk.CTkLabel(card, text=label, font=("Segoe UI", 9),
                          text_color=COLORS["text_muted"]).pack()
            ctk.CTkLabel(card, text=sub, font=("Segoe UI", 9),
                          text_color=COLORS["success"] if "+" in sub else COLORS["text_muted"]).pack(pady=(0, 8))

    def _make_chart(self, parent, fig, row=0, col=0, rowspan=1, colspan=1):
        frame = ctk.CTkFrame(parent, fg_color=COLORS["card"], corner_radius=10,
                             border_width=1, border_color=COLORS["border"])
        frame.pack(fill="x", pady=5)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=5, pady=5)
        return canvas

    def _tree(self, parent, title, cols, data, widths=None):
        frame = ctk.CTkFrame(parent, fg_color=COLORS["card"], corner_radius=10,
                             border_width=1, border_color=COLORS["border"])
        frame.pack(fill="x", pady=5)
        ctk.CTkLabel(frame, text=f"  {title}", font=("Segoe UI", 13, "bold"),
                      text_color=COLORS["text"], anchor="w").pack(fill="x", padx=15, pady=(10, 5))
        tree = ttk.Treeview(frame, columns=cols, show="headings", height=8, style="Treeview")
        for ci, col in enumerate(cols):
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=widths[ci] if widths else 120)
        for row in data:
            tree.insert("", "end", values=row)
        tree.pack(fill="x", padx=10, pady=10)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=COLORS["card"], foreground=COLORS["text"],
                        fieldbackground=COLORS["card"], rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=COLORS["sidebar"], foreground=COLORS["accent"],
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2a2a5a")])
        return tree

    # ==================== PAGES ====================

    def render_exec(self):
        s = self.scroll_frame
        df = self.filtered_sales
        rev = self._rev; prof = self._prof; marg = self._marg; ordr = self._ord
        cust_count = df["customerid"].nunique() if df is not None else 0
        aov = rev / ordr if ordr else 0

        self._kpi_row(s, [
            ("Total Revenue", fmt_money(rev), "for selected period", COLORS["accent"]),
            ("Total Profit", fmt_money(prof), f"{marg:.1f}% margin", COLORS["success"]),
            ("Total Orders", f"{ordr:,}", f"transactions", COLORS["warning"]),
            ("Avg Order Value", f"${aov:.2f}", "per order", COLORS["accent"]),
            ("Total Customers", f"{cust_count:,}", "unique buyers", COLORS["success"]),
            ("Profit Margin", f"{marg:.1f}%", "overall", COLORS["warning"]),
        ])

        # monthly trend
        fig = Figure(figsize=(10, 3.5), dpi=100)
        ax = fig.add_subplot(111)
        if "orderdate" in df.columns:
            d = df.copy()
            d["month"] = d["orderdate"].dt.to_period("M").astype(str)
            tr = d.groupby("month").agg(Revenue=("totalamount","sum"), Profit=("profitamount","sum")).reset_index().sort_values("month")
            ax.fill_between(range(len(tr)), tr["Revenue"]/1e6, alpha=0.15, color=COLORS["accent"])
            ax.plot(range(len(tr)), tr["Revenue"]/1e6, "o-", color=COLORS["accent"], lw=2, ms=4, label="Revenue ($M)")
            ax.plot(range(len(tr)), tr["Profit"]/1e6, "s-", color=COLORS["success"], lw=2, ms=4, label="Profit ($M)")
            step = max(1, len(tr)//12)
            ax.set_xticks(range(0, len(tr), step))
            ax.set_xticklabels([tr["month"].iloc[i][:7] for i in range(0, len(tr), step)], fontsize=7, rotation=30)
            ax.set_ylabel("Amount ($M)", fontsize=9)
            ax.legend(fontsize=8, loc="upper left")
        ax.set_title("Monthly Revenue & Profit Trend", fontsize=12, fontweight="bold")
        self._make_chart(s, fig)

        # category + scatter
        charts = ctk.CTkFrame(s, fg_color="transparent")
        charts.pack(fill="x")
        charts.grid_columnconfigure((0, 1), weight=1)

        # pie
        fig1 = Figure(figsize=(4.5, 3.5), dpi=100)
        ax1 = fig1.add_subplot(111)
        if self.df_products is not None:
            m = df.merge(self.df_products[["productid","category"]], on="productid")
            cats = m.groupby("category")["totalamount"].sum().sort_values(ascending=False)
            colors = ["#4f8cff","#2ecc71","#f39c12","#e74c3c","#9b59b6","#1abc9c"]
            wedges, texts, autotexts = ax1.pie(cats.values, labels=None, autopct="%1.1f%%",
                colors=colors[:len(cats)], startangle=90, pctdistance=0.8,
                wedgeprops={"linewidth":2, "edgecolor":COLORS["card"]})
            for t in autotexts: t.set_fontsize(9)
            ax1.legend(wedges, [f"{n} ({fmt_money(v)})" for n,v in cats.items()],
                      loc="center left", bbox_to_anchor=(1, 0.5), fontsize=8)
        ax1.set_title("Revenue by Category", fontsize=12, fontweight="bold")
        fig1.tight_layout()
        c1 = FigureCanvasTkAgg(fig1, charts)
        c1.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=5)

        # scatter
        fig2 = Figure(figsize=(4.5, 3.5), dpi=100)
        ax2 = fig2.add_subplot(111)
        if self.df_products is not None and self.df_stores is not None:
            m = df.merge(self.df_products[["productid","category"]], on="productid")
            top = m.groupby("productid").agg(Rev=("totalamount","sum"), Qty=("quantity","sum")).reset_index()
            top = top[top["Rev"] > top["Rev"].quantile(0.1)]
            ax2.scatter(top["Qty"], top["Rev"]/1e3, alpha=0.4, s=15, c=COLORS["accent"])
            ax2.set_xlabel("Units Sold", fontsize=9)
            ax2.set_ylabel("Revenue ($K)", fontsize=9)
            z = np.polyfit(top["Qty"], top["Rev"]/1e3, 1)
            p = np.poly1d(z)
            xr = np.linspace(top["Qty"].min(), top["Qty"].max(), 100)
            ax2.plot(xr, p(xr), "--", color=COLORS["warning"], lw=1, alpha=0.6)
        ax2.set_title("Product Performance (Qty vs Revenue)", fontsize=12, fontweight="bold")
        fig2.tight_layout()
        c2 = FigureCanvasTkAgg(fig2, charts)
        c2.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=5)

    def render_product(self):
        s = self.scroll_frame
        df = self.filtered_sales
        if not self.data_loaded or self.df_products is None:
            ctk.CTkLabel(s, text="No data").pack(expand=True)
            return

        merged = df.merge(self.df_products, on="productid")

        # top 10
        fig = Figure(figsize=(7, 4), dpi=100)
        ax = fig.add_subplot(111)
        top = merged.groupby("productname")["totalamount"].sum().sort_values(ascending=False).head(10)
        bars = ax.barh(range(len(top)), top.values/1e3,
                       color=[plt.cm.Blues(0.3+0.7*i/len(top)) for i in range(len(top))])
        ax.set_yticks(range(len(top)))
        ax.set_yticklabels([(p[:22]+"..") if len(p)>22 else p for p in top.index], fontsize=8)
        ax.set_xlabel("Revenue ($K)")
        ax.set_title("Top 10 Products by Revenue", fontsize=12, fontweight="bold")
        ax.invert_yaxis()
        for i, v in enumerate(top.values):
            ax.text(v/1e3+0.5, i, fmt_money(v), va="center", fontsize=8, color=COLORS["text_muted"])
        fig.tight_layout()
        self._make_chart(s, fig)

        # category bar
        fig = Figure(figsize=(10, 3), dpi=100)
        ax = fig.add_subplot(111)
        cats = merged.groupby("category").agg(Revenue=("totalamount","sum"), Profit=("profitamount","sum"),
            Units=("quantity","sum"))
        x = range(len(cats)); w = 0.3
        ax.bar([i-w for i in x], cats["Revenue"]/1e6, w, label="Revenue (M)", color=COLORS["accent"])
        ax.bar([i for i in x], cats["Profit"]/1e6, w, label="Profit (M)", color=COLORS["success"])
        ax.bar([i+w for i in x], (cats["Profit"]/cats["Revenue"]*100)*0.01, w, label="Margin %", color=COLORS["warning"])
        ax.set_xticks(x); ax.set_xticklabels(cats.index, fontsize=9)
        ax.legend(fontsize=8)
        ax.set_title("Category Performance", fontsize=12, fontweight="bold")
        fig.tight_layout()
        self._make_chart(s, fig)

        # table
        data = merged.groupby(["productname","category"]).agg(
            Revenue=("totalamount","sum"), Profit=("profitamount","sum"),
            Units=("quantity","sum")).reset_index()
        data["Margin"] = (data["Profit"]/data["Revenue"]*100).round(1)
        data = data.sort_values("Revenue", ascending=False).head(15)
        self._tree(s, "Top Selling Products",
                  ["Product", "Category", "Revenue", "Profit", "Units", "Margin %"],
                  [[r["productname"][:35], r["category"], fmt_money(r["Revenue"]),
                    fmt_money(r["Profit"]), int(r["Units"]), f"{r['Margin']:.1f}%"]
                   for _, r in data.iterrows()],
                  widths=[250, 120, 100, 100, 80, 80])

    def render_region(self):
        s = self.scroll_frame
        df = self.filtered_sales
        if not self.data_loaded or self.df_stores is None:
            ctk.CTkLabel(s, text="No data").pack(expand=True)
            return

        merged = df.merge(self.df_stores, on="storeid")
        regions = merged.groupby("region").agg(Revenue=("totalamount","sum"), Profit=("profitamount","sum"),
            Orders=("orderid","nunique"), Customers=("customerid","nunique")).reset_index()

        fig = Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        colors = [plt.cm.Blues(0.3+0.7*i/len(regions)) for i in range(len(regions))]
        bars = ax.barh(range(len(regions)), regions["Revenue"]/1e6, color=colors)
        ax.set_yticks(range(len(regions)))
        ax.set_yticklabels(regions["region"], fontsize=10, fontweight="bold")
        ax.set_xlabel("Revenue ($M)")
        ax.set_title("Revenue by Region", fontsize=12, fontweight="bold")
        ax.invert_yaxis()
        for i, (_, r) in enumerate(regions.iterrows()):
            ax.text(r["Revenue"]/1e6+0.3, i, f"{fmt_money(r['Revenue'])}  |  {r['Customers']:,} customers",
                   va="center", fontsize=8, color=COLORS["text_muted"])
        fig.tight_layout()
        self._make_chart(s, fig)

        cols = ["Region", "Revenue", "Profit", "Orders", "Customers", "Margin"]
        data = [[r["region"], fmt_money(r["Revenue"]), fmt_money(r["Profit"]),
                f"{r['Orders']:,}", f"{r['Customers']:,}",
                f"{r['Profit']/r['Revenue']*100:.1f}%"] for _, r in regions.iterrows()]
        self._tree(s, "Regional Performance Detail", cols, data)

    def render_customer(self):
        s = self.scroll_frame
        df = self.filtered_sales
        if not self.data_loaded or self.df_customers is None:
            ctk.CTkLabel(s, text="No data").pack(expand=True)
            return

        merged = df.merge(self.df_customers, on="customerid")

        charts = ctk.CTkFrame(s, fg_color="transparent")
        charts.pack(fill="x")
        charts.grid_columnconfigure((0, 1), weight=1)

        # pie
        fig1 = Figure(figsize=(4.5, 3.5), dpi=100)
        ax1 = fig1.add_subplot(111)
        if "customersegment" in merged.columns:
            seg = merged.drop_duplicates("customerid")["customersegment"].value_counts()
            colors = ["#4f8cff","#2ecc71","#f39c12","#e74c3c"]
            wedges, texts, autotexts = ax1.pie(seg.values, labels=None, autopct="%1.1f%%",
                colors=colors[:len(seg)], startangle=90, wedgeprops={"linewidth":2,"edgecolor":COLORS["card"]})
            for t in autotexts: t.set_fontsize(9)
            ax1.legend(wedges, list(seg.index), loc="center left", bbox_to_anchor=(1,0.5), fontsize=9)
        ax1.set_title("Customer Segments", fontsize=12, fontweight="bold")
        fig1.tight_layout()
        c1 = FigureCanvasTkAgg(fig1, charts)
        c1.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=5)

        # states
        fig2 = Figure(figsize=(4.5, 3.5), dpi=100)
        ax2 = fig2.add_subplot(111)
        if "state" in merged.columns:
            states = merged.drop_duplicates("customerid")["state"].value_counts().head(10)
            ax2.bar(range(len(states)), states.values, color=COLORS["accent"])
            ax2.set_xticks(range(len(states)))
            ax2.set_xticklabels(states.index, fontsize=8, rotation=30)
            ax2.set_title("Top 10 States by Customers", fontsize=12, fontweight="bold")
        fig2.tight_layout()
        c2 = FigureCanvasTkAgg(fig2, charts)
        c2.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=5)

        # top customers table
        cust = merged.groupby("customerid").agg(Revenue=("totalamount","sum"),
            Orders=("orderid","nunique"), AvgOrder=("totalamount","mean")).reset_index()
        cust = cust.sort_values("Revenue", ascending=False).head(10)
        names = self.df_customers.set_index("customerid")
        data = []
        for _, r in cust.iterrows():
            name = f"{names.loc[r['customerid'],'firstname']} {names.loc[r['customerid'],'lastname']}" if r['customerid'] in names.index else f"#{r['customerid']}"
            data.append([name, fmt_money(r["Revenue"]), int(r["Orders"]), f"${r['AvgOrder']:.2f}"])
        self._tree(s, "Top Customers by Revenue", ["Name", "Revenue", "Orders", "Avg Order"], data,
                  widths=[250, 100, 80, 100])

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = InteractiveDashboard()
    app.run()
