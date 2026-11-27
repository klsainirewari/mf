import json
from datetime import datetime, timezone, timedelta
import yfinance as yf

IST = timezone(timedelta(hours=5, minutes=30))

# Curated Top Indian Stocks across Large, Mid & Small Cap (Nifty 500 leaders)
STOCK_UNIVERSE = [
    ("RELIANCE", "Reliance Industries Ltd.", "Energy & Telecom"),
    ("TCS", "Tata Consultancy Services Ltd.", "IT Services"),
    ("HDFCBANK", "HDFC Bank Ltd.", "Banking"),
    ("ICICIBANK", "ICICI Bank Ltd.", "Banking"),
    ("INFY", "Infosys Ltd.", "IT Services"),
    ("SBIN", "State Bank of India", "PSU Banking"),
    ("BHARTIARTL", "Bharti Airtel Ltd.", "Telecom"),
    ("ITC", "ITC Ltd.", "FMCG"),
    ("LT", "Larsen & Toubro Ltd.", "Infrastructure"),
    ("BAJFINANCE", "Bajaj Finance Ltd.", "NBFC"),
    ("SUNPHARMA", "Sun Pharmaceutical Industries", "Pharma"),
    ("MARUTI", "Maruti Suzuki India Ltd.", "Automobile"),
    ("M&M", "Mahindra & Mahindra Ltd.", "Automobile"),
    ("TITAN", "Titan Company Ltd.", "Consumer Lifestyle"),
    ("HAL", "Hindustan Aeronautics Ltd.", "Defence"),
    ("BEL", "Bharat Electronics Ltd.", "Defence"),
    ("NTPC", "NTPC Ltd.", "Power"),
    ("POWERGRID", "Power Grid Corporation of India", "Power"),
    ("CDSL", "Central Depository Services (India)", "Capital Markets"),
    ("CAMS", "Computer Age Management Services", "Capital Markets"),
    ("BSE", "BSE Ltd.", "Capital Markets"),
    ("ANGELONE", "Angel One Ltd.", "Capital Markets"),
    ("PIIND", "PI Industries Ltd.", "Agrochemicals"),
    ("SOMANYCERA", "Somany Ceramics Ltd.", "Building Materials"),
    ("CERA", "Cera Sanitaryware Ltd.", "Building Materials"),
    ("ENGINERSIN", "Engineers India Ltd.", "Engineering PSU"),
    ("IONEXCHANG", "Ion Exchange (India) Ltd.", "Water & Enviro"),
    ("POLYCAB", "Polycab India Ltd.", "Cables & Wires"),
    ("KEI", "KEI Industries Ltd.", "Cables & Wires"),
    ("DIXON", "Dixon Technologies (India) Ltd.", "Electronics Mfg"),
    ("TRENT", "Trent Ltd.", "Retail"),
    ("ZOMATO", "Zomato Ltd.", "Consumer Tech"),
    ("PERSISTENT", "Persistent Systems Ltd.", "IT Midcap"),
    ("COFORGE", "Coforge Ltd.", "IT Midcap"),
    ("KPITTECH", "KPIT Technologies Ltd.", "Auto Tech"),
    ("TATAELXSI", "Tata Elxsi Ltd.", "Design & Tech"),
    ("DEEPAKNTR", "Deepak Nitrite Ltd.", "Specialty Chemicals"),
    ("ASTRAL", "Astral Ltd.", "Pipes & Fittings"),
    ("SUPREMEIND", "Supreme Industries Ltd.", "Plastic Products"),
    ("CHOLAFIN", "Cholamandalam Investment & Finance", "NBFC")
]

def safe_round(val, digits=2):
    if val is None:
        return None
    try:
        return round(float(val), digits)
    except Exception:
        return None

def get_quote_summary(ticker_str):
    try:
        t = yf.Ticker(ticker_str)
        hist = t.history(period="5d")
        if hist.empty:
            return None
        last_close = float(hist["Close"].iloc[-1])
        prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else last_close
        chg = last_close - prev_close
        pct = (chg / prev_close * 100) if prev_close else 0.0
        return {
            "price": round(last_close, 2),
            "prev": round(prev_close, 2),
            "change": round(chg, 2),
            "pct": round(pct, 2)
        }
    except Exception:
        return None

