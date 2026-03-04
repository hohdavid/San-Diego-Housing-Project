# San Diego Housing Market Analyzer 🏙️

An end-to-end ETL pipeline and interactive dashboard designed to track rental trends in San Diego using live data from Craigslist.

## 🚀 Features
- **Automated Scraping:** Crawls multiple pages of Craigslist using `BeautifulSoup` and `Requests`.
- **Data Cleaning:** Uses Regex to extract structured data (Beds, Baths, SqFt) from unstructured listing text.
- **Interactive Dashboard:** Built with `Streamlit` to allow real-time filtering by neighborhood and price.
- **Outlier Detection:** Logic to filter out "spam" listings and data entry errors.

## 🛠️ Tech Stack
- **Language:** Python 3.13
- **Libraries:** Pandas, BeautifulSoup4, Streamlit, Numpy, Regex
- **Environment:** Anaconda / VS Code

## 📊 How to Run
1. Clone the repo: `git clone [YOUR_URL_HERE]`
2. Install dependencies: `pip install -r requirements.txt`
3. Launch the app: `streamlit run housing_app.py`