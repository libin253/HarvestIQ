# HarvestIQ Phase 1 Design Document: Yamuna Cold Storage

## Approval record

## Approval record

- Sent to client on: 17 Dec 2026
- Written approval or OK received on: 17 Dec 2026 (approved for the first data slice only)
- Until the client gives a further OK, build work stops after the first data slice.

## Goal and scope

Show whether buying and storing potato from December 2025 to November 2026 made or lost money, to help decide about March 2027 buying.

- Included: 12 ledger files, Agra and Farrukhabad prices and arrivals, clean tables, storage result, payment delays, dashboard, findings report (6 pages at most), data quality note.
- Not included: farmers' storage rent, loans to farmers, forecasting.

## Data flow

- Input files: 12 monthly ledger CSV files (2,481 rows) and daily Agmarknet prices and arrivals.
- Cleaning steps: load as text, check with pandera, correct or set aside each row with a reason, convert to quintals.
- Output tables (Parquet, built with DuckDB SQL): transactions, farmers (code only), buyers, chambers, markets, calendar, daily market prices.

One command runs every step. Raw files are never edited by hand.

## Tables and how they are built

Each table is built by a numbered SQL file in the `sql/` folder, run in order by the one command. Tables are saved as Parquet and queried with DuckDB.

| Table | Main columns | How it is built |
| --- | --- | --- |
| raw_rows | file, row number, all ledger columns as text | Each file loaded as received |
| row_status | file, row number, status, reason code | One status for every raw row (see next section) |
| transactions | transaction no., date, type, variety, size, quantity in quintals, rate per quintal, amount, market, chamber, farmer or buyer code, payment date, flags | From raw rows with status loaded or corrected |
| farmers | farmer code | Codes only; names and phone numbers stay in the raw files |
| buyers | buyer code | Buyer names merged under one code |
| chambers | chamber 1 to 4 | Fixed list. IV in the ledger is chamber 4 (confirmed by the client) |
| markets | market, source name | Agra, Farrukhabad, Azadpur and Direct, with name mappings |
| calendar | date, week, month, season month | Generated |
| daily_market_prices | market, date, minimum, modal, maximum, arrivals, source, download date | From the downloaded Agmarknet files, never edited |
| measures | one SQL view per measure | Each measure defined once, in one place |

## How every row is accounted for

Every row of the 12 files gets exactly one status in `row_status`:

- **Loaded:** the row passes all checks.
- **Loaded with a correction:** a rule in code changed it, such as rate per kg to per quintal. The reason is stored.
- **Set aside:** exact duplicates (49), test rows (10) and suspect repeated transaction numbers (4). They are listed with a reason.

For each month: rows in the file = loaded + corrected + set aside. A mismatch stops the run. Rows with other problems, such as impossible payment dates, are loaded with a flag and left out of the affected calculations. The data quality note lists every problem and how many rows it touched.

## First findings in the files (to be confirmed by the pipeline)

| Finding | Rows |
| --- | --- |
| Exact duplicates | 49 |
| Test rows | 10 |
| Other quantity-1 rows repeating a transaction number | 4 |
| Rows left | 2,418 |
| Rate under 100 (per kg) | 551 |
| Amount differs from quantity x rate by more than 2% | 85 |
| Variety "3797?" | 210 |
| Size "Seed size" | 206 |
| Chamber blank | 347 |
| Party code blank | 80 |
| Impossible payment date | 104 |
| Payment date blank | 184 |
| Payment date before transaction date | 16 |
| Azadpur market sales | 127 |

Sales are about 253,950 quintals but purchases only 209,350. The client has no record of opening stock, so we assume none and show this gap clearly in the report and the data quality note.

## Cleaning rules (proposed)

