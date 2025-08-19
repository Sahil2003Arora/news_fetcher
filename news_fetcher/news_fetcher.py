import requests
import csv
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Download VADER lexicon (only first run, then comment out)
nltk.download('vader_lexicon')

API_KEY = "1e5e2089adf045b2bbaf449988e8cab4"   # your NewsAPI key
TOP_HEADLINES_URL = "https://newsapi.org/v2/top-headlines"
EVERYTHING_URL = "https://newsapi.org/v2/everything"

# Initialize sentiment analyzer
sia = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    """Return sentiment category for given text"""
    score = sia.polarity_scores(text)
    if score['compound'] > 0.05:
        return "Positive"
    elif score['compound'] < -0.05:
        return "Negative"
    else:
        return "Neutral"

def save_to_txt(news_list, filename="news_results.txt"):
    """Save news to text file with sentiment"""
    with open(filename, "w", encoding="utf-8") as f:
        for i, article in enumerate(news_list, start=1):
            title = article['title']
            desc = article['description'] or ""
            sentiment = analyze_sentiment(title + " " + desc)
            f.write(f"{i}. {title} [{sentiment}]\n")
            f.write(f"   {desc}\n")
            f.write(f"   {article['url']}\n\n")
    print(f"✅ News saved to {filename}")

def save_to_csv(news_list, filename="news_results.csv"):
    """Save news to CSV with sentiment"""
    with open(filename, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["S.No", "Title", "Description", "URL", "Sentiment"])
        for i, article in enumerate(news_list, start=1):
            title = article['title']
            desc = article['description'] or ""
            sentiment = analyze_sentiment(title + " " + desc)
            writer.writerow([i, title, desc, article['url'], sentiment])
    print(f"✅ News saved to {filename}")

def fetch_top_headlines(country="us", category="general"):
    url = f"{TOP_HEADLINES_URL}?country={country}&category={category}&apiKey={API_KEY}"
    response = requests.get(url)
    data = response.json()

    if data["status"] == "ok":
        articles = data["articles"]
        if not articles:
            print("⚠️ No news found for this country/category. Switching to keyword search...")
            fetch_by_keyword(f"{country} {category}")
            return
        print(f"\n📢 Top headlines for {country.upper()} - {category.capitalize()}:\n")
        for i, article in enumerate(articles[:10], start=1):
            title = article['title']
            desc = article['description'] or ""
            sentiment = analyze_sentiment(title + " " + desc)
            print(f"{i}. {title} [{sentiment}]")
            print(f"   {desc}")
            print(f"   {article['url']}\n")
        save_to_txt(articles[:10])
        save_to_csv(articles[:10])
    else:
        print("❌ Error fetching news:", data)

def fetch_by_keyword(keyword="India sports"):
    url = f"{EVERYTHING_URL}?q={keyword}&apiKey={API_KEY}"
    response = requests.get(url)
    data = response.json()

    if data["status"] == "ok":
        articles = data["articles"]
        if not articles:
            print("⚠️ No news found for this keyword.")
            return
        print(f"\n🔍 News results for: {keyword}\n")
        for i, article in enumerate(articles[:10], start=1):
            title = article['title']
            desc = article['description'] or ""
            sentiment = analyze_sentiment(title + " " + desc)
            print(f"{i}. {title} [{sentiment}]")
            print(f"   {desc}")
            print(f"   {article['url']}\n")
        save_to_txt(articles[:10])
        save_to_csv(articles[:10])
    else:
        print("❌ Error fetching news:", data)

if __name__ == "__main__":
    print("===== NEWS FETCHER (with Sentiment Analysis) =====")
    print("1. Top Headlines (by country + category)")
    print("2. Search by Keyword")
    choice = input("Choose option (1 or 2): ")

    if choice == "1":
        country = input("Enter country code (e.g. us, in, gb): ")
        category = input("Enter category (business, sports, technology, health, entertainment, general): ")
        fetch_top_headlines(country, category)
    elif choice == "2":
        keyword = input("Enter a keyword (e.g. India sports, cricket, technology): ")
        fetch_by_keyword(keyword)
    else:
        print("❌ Invalid choice. Please run again.")
