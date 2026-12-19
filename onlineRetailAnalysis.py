#importing libraries
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

#reading the data
df = pd.read_excel("/run/media/muhammad-alaa/projects/0nlineRetailAnalysis/data/online_retail.xlsx")

#Make sure the data types are correct
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["StockCode"] = df["StockCode"].astype(str)

#shape and head of the data
print(df.shape)
print(df.head())

#checking for missing values and duplicates
print(df.columns.tolist()) 
print(df.isna().sum())
print(df["InvoiceDate"].min(), df["InvoiceDate"].max()) #printing the date range of the data
print(df["InvoiceNo"].nunique(), df["StockCode"].nunique()) #printing the number of unique values in each column
print("duplicates:", df.duplicated().sum())# printing the number of duplicate rows in the data


df["is_cancel"] = df["InvoiceNo"].astype(str).str.startswith("C") #cancelled invoices start with C, so we can create a new column to identify them
print("cancel rows:", df["is_cancel"].sum()) #counting the number of cancelled rows
print("cancel invoices:", df.loc[df["is_cancel"], "InvoiceNo"].nunique()) #printing the number of unique cancelled invoices

#checking for negative quantities and zero or negative prices
print("negative qty:", (df["Quantity"] < 0).sum())
print("negative qty not cancel:", ((df["Quantity"] < 0) & (~df["is_cancel"])).sum())

print("price <= 0:", (df["UnitPrice"] <= 0).sum())
#checking for non-product stock codes POST FOR POSTAGE, D FOR DISCOUNT, M FOR MANUAL, DOT FOR DOTCOM, BANK CHARGES, AMAZONFEE, S FOR SAMPLE, PADS FOR PADS, CRUK FOR CANCER RESEARCH UK, C2 FOR CARRIAGE 2, B FOR BALANCE ADJUSTMENT
codes_nonproduct = ["POST","D","M","DOT","BANK CHARGES","AMAZONFEE","S","PADS","CRUK","C2","B"]

#removing duplicates, non-product stock codes and zero or negative prices
c = df.drop_duplicates()
print("After duplicates removal:", len(c))
#Filtering out non-product stock codes
c = c[~c["StockCode"].astype(str).str.upper().isin(codes_nonproduct)] #stock codes are case insensitive, so we convert them to upper case before filtering
print("Stock Codes after filtering:", len(c))

c = c[c["UnitPrice"] > 0]  # filtering out zero or negative prices
print("Unit Price after zero:", len(c))

c["Revenue"] = c["Quantity"] * c["UnitPrice"]   #calculating revenue for each row 
print("Total Revenue:", round(c["Revenue"].sum(), 2)) #total revenue from all sales
c["is_cancel"] = c["InvoiceNo"].astype(str).str.startswith("C") 

completed = c[~c["is_cancel"]] # Completed sales are those that are not cancelled, so we select all rows where is_cancel is False
#~ is the negation operator, so this line selects all rows where is_cancel is False 
cancelled = c[c["is_cancel"]] #cancelled sales are those that are cancelled, so we select all rows where is_cancel is True

print("Completed Sales:", round(completed["Revenue"].sum(), 2)) # printing the total revenue from completed sales
print("Cancelled Value:", round(cancelled["Revenue"].sum(), 2)) # printing the total revenue from cancelled sales
print("Cancelled Invoices:", cancelled["InvoiceNo"].nunique(), "of", c["InvoiceNo"].nunique()) # printing the number of unique cancelled invoices

print("Percentage by Value %:", round(-cancelled["Revenue"].sum() / completed["Revenue"].sum() * 100, 2)) #printing the percentage of cancelled value as a percentage of completed sales value
print("Percentage by Invoices %:", round(cancelled["InvoiceNo"].nunique() / c["InvoiceNo"].nunique() * 100, 2))#printing the percentage of cancelled invoices as a percentage of total invoices

print(cancelled.nsmallest(5, "Revenue")[["InvoiceNo","StockCode","Quantity","Revenue","InvoiceDate"]]) # printing the 5 smallest cancelled sales by revenue
big = ["C581484","C541433"] #these are the two invoices with the largest cancelled value, so we can exclude them from the analysis to see how much they contribute to the overall cancelled value
rest = cancelled[~cancelled["InvoiceNo"].isin(big)] # rest is the cancelled sales excluding the two largest cancelled invoices

##Calculating the contribution of the two largest cancelled invoices to the overall cancelled value
print("their contribution to cancelled value %:", round(-cancelled[cancelled["InvoiceNo"].isin(big)]["Revenue"].sum() / -cancelled["Revenue"].sum() * 100, 1)) 
#Calculating the contribution of the two largest cancelled invoices to the overall completed sales value
print("Percentage without their contribution %:", round(-rest["Revenue"].sum() / completed["Revenue"].sum() * 100, 2))

 
p = pd.DataFrame({
 "sales": completed.groupby("StockCode")["Revenue"].sum(),
 "cancelled": cancelled.groupby("StockCode")["Revenue"].sum().abs(),
 "cancel_invoices": cancelled.groupby("StockCode")["InvoiceNo"].nunique(),
}).dropna() # p is a dataframe that contains the total sales, total cancelled value and number of cancelled invoices for each product (StockCode).
# We dropna() to remove any products that have no completed sales or no cancelled sales.

