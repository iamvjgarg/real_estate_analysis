import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv('data.csv')

# Data Cleaning
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
print(df.columns.tolist())
df = df.drop_duplicates()

# Numerical Data Cleaning
df["price"] = df["price"].astype(str).str.replace(",", "").astype(float)
df["area"] = df["area"].astype(str).str.replace(",", "").astype(int)
df["rate_per_sqft"] = df["rate_per_sqft"].astype(str).str.replace(",", "").astype(int)
print(df['rate_per_sqft'])

# Categorlical Columns Cleaning
df['Status'] = df['status'].str.strip().str.lower()
df['rera_approval'] = df['rera_approval'].str.strip().str.lower().map({'approved by rera': True, 'not approved by rera': False})
df['flat_type'] = df['flat_type'].str.strip().str.lower()

df = df.drop_duplicates()
print (df)

# 1. Most Expensive Property in the dataset
most_expensive_property = df.loc[df['price'].idxmax()]
print (most_expensive_property)

# 2. Locality with the highest average price.
locality_highest_avg_price = df.groupby('locality')['price'].mean().idxmax()
print (locality_highest_avg_price)

# 3.Locality with highest rate per sqft.
locality_highest_rate_per_sqft = df.groupby('locality')['rate_per_sqft'].mean().idxmax()
print (locality_highest_rate_per_sqft)

# 4. Do Ready to Move-in Properties cost more than Under Construction Properties?
ready_to_move_avg_price = df[df['status'] == 'ready to move']['price'].mean()
under_construction_avg_price = df[df['status'] == 'under construction']['price'].mean()
if ready_to_move_avg_price > under_construction_avg_price:
    print("Ready to Move-in Properties cost more than Under Construction Properties.")
else:
    print("Under Construction Properties cost more than Ready to Move-in Properties.")

# 5.Do RERA-approved properties command a price premium?
rera_approved_avg_price = df[df['rera_approval'] == True]['price'].mean()
rera_not_approved_avg_price = df[df['rera_approval'] == False]['price'].mean()
if rera_approved_avg_price > rera_not_approved_avg_price:
    print("RERA-approved properties command a price premium.")
else:
    print("RERA-approved properties do not command a price premium.")

# 6.How does area (sqft) impact property price?
sns.scatterplot(data=df, x='area', y='price')
plt.show()

# 7. Which BHK configuration is the most expensive on average based on per sqft rate?
bhk_avg_price = df.groupby('bhk_count')['rate_per_sqft'].mean().idxmax()
print (bhk_avg_price)

# 8.Which property type (Apartment, Floor, Plot) is the costliest?
property_type_avg_price = df.groupby('property_type')['rate_per_sqft'].mean().idxmax()
print (property_type_avg_price)

# 9.Do certain builders or companies consistently price higher?
print(df.groupby('company_name')['rate_per_sqft'].mean().sort_values(ascending=False).head(10))

# 10.Are larger homes always more expensive per square foot?
sns.scatterplot(data=df, x='area', y='rate_per_sqft')
plt.show()