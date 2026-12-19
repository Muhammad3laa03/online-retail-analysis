# Online Retail: where the cancellations actually come from

A short analysis of a UK online gift retailer's invoices from December 2010 to December 2011. The question: how much revenue is cancelled, which products and countries drive it, and what should the business look at first?

## Data

- Source: UCI Machine Learning Repository, "Online Retail" (dataset 352)
- Link: https://archive.ics.uci.edu/dataset/352/online+retail
- Licence: CC BY 4.0
- Citation: Daqing Chen (2015), Online Retail, UCI Machine Learning Repository, https://doi.org/10.24432/C5BW33
- Downloaded: 19 December 2026
- 541,909 invoice lines, 8 columns, 1 Dec 2010 to 9 Dec 2011

The raw file is not included in this repository. Download it from the link above, unzip it, and place the spreadsheet in `data/` as `online_retail.xlsx`.

## How to run

```
pip install pandas openpyxl matplotlib
python onlineRetailAnalysis.py
```

## Cleaning rules

Each rule and the rows it removed:

- Duplicate rows: 5,268
- Non-product stock codes (POST, DOT, M, BANK CHARGES, AMAZONFEE, S, PADS, CRUK, C2, B): 2,910
- Zero or negative unit price: 2,495

Result: 531,236 rows across 23,195 distinct invoices.

Rows with a missing CustomerID (135,080) are kept. The file does not record why an ID is missing, so I do not claim a reason for it. The analysis is at invoice and product level, so those lines still count, and dropping them would remove a quarter of the sales.

December 2011 is excluded from any full-month comparison, because the file ends on 9 December and the month is incomplete.

## What the data says

- Cancelled value is £475,901 against £10,247,905 of completed sales, which is 4.64% of sales value.
- By invoice, 3,422 of 23,195 invoices are cancellations, which is 14.75%.
- Two invoices hold 51.6% of all cancelled value: C581484 (£168,470) and C541433 (£77,184). Each one reverses an identical single-line sale made 12 and 16 minutes earlier, which is consistent with a data-entry correction rather than a customer return. The file does not say which it was. Excluding them, the rate is 2.25%.
- Product 71477 (COLOUR GLASS. STAR T-LIGHT HOLDER) cancelled £3,444 on £20,651 sold, which is 16.7% of its sales value, spread across 31 separate cancellation invoices. It stays at 11.1% even after removing its largest single cancellation, so one bad order does not explain it.
- Germany: 23.4% of its invoices involve a cancellation, against 14.5% in the UK, across 135 cancellation invoices.

## Recommendation

1. Investigate 71477 first. Check whether its returns cluster by customer, order size or month, and whether it ships in the same packaging as comparable glass lines that are not returned. If breakage turns out to be the cause, packaging is the fix.
2. Investigate Germany second. Check the carrier, the delivery promise, and whether returns are recorded the same way there.
3. Fix the reporting before publishing any cancellation rate. Add a rule that flags a cancellation reversing an identical sale on the same day, or the report shows roughly twice the rate it should.

## What I would check next

- Whether the 71477 cancellations cluster around a few customers or a few months.
- Whether the German pattern holds by value as well as by invoice count. Its value rate is 2.3%, below the UK, because the UK figure is inflated by the two bulk reversals.
- Whether other glass and ceramic lines show the same pattern, which would point at packaging as a category issue.

## Limitations

- The data covers 2010 and 2011. This demonstrates method, not the current market.
- The file flags that an invoice was cancelled, not why. Cancellation is not the same as a return, and it is not a cause.
- The two large reversals are described as consistent with corrections, not proven to be corrections.
- Italy (28.6%) and Switzerland (26.5%) show higher invoice rates than Germany, but on 35 and 50 invoices respectively, which is too few to act on.
- The product ranking is a judgement call: products need at least £5,000 of sales and 15 cancellation invoices, and are ranked by the rate left after removing each product's single biggest cancellation, so one bad order cannot win.
