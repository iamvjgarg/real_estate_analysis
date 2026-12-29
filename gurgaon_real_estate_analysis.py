"""Gurgaon real estate analysis: cleans data.csv, answers 10 questions, saves charts to images/."""
import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from matplotlib.ticker import FuncFormatter

CRORE = 10_000_000      # 1 crore = 10 million rupees
MIN_LISTINGS = 30       # ignore groups smaller than this when ranking
BLUE = "#257de0"

os.makedirs("images", exist_ok=True)
sns.set_theme(style="white")

# ---------------- Data Cleaning ----------------
df = pd.read_csv("data.csv")
raw_rows = len(df)
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Numbers: remove commas, convert, and round tiny decimal errors
for col in ["price", "area", "rate_per_sqft"]:
    df[col] = df[col].astype(str).str.replace(",", "").astype(float).round()

# Text: remove extra spaces
for col in ["status", "rera_approval", "property_type", "locality", "society", "company_name"]:
    df[col] = df[col].str.replace(r"\s+", " ", regex=True).str.strip()
df["status"] = df["status"].str.lower()
df["rera_approved"] = df["rera_approval"].str.lower().map(
    {"approved by rera": True, "not approved by rera": False})

# The flat_type column marks many flats and floors as "Plot", so the category
# is taken from the start of property_type, e.g. "3 BHK Apartment in ..."
df["category"] = (df["property_type"]
                  .str.replace(r"^\d+ (?:BHK|RK) ", "", regex=True)
                  .str.split(" in ").str[0]
                  .replace("Studio Apartment", "Apartment"))

# For plots, bhk_count holds a number picked up from the project name
df["bhk_count"] = df["bhk_count"].where(df["category"] != "Residential Plot")

# Merge different spellings of the same company
df["company_name"] = df["company_name"].replace({
    "Dlf": "DLF", "Cameliaas": "DLF", "Camelliaass": "DLF",
    "Magnoliaaa": "DLF", "Magnoliaass": "DLF",
    "M3m": "M3M", "m3m": "M3M", "TATA": "Tata", "B": "B Kumar"})

# The same property is often listed by several agents (builder_name), so ignore
# that column when removing duplicates. flat_type is ignored as it is unreliable.
df = df.drop_duplicates(subset=[c for c in df.columns if c not in ("builder_name", "flat_type")])

homes = df[df["category"] != "Residential Plot"]
plots = df[df["category"] == "Residential Plot"]
print(f"Rows: {raw_rows:,} raw -> {len(df):,} unique ({len(homes):,} homes, {len(plots):,} plots)")


def median_by(data, group, value):
    """Median and listing count per group, highest first, without tiny groups."""
    result = data.groupby(group)[value].agg(["median", "count"])
    return result[result["count"] >= MIN_LISTINGS].sort_values("median", ascending=False)


def bar_chart(table, title, xlabel, filename, label_format):
    """Horizontal bar chart with a value label on every bar."""
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(table) + 1.6))
    bars = ax.barh(table.index.astype(str), table["median"], color=BLUE, height=0.65)
    ax.bar_label(bars, labels=[label_format.format(v) for v in table["median"]], padding=4)
    ax.invert_yaxis()
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_xticks([])
    ax.margins(x=0.12)
    sns.despine(left=True, bottom=True)
    fig.savefig(f"images/{filename}", dpi=150, bbox_inches="tight")
    plt.close(fig)


def scatter_chart(y, title, ylabel, filename, y_format):
    """Area against y for homes, on log scales so that outliers do not squash the chart."""
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.scatter(homes["area"], y, s=10, alpha=0.25, color=BLUE, linewidths=0)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(y_format))
    ax.grid(color="#e6e6e6", linewidth=0.7)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel("Area (sqft, log scale)")
    ax.set_ylabel(ylabel)
    sns.despine()
    fig.savefig(f"images/{filename}", dpi=150, bbox_inches="tight")
    plt.close(fig)


# ---------------- Analysis ----------------
print("\n1. Most expensive property")
top = df.loc[df["price"].idxmax()]
print(f"{top['property_type']}, {top['locality']}: Rs {top['price'] / CRORE:.2f} crore, {top['area']:,.0f} sqft")

print("\n2. Localities with the highest median home price (Rs crore)")
locality_price = median_by(homes.assign(price_cr=homes["price"] / CRORE), "locality", "price_cr").head(10)
print(locality_price.round(2))
bar_chart(locality_price, "Most expensive localities for homes", "Median price (Rs crore)",
          "locality_price.png", "{:.1f}")

print("\n3. Localities with the highest median home rate (Rs per sqft)")
print(median_by(homes, "locality", "rate_per_sqft").head(10))

print("\n4. Ready to move vs under construction (homes, median)")
print(homes.groupby("status")[["price", "rate_per_sqft", "area"]].median()
      .assign(listings=homes["status"].value_counts()))

print("\n5. RERA approved vs not approved (homes, median)")
print(homes.groupby("rera_approved")[["price", "rate_per_sqft", "area"]].median()
      .assign(listings=homes["rera_approved"].value_counts()))

print("\n6. Area vs price (homes)")
print(f"Spearman correlation: {homes['area'].corr(homes['price'], method='spearman'):.2f}")
scatter_chart(homes["price"] / CRORE, "Larger homes cost more in total", "Price (Rs crore, log scale)",
              "area_vs_price.png", lambda v, _: f"{v:g}")

print("\n7. Median rate by BHK (Rs per sqft)")
bhk_rate = median_by(homes.dropna(subset=["bhk_count"]).astype({"bhk_count": int}), "bhk_count", "rate_per_sqft")
print(bhk_rate)
bhk_chart = bhk_rate.sort_index()
bhk_chart.index = [f"{b} BHK" for b in bhk_chart.index]
bar_chart(bhk_chart, "Rate per sqft by BHK", "Median rate (Rs per sqft)", "bhk_rate.png", "{:,.0f}")

print("\n8. Median rate by property category (Rs per sqft)")
category_rate = median_by(df, "category", "rate_per_sqft")
print(category_rate)
bar_chart(category_rate, "Rate per sqft by property category", "Median rate (Rs per sqft)",
          "category_rate.png", "{:,.0f}")

print("\n9. Companies with the highest median home rate (Rs per sqft)")
# These labels are placeholders in the data, not companies
named = homes[~homes["company_name"].isin(["Outside", "Reputed", "LUXURY"])]
print(median_by(named, "company_name", "rate_per_sqft").head(10))

print("\n10. Area vs rate per sqft (homes)")
print(f"Spearman correlation: {homes['area'].corr(homes['rate_per_sqft'], method='spearman'):.2f}")
scatter_chart(homes["rate_per_sqft"], "Larger homes tend to have a higher rate, but only moderately",
              "Rate (Rs per sqft, log scale)", "area_vs_rate.png", lambda v, _: f"{v:,.0f}")

print("\nCharts saved in the images folder.")