| Field | Rule |
| --- | --- |
| Date | Read each known format, day before month |
| Type | Kharid, Purchase, PUR = purchase; Bikri, Sale, Nikasi-Sale = sale |
| Variety | Join spellings of Pukhraj, Chipsona (incl. CHIPSONA-1) and Bahar; "3797?" = 3797 (flagged); Safed is its own variety |
| Size | Gulla, Big, Bada, Large = Gulla; Medium, Gola, Mid = Medium; Kirri, Small, Chhatta = Kirri; Seed size is a size grade (price rule to be agreed) |
| Quantity | Use QTY and UNIT, 1 bag = 50 kg; do not use BAGS |
| Rate | Under 100 is per kg, so multiply by 100 |
| Amount | Flag differences over 2% and leave them out of calculations until the client confirms |
| Chamber | Ch-2 = 2; IV = 4 (confirmed); blank = unknown |
| Duplicates and test rows | Set aside and list |
| Payment date | Flag impossible or early dates; leave out of calculations and delay averages until confirmed. A payment date is treated as the date of payment (assumption) |

## Checks

- Every column is checked on every run. A missing column or unreadable number stops the run with a clear message.
- Every row is loaded, corrected with a reason, or set aside with a reason. Counts reconcile for each month.
- Two runs give the same tables. Each validation rule and measure has an automated test.
- One month of buyer payment delays matches a hand count.
- A March purchase sold in September is explained line by line.
- No farmer name or phone number appears outside the raw files.

## Market data

Markets: Agra, Farrukhabad and Azadpur (the client asked for Azadpur sales to be compared with the public Agmarknet price). CEDA (Ashoka University) is the main source, with agmarknet.gov.in to fill gaps and check, from 1 December 2025. Record source, download date and missing days. Using the previous trading day's price needs client approval, and each use is counted.

## Measures

| Measure | Calculation |
| --- | --- |
| Purchase comparison | Gulla vs Agra maximum, Medium vs modal, Kirri vs minimum. Seed size vs Agra modal, shown as a separate line |
| Sale comparison | Vs modal price of the market sold in; Direct sales vs the Agra price on the sale day; Azadpur sales vs the public Agmarknet price for Azadpur |
| Weight loss | 1% a month for four months, then 1.5% (rule 4). Bags written off come from the munim's remarks. The store manager's counts are not used |
| Chamber cost | Rs 28 per bag per month, March to November |
| Storage result | See "Storage result formula" below |
| Stock | Purchases - sales - losses at month end, by chamber where known |
| Payment delay | Payment date - transaction date |
| Volume | Quintals bought and sold by month |

### Storage result formula

For each lot (matched oldest first within the same variety and size):

- Quantity bought = quintals bought in the lot
- Weight loss (quintals) = quantity bought x loss rate for the months held (1% a month for the first four months, 1.5% a month after, rule 4)
- Written-off bags (quintals) = bags written off in the munim's remarks x 0.5 quintals per bag
- Quantity left to sell = quantity bought - weight loss - written-off quantity
- Purchase value = quantity bought x purchase rate
- Sale value = value of the quantity actually sold = quantity actually sold x sale rate. This is where weight loss and written-off bags show up, because less potato is left to sell
- Months held = months counted from the purchase month to the sale month, counting both months (for example, bought in March and sold in September = 7 months). Only months from March to November are charged
- Chamber cost = bags x Rs 28 x months held
- **Storage result = Sale value of the quantity actually sold - Purchase value - Chamber cost**
- Loss value = (weight loss + written-off quantity) x purchase rate. This line is for information only, so the owners see what loss cost them. It is **not** subtracted from the storage result a second time

Weight loss and written-off bags are reflected in the sale value of the quantity actually sold, and the loss value line is not deducted again. Result per quintal = storage result / quantity bought.

Example with made-up numbers: buy 5,000 kg at Rs 10 a kg (Rs 50,000); 250 kg is lost, so 4,750 kg is sold at Rs 14 (Rs 66,500); chamber cost is Rs 14,000. Storage result = 66,500 - 50,000 - 14,000 = Rs 2,500. The loss value line shows 250 kg x Rs 10 = Rs 2,500.

### Lot and stock month

A lot belongs to the stock from its purchase month until its sale month. The ledger has no lot number, so lots are matched oldest first (FIFO) within the same variety and size, as the client accepted. Month-end stock = quantities bought in or before the month, minus quantities sold, minus weight loss and written-off quantities, up to that month.

## Dashboard and report

