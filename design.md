# HarvestIQ Phase 1 Design Document: Yamuna Cold Storage

## Approval record

- Sent to client on: ______
- Written approval or OK received on: ______
- Until then, build work stops after the first data slice.

## Goal and scope

Show whether buying and storing potato from December 2025 to November 2026 made or lost money, to help decide about March 2027 buying.

- Included: 12 ledger files, Agra and Farrukhabad prices and arrivals, clean tables, storage result, payment delays, dashboard, findings report (6 pages at most), data quality note.
- Not included: farmers' storage rent, loans to farmers, forecasting.

## Data flow

- Input files: 12 monthly ledger CSV files (2,481 rows) and daily Agmarknet prices and arrivals.
- Cleaning steps: load as text, check with pandera, correct or set aside each row with a reason, convert to quintals.
- Output tables (Parquet, built with DuckDB SQL): transactions, farmers (code only), buyers, chambers, markets, calendar, daily market prices.

One command runs every step. Raw files are never edited by hand.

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

Sales are about 253,950 quintals but purchases only 209,350. A reliable profit figure needs this explained.

## Cleaning rules (proposed)

| Field | Rule |
| --- | --- |
| Date | Read each known format, day before month |
| Type | Kharid, Purchase, PUR = purchase; Bikri, Sale, Nikasi-Sale = sale |
| Variety | Join spellings of Pukhraj, Chipsona (incl. CHIPSONA-1) and Bahar; keep Safed and "3797?" separate until confirmed |
| Size | Gulla, Big, Bada, Large = Gulla; Medium, Gola, Mid = Medium; Kirri, Small, Chhatta = Kirri; flag Seed size |
| Quantity | Use QTY and UNIT, 1 bag = 50 kg; do not use BAGS |
| Rate | Under 100 is per kg, so multiply by 100 |
| Amount | Flag differences over 2%; no change without approval |
| Chamber | Ch-2 = 2; IV = 4 after confirmation; blank = unknown |
| Duplicates and test rows | Set aside and list |
| Payment date | Flag impossible or early dates; leave out of delay averages |

## Checks

- Every column is checked on every run. A missing column or unreadable number stops the run with a clear message.
- Every row is loaded, corrected with a reason, or set aside with a reason. Counts reconcile for each month.
- Two runs give the same tables. Each validation rule and measure has an automated test.
- One month of buyer payment delays matches a hand count.
- A March purchase sold in September is explained line by line.
- No farmer name or phone number appears outside the raw files.

## Market data

CEDA (Ashoka University) as main source, agmarknet.gov.in to fill gaps and check, from 1 December 2025. Record source, download date and missing days. Using the previous trading day's price needs client approval, and each use is counted.

## Measures

| Measure | Calculation |
| --- | --- |
| Purchase comparison | Gulla vs Agra maximum, Medium vs modal, Kirri vs minimum |
| Sale comparison | Vs modal price of the market sold in |
| Weight loss | 1% a month for four months, then 1.5%, unless store manager's count differs |
| Chamber cost | Rs 28 per bag per month, March to November |
| Storage result | Sale value - purchase value - chamber cost; losses and written-off bags reduce what can be sold |
| Stock | Purchases - sales - losses at month end, by chamber where known |
| Payment delay | Payment date - transaction date |
| Volume | Quintals bought and sold by month |

The ledger has no lot number. Proposal: match oldest stock first (FIFO) within the same variety and size.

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

## Questions for the client

1. Why are sales about 44,600 quintals more than purchases? Was there opening stock?
2. What do "3797?", "Seed size" and "Safed" mean, and is chamber IV chamber 4?
3. Which price should Azadpur and Direct sales be compared with?
4. Should loss come from the store manager's counts or the ledger remarks?
5. How should a lot bought in one month and sold in another be counted? Is FIFO acceptable?
6. How should impossible payment dates and mismatched amounts be handled?
7. There is no amount-received column. Does a payment date mean full payment?
8. The BRD says sales run June to November, but the files show sales all year. Which is correct?