p = p[(p["sales"] >= 5000) & (p["cancel_invoices"] >= 15)] #p is filtered to include only products that have at least 5000 in sales and at least 15 cancelled invoices.
#This is to focus on products that have a significant amount of sales and cancellations.
p["rate"] = p["cancelled"] / p["sales"] * 100 # p is updated to include a new column "rate" that calculates the percentage of cancelled value as a percentage of completed sales value for each product.

biggest = cancelled.groupby(["StockCode","InvoiceNo"])["Revenue"].sum().abs().groupby(level=0).max() # grouping the cancelled sales by product and invoice, summing the revenue for each group,
#taking the absolute value, and then grouping by product again to find the maximum cancelled value for each product. This gives us the largest cancelled invoice for each product.
p["rate_ex"] = (p["cancelled"] - biggest.reindex(p.index)) / p["sales"] * 100 # p is updated to include a new column "rate_ex" that calculates the percentage of cancelled value as a percentage of completed sales value for each product, excluding the largest cancelled invoice for each product.

print(len(p))
print(p.sort_values("rate_ex", ascending=False).head(8).round(2))

cc = pd.DataFrame({
 "sales": completed.groupby("Country")["Revenue"].sum(),
 "cancelled": cancelled.groupby("Country")["Revenue"].sum().abs(),
 "inv": completed.groupby("Country")["InvoiceNo"].nunique(),
 "cinv": cancelled.groupby("Country")["InvoiceNo"].nunique(),
}).dropna() # cc is a dataframe that contains the total sales, total cancelled value, number of completed invoices and number of cancelled invoices for each country.

cc = cc[cc["inv"] >= 30]
cc["inv_rate"] = cc["cinv"] / (cc["inv"] + cc["cinv"]) * 100
print(cc.sort_values("inv_rate", ascending=False).head(8).round(1))
#############################################################

completed["Month"] = completed["InvoiceDate"].dt.to_period("M").astype(str)
monthly = completed.groupby("Month")["Revenue"].sum()
monthly = monthly[monthly.index < "2011-12"]
#plotting the monthly revenue from completed sales
plt.figure(figsize=(10, 5))
plt.bar(monthly.index, monthly.values)
plt.title("Monthly revenue from completed sales, Dec 2010 - Nov 2011")
plt.ylabel("Revenue (GBP)")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("chart_monthly_revenue.png", dpi=150)
print(monthly.round(0))
###############################################
#plotting the products with the highest recurring cancellations and the countries with the highest invoice cancellation rates
top = p.sort_values("rate_ex", ascending=False).head(8)[::-1]
cc2 = cc.sort_values("inv_rate", ascending=False).head(8)[::-1]

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

ax = axes[0]
y = np.arange(len(top))
ax.barh(y, top["rate"], color="#f0b27a", label="including biggest cancellation")
ax.barh(y, top["rate_ex"], color="#a04000", label="excluding it")
ax.set_yticks(y); ax.set_yticklabels(top.index)
ax.set_title("Products with recurring cancellations (% of sales value)")
ax.set_xlabel("Cancelled value as % of sales")
ax.legend()

ax = axes[1]
ax.barh(np.arange(len(cc2)), cc2["inv_rate"], color="#a04000")
ax.set_yticks(np.arange(len(cc2))); ax.set_yticklabels(cc2.index)
ax.axvline(cc.loc["United Kingdom", "inv_rate"], linestyle="--", color="grey")
ax.set_title("Invoices cancelled, by country")
ax.set_xlabel("% of the country's invoices that are cancellations")

plt.tight_layout()
plt.savefig("chart_cancellations.png", dpi=150)
print("saved")



top = p.sort_values("rate_ex", ascending=False).head(8)[::-1]
cc2 = cc.sort_values("inv_rate", ascending=False).head(8)[::-1]

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

ax = axes[0]
y = np.arange(len(top))
ax.barh(y + 0.2, top["rate"], height=0.4, color="#f0b27a", label="including biggest cancellation")
ax.barh(y - 0.2, top["rate_ex"], height=0.4, color="#a04000", label="excluding it")
for i, (a, b) in enumerate(zip(top["rate"], top["rate_ex"])):
    ax.text(a + 0.2, i + 0.2, f"{a:.1f}%", va="center", fontsize=8)
    ax.text(b + 0.2, i - 0.2, f"{b:.1f}%", va="center", fontsize=8)
ax.set_yticks(y); ax.set_yticklabels(top.index)
ax.set_xlim(0, top["rate"].max() * 1.18)
ax.set_title("Products with recurring cancellations (% of sales value)")
ax.set_xlabel("Cancelled value as % of sales")
ax.legend()
ax = axes[1]
ax.barh(np.arange(len(cc2)), cc2["inv_rate"], color="#a04000")
for i, v in enumerate(cc2["inv_rate"]):
    ax.text(v + 0.4, i, f"{v:.1f}%", va="center", fontsize=8)
ax.set_yticks(np.arange(len(cc2))); ax.set_yticklabels(cc2.index)
ax.set_xlim(0, cc2["inv_rate"].max() * 1.15)
ax.axvline(cc.loc["United Kingdom", "inv_rate"], linestyle="--", color="grey", label="UK baseline")
ax.set_title("Invoices cancelled, by country")
ax.set_xlabel("% of the country's invoices that are cancellations")
ax.legend()

plt.tight_layout()
plt.savefig("chart_cancellations.png", dpi=150)
print("saved")