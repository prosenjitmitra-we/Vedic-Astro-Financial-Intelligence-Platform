import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import re


class AdvancedNLPEngine:
    """
    Production-ready NLP engine for financial news sentiment analysis
    Integrates with news APIs and uses transformer models
    """

    def __init__(self):
        self.sentiment_cache = {}
        # In production, initialize actual transformer models:
        # from transformers import pipeline
        # self.sentiment_analyzer = pipeline("sentiment-analysis", model="ProsusAI/finbert")

    def fetch_news_headlines(self, symbol, max_articles=10):
        """
        Fetch recent news headlines for a given stock/index
        In production, integrate with NewsAPI, Alpha Vantage, or Financial Modeling Prep
        """
        # Simulated news data for demonstration
        news_templates = [
            {"title": f"{symbol} reports strong quarterly earnings, beats estimates", "sentiment": 0.8},
            {"title": f"Analysts upgrade {symbol} with bullish outlook", "sentiment": 0.7},
            {"title": f"{symbol} announces strategic partnership", "sentiment": 0.6},
            {"title": f"Market volatility affects {symbol} trading", "sentiment": -0.2},
            {"title": f"{symbol} faces regulatory scrutiny", "sentiment": -0.7},
            {"title": f"Institutional investors accumulate {symbol} shares", "sentiment": 0.65},
            {"title": f"{symbol} declares dividend, stock rallies", "sentiment": 0.75},
            {"title": f"Concerns over {symbol} debt levels", "sentiment": -0.5},
            {"title": f"{symbol} launches new product line", "sentiment": 0.55},
            {"title": f"Market correction impacts {symbol} valuation", "sentiment": -0.3},
        ]

        # Simulate fetching based on symbol hash
        seed = hash(symbol + datetime.now().strftime("%Y%m%d")) % len(news_templates)
        selected_news = []

        for i in range(min(max_articles, 5)):
            idx = (seed + i) % len(news_templates)
            article = news_templates[idx].copy()
            article['date'] = datetime.now() - timedelta(days=i)
            article['source'] = ["Economic Times", "Bloomberg", "Reuters", "CNBC", "MoneyControl"][i % 5]
            selected_news.append(article)

        return selected_news

    def analyze_sentiment_batch(self, headlines):
        """
        Batch sentiment analysis of multiple headlines
        In production, use FinBERT or similar financial domain models
        """
        results = []

        for article in headlines:
            # Simulated transformer analysis
            # In production:
            # result = self.sentiment_analyzer(article['title'])[0]
            # sentiment_score = result['score'] if result['label'] == 'positive' else -result['score']

            sentiment_score = article.get('sentiment', 0)

            results.append({
                'title': article['title'],
                'date': article.get('date', datetime.now()),
                'source': article.get('source', 'Unknown'),
                'sentiment_score': sentiment_score,
                'sentiment_label': self._score_to_label(sentiment_score),
                'magnitude': abs(sentiment_score)
            })

        return results

    def _score_to_label(self, score):
        """Convert numerical score to categorical label"""
        if score > 0.4:
            return "Very Positive"
        elif score > 0.15:
            return "Positive"
        elif score > -0.15:
            return "Neutral"
        elif score > -0.4:
            return "Negative"
        else:
            return "Very Negative"

    def aggregate_sentiment(self, sentiment_results):
        """
        Aggregate multiple sentiment scores with recency weighting
        """
        if not sentiment_results:
            return {
                'overall_score': 0,
                'overall_label': 'Neutral',
                'confidence': 0,
                'article_count': 0
            }

        # Apply exponential decay to older news
        weights = []
        scores = []

        for idx, result in enumerate(sentiment_results):
            weight = np.exp(-0.3 * idx)  # Decay factor
            weights.append(weight)
            scores.append(result['sentiment_score'])

        # Weighted average
        weighted_score = np.average(scores, weights=weights)

        # Confidence based on consistency and magnitude
        score_std = np.std(scores)
        avg_magnitude = np.mean([abs(s) for s in scores])
        confidence = min(avg_magnitude * (1 - score_std) * 100, 95)

        return {
            'overall_score': round(weighted_score, 3),
            'overall_label': self._score_to_label(weighted_score),
            'confidence': round(max(confidence, 30), 1),
            'article_count': len(sentiment_results),
            'avg_magnitude': round(avg_magnitude, 3),
            'consistency': round(1 - score_std, 3)
        }

    def extract_key_events(self, sentiment_results):
        """
        Extract and categorize key events from news
        """
        events = {
            'earnings': [],
            'partnerships': [],
            'regulatory': [],
            'product_launches': [],
            'market_events': []
        }

        keywords = {
            'earnings': ['earnings', 'profit', 'revenue', 'beats estimates', 'quarterly'],
            'partnerships': ['partnership', 'acquisition', 'merger', 'collaboration', 'deal'],
            'regulatory': ['regulatory', 'scrutiny', 'investigation', 'compliance', 'SEC'],
            'product_launches': ['launches', 'product', 'innovation', 'announces'],
            'market_events': ['volatility', 'correction', 'rally', 'investors', 'trading']
        }

        for result in sentiment_results:
            title_lower = result['title'].lower()

            for category, keywords_list in keywords.items():
                if any(keyword in title_lower for keyword in keywords_list):
                    events[category].append({
                        'title': result['title'],
                        'sentiment': result['sentiment_label'],
                        'date': result['date']
                    })

        return events

    def generate_narrative_summary(self, symbol, sentiment_data, events):
        """
        Generate human-readable narrative explanation
        """
        overall_label = sentiment_data['overall_label']
        score = sentiment_data['overall_score']
        confidence = sentiment_data['confidence']

        narrative_parts = []

        # Opening statement
        if overall_label in ['Very Positive', 'Positive']:
            narrative_parts.append(
                f"📈 The sentiment around {symbol} is currently {overall_label.lower()} with a confidence of {confidence}%.")
        elif overall_label in ['Very Negative', 'Negative']:
            narrative_parts.append(
                f"📉 The sentiment around {symbol} is currently {overall_label.lower()} with a confidence of {confidence}%.")
        else:
            narrative_parts.append(f"➡️ The sentiment around {symbol} is currently neutral with mixed signals.")

        # Key drivers
        key_events = []
        if events.get('earnings'):
            key_events.append("earnings reports")
        if events.get('partnerships'):
            key_events.append("strategic partnerships")
        if events.get('regulatory'):
            key_events.append("regulatory developments")
        if events.get('product_launches'):
            key_events.append("product announcements")

        if key_events:
            narrative_parts.append(f"Key drivers include: {', '.join(key_events)}.")

        # Consistency note
        if sentiment_data['consistency'] > 0.7:
            narrative_parts.append("News sources show high consistency in sentiment.")
        elif sentiment_data['consistency'] < 0.4:
            narrative_parts.append("⚠️ News sentiment is mixed with conflicting signals.")

        return " ".join(narrative_parts)

    def get_complete_analysis(self, symbol):
        """
        Complete end-to-end NLP analysis pipeline
        """
        # Fetch news
        news = self.fetch_news_headlines(symbol)

        # Analyze sentiment
        sentiment_results = self.analyze_sentiment_batch(news)

        # Aggregate
        aggregated = self.aggregate_sentiment(sentiment_results)

        # Extract events
        events = self.extract_key_events(sentiment_results)

        # Generate narrative
        narrative = self.generate_narrative_summary(symbol, aggregated, events)

        return {
            'aggregated_sentiment': aggregated,
            'individual_articles': sentiment_results,
            'categorized_events': events,
            'narrative_summary': narrative
        }


