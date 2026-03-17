import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# -----------------------------
# 1. DATA GENERATION (50+ students)
# -----------------------------
np.random.seed(42)

n = 60

df = pd.DataFrame({
    "Student": [f"S{i}" for i in range(1, n+1)],
    "Math": np.random.randint(35, 100, n),
    "Science": np.random.randint(35, 100, n),
    "English": np.random.randint(35, 100, n),
    "Attendance": np.random.randint(50, 100, n)
})

# -----------------------------
# 2. FEATURE ENGINEERING
# -----------------------------
df["Average"] = df[["Math","Science","English"]].mean(axis=1)
df["Consistency"] = df[["Math","Science","English"]].std(axis=1)
df["Strongest"] = df[["Math","Science","English"]].idxmax(axis=1)
df["Weakest"] = df[["Math","Science","English"]].idxmin(axis=1)

# -----------------------------
# 3. CLASSIFICATION
# -----------------------------
def classify(row):
    if row["Average"] > 80 and row["Consistency"] < 10:
        return "Top Consistent"
    elif row["Average"] > 75:
        return "High Performer"
    elif row["Average"] < 60:
        return "At Risk"
    else:
        return "Average"

df["Category"] = df.apply(classify, axis=1)

# -----------------------------
# 4. ANALYSIS
# -----------------------------
print("\n📊 Category Distribution:")
print(df["Category"].value_counts())

print("\n📉 Average Score by Category:")
print(df.groupby("Category")["Average"].mean())

print("\n⚠️ At Risk Students:")
print(df[df["Category"] == "At Risk"][["Student","Average"]])

# -----------------------------
# 5. VISUALIZATION
# -----------------------------
df["Category"].value_counts().plot(kind="bar", title="Student Categories")
plt.show()

# -----------------------------
# 6. SAVE DATA
# -----------------------------
df.to_csv("student_analysis.csv", index=False)

# -----------------------------
# 7. FINAL OUTPUT
# -----------------------------
print("\n✅ Dataset Ready (student_analysis.csv saved)")
df.head()
