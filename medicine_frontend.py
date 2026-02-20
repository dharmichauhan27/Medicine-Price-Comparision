import streamlit as st
try:
    from seleniumbase import Driver
    BROWSER_AVAILABLE = True
except Exception:
    Driver = None
    BROWSER_AVAILABLE = False
import pandas as pd
import time
import re

def clean_price(text):
    if not text:
        return None
    nums = re.findall(r'\d+', text.replace(',', ''))
    return int(nums[0]) if nums else None

st.title("💊 Medicine Price Comparison")

medicine = st.text_input("Enter medicine name")

if st.button("Compare Prices") and medicine:

    if not BROWSER_AVAILABLE:
        st.error(
            "Browser automation is not available in this deployment.\n"
            "To enable browser scraping, ensure `seleniumbase` and a compatible "
            "Chromium/Chrome driver are installed in the runtime (add them to "
            "`requirements.txt` and provide a headless browser)."
        )
        st.info("Alternatively, run this app locally where a browser driver is available.")
        st.stop()

    driver = Driver(uc=True)

    links = {
        "Apollo": f"https://www.apollopharmacy.in/search-medicines/{medicine}",
        "PharmEasy": f"https://pharmeasy.in/search/all?name={medicine}",
        "NetMeds": f"https://www.netmeds.com/products?q={medicine}"
    }

    results = []
    st.write("🔍 Searching prices...")

    for site, url in links.items():
        try:
            driver.get(url)
            time.sleep(7)

            if site == "Apollo":
                price_text = driver.get_text("div[class*='aV_']")
            elif site == "PharmEasy":
                price_text = driver.get_text("div[class*='ProductCard_ourPrice']")
            elif site == "NetMeds":
                price_text = driver.get_text("span.priceDisplay")

            final_price = clean_price(price_text)
        except Exception:
            final_price = None

        results.append({
            "Medicine": medicine.upper(),
            "Pharmacy": site,
            "Price": final_price,
            "Link": url
        })

    driver.quit()

    df = pd.DataFrame(results)
    df["Cheapest Price"] = df["Price"].min()

    st.success("✅ Price comparison completed!")
    st.dataframe(df)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "📥 Download CSV",
        csv,
        f"{medicine.replace(' ', '_')}_Final_Report.csv",
        "text/csv"
    )