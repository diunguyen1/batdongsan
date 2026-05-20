---
name: data-analysis
description: >
  Analyze data files (CSV, Excel, JSON), generate insights, create visualizations,
  and produce summary reports. Use this skill when user uploads or references data files
  and asks to: analyze, summarize, visualize, find patterns, compare, or generate
  reports from data. Also trigger for: "what does this data show?", "chart this",
  "find trends in", "summarize the numbers". Output includes stats, charts, and
  written insights.
---

# Data Analysis

Phân tích data files, generate insights, tạo visualizations.

## Khi nào dùng

- User upload CSV/Excel/JSON và hỏi về data
- "Analyze this dataset"
- "Find patterns / trends / outliers"
- "Visualize this data"
- "Summary report từ data này"

## Khi KHÔNG dùng

- Data engineering / ETL pipeline (đây là analysis, không phải engineering)
- Machine learning modeling (dùng ai-engineer skill)
- Real-time streaming data

---

## Quy trình chuẩn

```
1. Load & Inspect → 2. Clean → 3. Analyze → 4. Visualize → 5. Report
```

---

## 1. Load & Inspect

```python
import pandas as pd
import numpy as np

# Load
df = pd.read_csv("data.csv", encoding="utf-8")
# df = pd.read_excel("data.xlsx", sheet_name=0)
# df = pd.read_json("data.json")

# Always inspect first
print(f"Shape: {df.shape}")
print(f"\nDtypes:\n{df.dtypes}")
print(f"\nFirst 5 rows:\n{df.head()}")
print(f"\nMissing values:\n{df.isnull().sum()}")
print(f"\nBasic stats:\n{df.describe()}")

# Check duplicates
print(f"\nDuplicate rows: {df.duplicated().sum()}")
```

---

## 2. Clean

```python
# Xóa duplicates
df = df.drop_duplicates()

# Handle missing values
df["column"].fillna(df["column"].median(), inplace=True)  # numeric
df["category"].fillna("Unknown", inplace=True)             # categorical
df.dropna(subset=["critical_column"], inplace=True)        # drop rows thiếu field quan trọng

# Fix data types
df["date"] = pd.to_datetime(df["date"])
df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")

# Standardize strings
df["name"] = df["name"].str.strip().str.title()

# Remove outliers (IQR method)
Q1 = df["value"].quantile(0.25)
Q3 = df["value"].quantile(0.75)
IQR = Q3 - Q1
df_clean = df[~((df["value"] < (Q1 - 1.5 * IQR)) | (df["value"] > (Q3 + 1.5 * IQR)))]
```

---

## 3. Analyze

```python
# Descriptive stats
summary = {
    "count": df["value"].count(),
    "mean": df["value"].mean(),
    "median": df["value"].median(),
    "std": df["value"].std(),
    "min": df["value"].min(),
    "max": df["value"].max(),
    "q25": df["value"].quantile(0.25),
    "q75": df["value"].quantile(0.75),
}

# Group analysis
by_category = df.groupby("category").agg({
    "revenue": ["sum", "mean", "count"],
    "cost": "sum"
}).round(2)

# Trend over time
df["month"] = df["date"].dt.to_period("M")
monthly = df.groupby("month")["revenue"].sum()

# Correlation
correlation_matrix = df.select_dtypes(include=[np.number]).corr()

# Top N
top_products = df.groupby("product")["revenue"].sum().nlargest(10)
```

---

## 4. Visualize

```python
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Data Analysis Dashboard", fontsize=16, fontweight="bold")

# 1. Bar chart — top categories
top_10 = by_category["revenue"]["sum"].nlargest(10)
top_10.plot(kind="bar", ax=axes[0, 0], color="steelblue")
axes[0, 0].set_title("Top 10 Categories by Revenue")
axes[0, 0].set_xlabel("")
axes[0, 0].tick_params(axis="x", rotation=45)

# 2. Line chart — trend
monthly.plot(ax=axes[0, 1], color="green", marker="o")
axes[0, 1].set_title("Monthly Revenue Trend")
axes[0, 1].set_xlabel("Month")

# 3. Distribution — histogram
axes[1, 0].hist(df["value"].dropna(), bins=30, color="orange", edgecolor="white")
axes[1, 0].set_title("Value Distribution")
axes[1, 0].set_xlabel("Value")

# 4. Scatter — correlation
axes[1, 1].scatter(df["x"], df["y"], alpha=0.5, color="purple")
axes[1, 1].set_title("X vs Y Correlation")

plt.tight_layout()
plt.savefig("/mnt/user-data/outputs/analysis_charts.png", dpi=150, bbox_inches="tight")
plt.close()
```

---

## 5. Report Format

```markdown
## Báo cáo Phân tích Dữ liệu

### Tóm tắt điều hành
[2-3 câu: dataset là gì, khoảng thời gian, key finding quan trọng nhất]

### Số liệu chính
| Chỉ số | Giá trị |
|--------|---------|
| Tổng records | X |
| Khoảng thời gian | DD/MM/YYYY – DD/MM/YYYY |
| Tổng doanh thu | X |
| Trung bình / tháng | X |

### Key Findings
1. **Finding 1:** [Mô tả + số liệu cụ thể]
2. **Finding 2:** [Mô tả + số liệu cụ thể]
3. **Finding 3:** [Mô tả + số liệu cụ thể]

### Xu hướng đáng chú ý
[Mô tả trends, patterns, anomalies]

### Đề xuất
[Action items dựa trên insights]
```

---

## Tips

- Luôn inspect data trước khi assume structure
- Check encoding (utf-8, utf-8-sig, latin1) nếu có lỗi đọc file
- Report numbers bằng format dễ đọc: `f"{value:,.0f}"` cho integers
- Save charts ra `/mnt/user-data/outputs/` để user download được
- Với tiếng Việt: set `plt.rcParams["font.family"] = "DejaVu Sans"`