def main():
    print("Fetching Indian Market Indices & Bullion...")
    nifty = get_quote_summary("^NSEI")
    sensex = get_quote_summary("^BSESN")
    midcap = get_quote_summary("^NSEMDCP50")
    smallcap = get_quote_summary("^CNXSC")
    usd_inr = get_quote_summary("INR=X")
    gold_oz = get_quote_summary("GC=F")
    silver_oz = get_quote_summary("SI=F")

    fx = usd_inr["price"] if usd_inr else 84.50
    # Indian MCX/Retail landed parity (Troy Oz = 31.1034768g + ~9% customs/GST parity)
    gold_10g_inr = None
    gold_pct = 0.0
    if gold_oz:
        gold_10g_inr = round((gold_oz["price"] / 31.1034768) * 10 * fx * 1.09)
        gold_pct = gold_oz["pct"]

    silver_1kg_inr = None
    silver_pct = 0.0
    if silver_oz:
        silver_1kg_inr = round((silver_oz["price"] / 31.1034768) * 1000 * fx * 1.09)
        silver_pct = silver_oz["pct"]

    stocks_list = []
    for sym, fallback_name, sector in STOCK_UNIVERSE:
        ns_sym = f"{sym}.NS"
        print(f"Fetching fundamentals for {ns_sym}...")
        try:
            tk = yf.Ticker(ns_sym)
            hist = tk.history(period="1y")
            if hist.empty:
                continue
            price = float(hist["Close"].iloc[-1])
            prev = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else price
            chg = price - prev
            pct = (chg / prev * 100) if prev else 0.0
            high52 = float(hist["High"].max())
            low52 = float(hist["Low"].min())

            # Sample ~24 weekly points for clean 1Y sparkline chart
            sampled = hist["Close"].iloc[::10]
            chart_labels = [d.strftime("%d %b") for d in sampled.index]
            chart_prices = [round(float(v), 2) for v in sampled.values]

            info = {}
            try:
                info = tk.info or {}
            except Exception:
                info = {}

            mcap_raw = info.get("marketCap")
            mcap_cr = round(mcap_raw / 1e7, 0) if mcap_raw else None
            pe = safe_round(info.get("trailingPE"))
            pb = safe_round(info.get("priceToBook"))
            roe = safe_round((info.get("returnOnEquity") or 0) * 100) if info.get("returnOnEquity") is not None else None
            roce = safe_round((info.get("returnOnAssets") or 0) * 100) if info.get("returnOnAssets") is not None else None
            de_raw = info.get("debtToEquity")
            de = safe_round(de_raw / 100.0) if de_raw is not None else None
            div_yield = safe_round((info.get("dividendYield") or 0) * 100) if info.get("dividendYield") is not None else 0.0
            eps = safe_round(info.get("trailingEps"))

            stocks_list.append({
                "symbol": sym,
                "name": info.get("shortName") or fallback_name,
                "sector": sector,
                "price": round(price, 2),
                "prev": round(prev, 2),
                "change": round(chg, 2),
                "pct": round(pct, 2),
                "high52": round(high52, 2),
                "low52": round(low52, 2),
                "mcapCr": mcap_cr,
                "pe": pe,
                "pb": pb,
                "roe": roe,
                "roa": roce,
                "de": de,
                "divYield": div_yield,
                "eps": eps,
                "chartLabels": chart_labels,
                "chartPrices": chart_prices
            })
        except Exception as e:
            print(f"Skipped {sym}: {e}")

    payload = {
        "updatedAtIST": datetime.now(IST).strftime("%d %b %Y, %I:%M %p IST"),
        "indices": {
            "nifty": nifty or {"price": 24150.0, "change": 0, "pct": 0},
            "sensex": sensex or {"price": 79800.0, "change": 0, "pct": 0},
            "midcap": midcap or {"price": 15600.0, "change": 0, "pct": 0},
            "smallcap": smallcap or {"price": 18200.0, "change": 0, "pct": 0},
            "gold10g": {"price": gold_10g_inr or 78500, "pct": gold_pct},
            "silver1kg": {"price": silver_1kg_inr or 93500, "pct": silver_pct}
        },
        "stocks": stocks_list
    }

    with open("market_data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print("Successfully saved market_data.json with", len(stocks_list), "stocks.")

if __name__ == "__main__":
    main()