- Buying and selling vs market, stock, storage result and payment delays, by month, variety and size.
- Weekly Agra arrivals beside prices; monthly stock by chamber; buyers who owe money.
- Opens in under 5 seconds on an ordinary laptop and works on a 360-pixel phone screen.

## Working method

One GitHub repository, reviewed pull requests, automated tests, Docker, GitHub Actions, Streamlit and a decision log. Raw files stay out of the repository.

## Team (proposed) and dates

| Member | Area |
| --- | --- |
| Libinesh N | Setup and loading |
| Kanishka Singh | Checks and cleaning |
| Sorathiya Vishant | Market data |
| Kanika Tandel | Dashboard and report |

| Date | Milestone |
| --- | --- |
| 16 Dec 2026 | Questions to client |
| 19 Dec 2026 | Design document submitted |
| 22 Dec 2026 | First slice: all files loaded, one month of prices joined |
| 26 Dec 2026 | Clean tables, market data, data quality note |
| 31 Dec 2026 | Measures and dashboard working |
| 5 Jan 2027 | Client testing |
| 12 Jan 2027 | Release and submission |

## Risks

| Risk | Effect | What we do |
| --- | --- | --- |
| No opening stock record, and sales exceed purchases by about 44,600 quintals | The profit or loss figure may be unreliable | Assume no opening stock, show the gap clearly in the report and the data quality note |
| No lot number links a sale to a purchase | Storage result depends on the matching method | Use FIFO within variety and size, state the assumption, explain a March-to-September case line by line |
| Closing stock value is not decided | The season result could change | Report unsold stock separately until the client decides |
| Market prices missing for some days, or the data source is down | Some rows have no market price on the day | List missing days, count any use of the previous trading day, use the second source |
| Azadpur and Direct sales are not in the original market list | Extra data is needed | Download Azadpur from Agmarknet and compare Direct sales with Agra |
| Wrong quantities, amounts and dates in the files | Wrong totals | Flag them, leave them out of calculations until confirmed, count them in the data quality note |
| Farmer names and phone numbers in the raw files | Privacy breach | Keep raw files out of the repository, use codes in all outputs, test for it |
| Decisions the client has not made yet | Rework | Record each assumption in the decision log and ask in one daily batch |
| Short timeline | Late delivery | Weekly team check, small pull requests, build past the first slice only after approval |

## Client answers (17 Dec 2026) and decisions

| No. | Answer from Rakesh sir | What we do |
| --- | --- | --- |
| 1 | No record of opening stock | Assume none; record in the decision log |
| 2 | "3797?" is variety 3797; Safed is a variety; Seed size is a size grade; chamber IV is chamber 4 | Apply; flag the "3797?" rows |
| 3 | Compare Direct sales with Agra on the sale day; Azadpur with the public Agmarknet price | Add Azadpur to the market data |
| 4 | Use the munim's remarks for written-off bags and rule 4 for weight loss | Ignore the store manager's counts |
| 5 | Not decided; FIFO within variety and size is acceptable | Use FIFO; record the assumption |
| 6 | Flag and leave out until confirmed | Flag and list the rows |
| 7 | Not decided; treat the payment date as the date of payment | Record the assumption |
| 8 | Not decided; June to November vs sales all year | Use the files as they are; note the conflict |

## Assumptions for open points (also in decision_log.md)

| Open point | Our assumption until the client decides |
| --- | --- |
| Which Agra price to compare "Seed size" potato (206 rows) with | Compare with the Agra modal price, as for Medium (accepted by the client for now). Seed size is shown as a separate line in every report and dashboard table |
| Value of unsold stock at the end of November 2026 | Value it at purchase cost, so it adds no profit or loss. Report it separately, and also show its value at the Agra modal price on 30 November 2026 |
| Stock held before December 2025 | None. We work with the files as they are |
| Lot belongs to stock between purchase and sale | Purchase month until sale month; FIFO within variety and size |
| Meaning of a payment date | The date of payment in full |
| June to November sales vs sales in all months | Use the files as they are and note the conflict |
| "3797?" in variety | Treated as 3797 and flagged in the log (210 rows) |
