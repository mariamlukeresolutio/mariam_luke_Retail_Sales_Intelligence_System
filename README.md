# Retail Performance Executive Dashboard

An interactive Streamlit dashboard for exploring historical online retail sales. The app uses a real, attributed transaction dataset and computes every KPI, chart, and insight from the active filter selection.

**Live dashboard:** [Open the Streamlit Community Cloud app](https://your-app-name.streamlit.app) _(replace this placeholder after deployment)_

## Dashboard preview

Add current screenshots after launching the app locally:

![Executive dashboard overview](screenshots/dashboard-overview.png)

![Filtered market and product analysis](screenshots/filtered-analysis.png)

## What the dashboard shows

- **Filters:** invoice date range, countries, and case-insensitive product-description search.
- **KPIs:** gross revenue, unique invoices, average order value, and units sold. Deltas compare the selected period with the immediately preceding period of equal length when data is available. Zero change is shown neutrally.
- **Visuals:** monthly revenue trend, top-country revenue comparison, and a selectable unit-price/quantity scatter plot with transaction-line drilldown.
- **Automated insight:** the highest-revenue country and product within the current filtered slice.
- **Export:** download the currently filtered transaction lines as CSV.

## Dataset and assumptions

**Source:** Chen, D. (2012). [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, DOI [10.24432/C5CG6D](https://doi.org/10.24432/C5CG6D). The dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); attribution is required when sharing or adapting it.

The source contains 1,067,371 transaction lines from one UK-based, non-store online retailer, dated 1 December 2009 through 9 December 2011. The bundled `data/online_retail_II.csv.gz` extract retains **1,041,670 positive purchase lines** across **43 countries** after these exclusions:

- Cancellation invoices (invoice numbers beginning with `C`).
- Rows with non-positive quantity or unit price.
- Rows without an invoice date, product description, or country.

### Derived fields and metric definitions

- `Revenue = Quantity × UnitPrice`, with values in GBP. This is gross line revenue, not profit or margin; product cost, operating expenses, and discount-level economics are not available in the dashboard data.
- **Orders** are distinct invoice numbers.
- **Average order value** is the mean of invoice-level revenue totals.
- **Units sold** is the sum of positive quantities.
- Missing `CustomerID` values are retained for revenue analysis. Customer counts use only known IDs; 236,121 retained lines (22.67%) have no customer ID.
- The app aggregates invoice revenue by calendar month for the trend chart. Its price/volume chart uses a deterministic sample of up to 1,200 filtered lines for responsiveness.

This is a historical dataset from a single retailer, not a current market benchmark. Results are descriptive, do not establish causality, and should not be generalized to all retailers. The cleaned extract is bundled so local and cloud runs use the same source data.

## Data-backed business recommendations

These recommendations describe the cleaned historical extract only; they are not profit or causal claims.

1. **Protect the UK revenue base and test export-market growth deliberately.** The UK contributes 85.21% of gross revenue (£17.87M of £20.97M). EIRE, the Netherlands, and Germany are the largest non-UK markets at 3.17%, 2.64%, and 2.06%, respectively. Preserve UK service capacity while piloting localized offers in those established export markets and measure incremental revenue before scaling.
2. **Prepare campaigns and availability ahead of the year-end peak.** In complete calendar year 2010, November and December generated £2.73M, or 26.5% of that year's £10.30M revenue; November was the largest month at £1.47M. Plan seasonal campaigns and stock coverage ahead of these months, then validate the pattern against more recent business data before committing spend.
3. **Improve customer-ID capture at checkout.** 22.67% of retained purchase lines (236,121) have no `CustomerID`. Reduce anonymous or missing IDs where operationally appropriate and monitor completeness; better coverage would make customer counts and any future repeat-purchase or cohort analysis more representative.

## Run locally

Use Python 3.13 or another version supported by the installed Streamlit release. From PowerShell in the repository folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501). To check the local server from a second PowerShell window:

```powershell
curl.exe --fail http://127.0.0.1:8501/_stcore/health
```

The response should be `ok`. For screenshots, create a local folder with `New-Item -ItemType Directory -Force .\screenshots`, open the app at desktop width and in your browser's mobile/device preview, then save captures as `screenshots/dashboard-overview.png` and `screenshots/filtered-analysis.png`. Replace the preview placeholders above with the captured files.

## Deploy to Streamlit Community Cloud

1. Push the repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository and select the deployment branch.
3. Set **Main file path** to `app.py` and use the root `requirements.txt`.
4. Open **Advanced settings** and explicitly select **Python 3.13** before deploying; do not rely on an implicit default.
5. Deploy, verify the live app's filters, charts, empty state, and CSV export, then replace the live URL placeholder at the top of this README.

No secrets or external credentials are required by this dashboard.

## Project structure

```text
.
├── app.py
├── data/
│   └── online_retail_II.csv.gz
├── src/
│   └── retail_dashboard/
│       ├── __init__.py
│       ├── analytics.py
│       └── data.py
├── .streamlit/
│   └── config.toml
├── .gitignore
├── README.md
└── requirements.txt
```

## Conventional Commit sequence

Use these commit subjects in order when preparing the portfolio history:

1. `chore: remove inherited ML demo assets and branding`
2. `feat: add sourced retail data loading and cleaning`
3. `refactor: isolate dashboard analytics and filtering`
4. `feat: build interactive executive BI dashboard`
5. `docs: document data assumptions and deployment`

The changes in this working tree have not been committed.
