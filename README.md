# 🏡 Gurgaon Real Estate Data Analysis – Python

Exploratory analysis of 19,515 Gurgaon property listings, looking at what drives price: locality, size, BHK, property type, construction status and RERA approval.

## 🔑 Key Findings

After cleaning, 8,339 unique listings remain: 7,497 homes and 842 plots. All figures are medians of asking prices.

- **Sector 42 is far ahead of every other locality.** The median home is listed at ₹39 crore, against ₹7.4 crore in second-placed Sector 24. Its listings are nearly all luxury DLF projects such as Camellias and Magnolias.
- **Ready-to-move homes cost more in total, but not per sqft.** They are listed at ₹2.48 crore against ₹1.90 crore for under-construction homes, mainly because they are larger (2,255 vs 1,671 sqft). Per sqft, the two are close: ₹10,800 vs ₹11,169.
- **RERA approval shows little price premium.** Approved homes are listed at ₹11,183 per sqft and others at ₹10,797, a gap of about 4%.
- **5 BHK homes have the highest rate**, at ₹15,000 per sqft, compared with ₹8,000 for 2 BHK.
- **Villas are the costliest property type**, at ₹16,882 per sqft. Apartments are around ₹11,150.
- **Size strongly affects total price, but only moderately affects the rate per sqft** (Spearman correlation 0.82 and 0.38).

## 📊 Charts

![Most expensive localities](images/locality_price.png)
![Rate per sqft by BHK](images/bhk_rate.png)
![Rate per sqft by property category](images/category_rate.png)
![Area vs price](images/area_vs_price.png)
![Area vs rate per sqft](images/area_vs_rate.png)

## 🧹 Data Cleaning

- Converted price, area and rate from text to numbers.
- Removed 11,176 repeated listings. Many were the same property posted by different agents.
- Rebuilt the property category from the listing title, because the `flat_type` column marked 1,645 homes as plots.
- Removed false BHK values from plots. For example, "Emaar Business District Ebd 114" was recorded as 114 BHK.
- Merged different spellings of the same company, such as "Camelliaass" into DLF.
- Used medians, and ranked only groups with at least 30 listings, so that outliers and tiny groups do not decide the results.

## ⚠️ Limitations

- These are asking prices, not final sale prices.
- Two identical units in the same project may have been counted as one listing.
- A few extreme values remain, such as M3M Capital flats listed at ₹2,20,000 per sqft.
- The comparisons show patterns, not causes. RERA-approved homes, for example, are also smaller on average.

## 🛠️ Tools

Python, Pandas, Matplotlib, Seaborn

## ▶️ How to Run

```
pip install -r requirements.txt
python gurgaon_real_estate_analysis.py
```

The script prints the answers to all 10 questions and saves the charts in the `images` folder.

## 📁 Files

| File | Contents |
|---|---|
| `data.csv` | Raw listings |
| `gurgaon_real_estate_analysis.py` | Cleaning, analysis and charts |
| `images/` | Saved charts |
| `requirements.txt` | Python libraries needed |