class TechnicalIndicators:
    """
    Technical analysis indicators for enhanced forecasting
    """

    @staticmethod
    def calculate_rsi(prices, period=14):
        """Calculate Relative Strength Index"""
        deltas = np.diff(prices)
        gain = np.where(deltas > 0, deltas, 0)
        loss = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gain[-period:]) if len(gain) >= period else np.mean(gain)
        avg_loss = np.mean(loss[-period:]) if len(loss) >= period else np.mean(loss)

        if avg_loss == 0:
            return 100

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return round(rsi, 2)

    @staticmethod
    def calculate_macd(prices, fast=12, slow=26, signal=9):
        """Calculate MACD indicator"""
        if len(prices) < slow:
            return None, None, None

        # Calculate EMAs
        ema_fast = pd.Series(prices).ewm(span=fast, adjust=False).mean()
        ema_slow = pd.Series(prices).ewm(span=slow, adjust=False).mean()

        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line

        return (
            round(macd_line.iloc[-1], 2),
            round(signal_line.iloc[-1], 2),
            round(histogram.iloc[-1], 2)
        )

    @staticmethod
    def calculate_bollinger_bands(prices, period=20, std_dev=2):
        """Calculate Bollinger Bands"""
        if len(prices) < period:
            return None, None, None

        sma = np.mean(prices[-period:])
        std = np.std(prices[-period:])

        upper_band = sma + (std_dev * std)
        lower_band = sma - (std_dev * std)

        return round(upper_band, 2), round(sma, 2), round(lower_band, 2)

    @staticmethod
    def calculate_moving_averages(prices, periods=[5, 20, 50, 200]):
        """Calculate multiple moving averages"""
        mas = {}
        for period in periods:
            if len(prices) >= period:
                mas[f'MA{period}'] = round(np.mean(prices[-period:]), 2)
            else:
                mas[f'MA{period}'] = None

        return mas

    @staticmethod
    def identify_support_resistance(prices, window=20):
        """Identify support and resistance levels"""
        if len(prices) < window:
            return None, None

        recent_prices = prices[-window:]

        # Support: recent lows
        support = round(np.min(recent_prices), 2)

        # Resistance: recent highs
        resistance = round(np.max(recent_prices), 2)

        return support, resistance

    @staticmethod
    def get_technical_signals(historical_data):
        """
        Comprehensive technical analysis
        """
        if historical_data is None or len(historical_data) < 20:
            return None

        prices = historical_data['Close'].values
        current_price = prices[-1]

        # Calculate indicators
        rsi = TechnicalIndicators.calculate_rsi(prices)
        macd, signal, histogram = TechnicalIndicators.calculate_macd(prices)
        upper_bb, middle_bb, lower_bb = TechnicalIndicators.calculate_bollinger_bands(prices)
        mas = TechnicalIndicators.calculate_moving_averages(prices)
        support, resistance = TechnicalIndicators.identify_support_resistance(prices)

        # Generate signals
        signals = []

        # RSI signals
        if rsi:
            if rsi > 70:
                signals.append(("RSI", "Overbought", "Bearish", rsi))
            elif rsi < 30:
                signals.append(("RSI", "Oversold", "Bullish", rsi))
            else:
                signals.append(("RSI", "Neutral", "Neutral", rsi))

        # MACD signals
        if macd and histogram:
            if histogram > 0:
                signals.append(("MACD", "Bullish Crossover", "Bullish", histogram))
            elif histogram < 0:
                signals.append(("MACD", "Bearish Crossover", "Bearish", histogram))

        # Bollinger Bands
        if upper_bb and lower_bb:
            if current_price > upper_bb:
                signals.append(("Bollinger", "Above Upper Band", "Overbought", current_price))
            elif current_price < lower_bb:
                signals.append(("Bollinger", "Below Lower Band", "Oversold", current_price))

        # Moving Average signals
        if mas.get('MA50') and mas.get('MA200'):
            if mas['MA50'] > mas['MA200']:
                signals.append(("MA Cross", "Golden Cross", "Bullish", mas['MA50']))
            elif mas['MA50'] < mas['MA200']:
                signals.append(("MA Cross", "Death Cross", "Bearish", mas['MA50']))

        return {
            'rsi': rsi,
            'macd': {'line': macd, 'signal': signal, 'histogram': histogram},
            'bollinger_bands': {'upper': upper_bb, 'middle': middle_bb, 'lower': lower_bb},
            'moving_averages': mas,
            'support': support,
            'resistance': resistance,
            'signals': signals,
            'current_price': round(current_price, 2)
        }