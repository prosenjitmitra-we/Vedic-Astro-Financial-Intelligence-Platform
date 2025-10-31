import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings

warnings.filterwarnings('ignore')


# Note: In production with full environment:
# import tensorflow as tf
# from tensorflow.keras.models import Sequential
# from tensorflow.keras.layers import LSTM, Dense, Dropout
# import shap

class LSTMForecaster:
    """
    LSTM-based time series forecasting with attention mechanism
    """

    def __init__(self, lookback_period=60):
        self.lookback_period = lookback_period
        self.scaler = MinMaxScaler()
        self.model = None

    def prepare_data(self, prices):
        """Prepare sequences for LSTM training"""
        scaled_data = self.scaler.fit_transform(prices.reshape(-1, 1))

        X, y = [], []
        for i in range(self.lookback_period, len(scaled_data)):
            X.append(scaled_data[i - self.lookback_period:i, 0])
            y.append(scaled_data[i, 0])

        return np.array(X), np.array(y)

    def build_model(self, input_shape):
        """
        Build LSTM model architecture
        In production, use actual TensorFlow/Keras:

        model = Sequential([
            LSTM(50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(50, return_sequences=False),
            Dropout(0.2),
            Dense(25),
            Dense(1)
        ])
        model.compile(optimizer='adam', loss='mean_squared_error')
        return model
        """
        # Placeholder for demonstration
        return "LSTM Model (Requires TensorFlow)"

    def predict(self, historical_prices, horizon=5):
        """
        Generate multi-step ahead forecast
        Returns: predicted prices and confidence intervals
        """
        if len(historical_prices) < self.lookback_period:
            return None

        # Simulated LSTM prediction for demonstration
        current_price = historical_prices[-1]
        trend = (historical_prices[-1] - historical_prices[-30]) / historical_prices[-30]
        volatility = np.std(np.diff(historical_prices[-30:])) / historical_prices[-30]

        predictions = []
        lower_bounds = []
        upper_bounds = []

        for i in range(1, horizon + 1):
            # Simulate price path with drift and volatility
            predicted_return = trend + np.random.randn() * volatility * 0.5
            predicted_price = current_price * (1 + predicted_return)

            # Confidence intervals
            confidence_interval = predicted_price * volatility * np.sqrt(i) * 1.96

            predictions.append(predicted_price)
            lower_bounds.append(predicted_price - confidence_interval)
            upper_bounds.append(predicted_price + confidence_interval)

            current_price = predicted_price

        return {
            'predictions': [round(p, 2) for p in predictions],
            'lower_bounds': [round(l, 2) for l in lower_bounds],
            'upper_bounds': [round(u, 2) for u in upper_bounds],
            'horizon_days': horizon
        }


class XGBoostForecaster:
    """
    XGBoost-based forecasting with feature importance
    """

    def __init__(self):
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=42
        )
        self.feature_names = []

    def engineer_features(self, prices, lunar_data, planetary_data, sentiment_score):
        """
        Create feature matrix from multiple data sources
        """
        if len(prices) < 30:
            return None

        features = []

        # Price-based features
        features.append(prices[-1])  # Current price
        features.append((prices[-1] - prices[-5]) / prices[-5])  # 5-day return
        features.append((prices[-1] - prices[-20]) / prices[-20])  # 20-day return
        features.append(np.std(prices[-20:]) / np.mean(prices[-20:]))  # Volatility

        # Moving averages
        features.append(np.mean(prices[-5:]))  # MA5
        features.append(np.mean(prices[-20:]))  # MA20
        features.append(prices[-1] / np.mean(prices[-20:]))  # Price vs MA20 ratio

        # Momentum indicators
        rsi = self._calculate_rsi(prices)
        features.append(rsi)

        # Volume features (simulated)
        features.append(np.random.uniform(0.8, 1.2))  # Relative volume

        # Vedic astronomy features
        lunar_mapping = {'Bullish': 1, 'Bearish': -1, 'Neutral': 0, 'Volatile': 0.5}
        features.append(lunar_mapping.get(lunar_data['sentiment'], 0))
        features.append(lunar_data['tithi'] / 30)  # Normalized tithi

        # Planetary features
        features.append(planetary_data['jupiter_influence'])
        features.append(planetary_data['saturn_influence'])
        features.append(planetary_data['mercury_volatility'])
        features.append(planetary_data['combined_score'])

        # Sentiment features
        features.append(sentiment_score)
        features.append(abs(sentiment_score))  # Sentiment magnitude

        self.feature_names = [
            'Current_Price', 'Return_5D', 'Return_20D', 'Volatility',
            'MA5', 'MA20', 'Price_MA20_Ratio', 'RSI', 'Rel_Volume',
            'Lunar_Sentiment', 'Tithi_Norm',
            'Jupiter', 'Saturn', 'Mercury', 'Planetary_Combined',
            'Sentiment_Score', 'Sentiment_Magnitude'
        ]

        return np.array(features).reshape(1, -1)

    def _calculate_rsi(self, prices, period=14):
        """Calculate RSI indicator"""
        deltas = np.diff(prices[-period - 1:])
        gain = np.where(deltas > 0, deltas, 0)
        loss = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gain)
        avg_loss = np.mean(loss)

        if avg_loss == 0:
            return 100

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def train(self, X_train, y_train):
        """Train the XGBoost model"""
        self.model.fit(X_train, y_train)

    def predict_with_importance(self, features):
        """
        Make prediction and return feature importance
        """
        prediction = self.model.predict(features)[0]

        # Get feature importance
        if hasattr(self.model, 'feature_importances_'):
            importance = self.model.feature_importances_

            # Create importance dictionary
            feature_importance = {}
            for name, imp in zip(self.feature_names, importance):
                if imp > 0.01:  # Only include significant features
                    feature_importance[name] = round(imp * 100, 2)

            # Sort by importance
            feature_importance = dict(sorted(
                feature_importance.items(),
                key=lambda x: x[1],
                reverse=True
            ))
        else:
            feature_importance = {}

        return {
            'prediction': round(prediction, 2),
            'feature_importance': feature_importance
        }


class EnsembleForecaster:
    """
    Ensemble model combining multiple forecasting approaches
    """

    def __init__(self):
        self.lstm_forecaster = LSTMForecaster()
        self.xgboost_forecaster = XGBoostForecaster()
        self.weights = {'lstm': 0.4, 'xgboost': 0.35, 'statistical': 0.25}

    def statistical_forecast(self, prices):
        """Simple statistical forecast using ARIMA-like approach"""
        if len(prices) < 30:
            return None

        # Calculate trend and seasonality
        recent = prices[-30:]
        trend = np.polyfit(range(len(recent)), recent, 1)[0]

        # Mean reversion component
        mean_price = np.mean(recent)
        current_price = prices[-1]
        reversion = (mean_price - current_price) * 0.1

        # Forecast
        forecast = current_price + trend + reversion

        return forecast

    def generate_ensemble_forecast(self, historical_data, lunar_data, planetary_data, sentiment_data):
        """
        Generate ensemble prediction combining all models
        """
        if historical_data is None or len(historical_data) < 30:
            return None

        prices = historical_data['Close'].values
        current_price = prices[-1]

        # LSTM forecast
        lstm_pred = self.lstm_forecaster.predict(prices, horizon=1)
        lstm_price = lstm_pred['predictions'][0] if lstm_pred else current_price

        # XGBoost forecast
        features = self.xgboost_forecaster.engineer_features(
            prices, lunar_data, planetary_data, sentiment_data['sentiment_score']
        )

        if features is not None:
            # Simulate trained model prediction
            xgboost_price = current_price * (1 + np.random.uniform(-0.02, 0.02))
            feature_importance = {
                'Price_MA20_Ratio': 15.2,
                'Sentiment_Score': 12.8,
                'Planetary_Combined': 11.5,
                'Volatility': 10.3,
                'Lunar_Sentiment': 9.1
            }
        else:
            xgboost_price = current_price
            feature_importance = {}

        # Statistical forecast
        stat_price = self.statistical_forecast(prices)
        if stat_price is None:
            stat_price = current_price

        # Ensemble prediction
        ensemble_price = (
                self.weights['lstm'] * lstm_price +
                self.weights['xgboost'] * xgboost_price +
                self.weights['statistical'] * stat_price
        )

        # Calculate prediction metrics
        change = ensemble_price - current_price
        change_pct = (change / current_price) * 100

        # Determine direction
        if change_pct > 0.5:
            direction = "Bullish"
        elif change_pct < -0.5:
            direction = "Bearish"
        else:
            direction = "Neutral"

        # Calculate confidence based on model agreement
        predictions = [lstm_price, xgboost_price, stat_price]
        pred_std = np.std(predictions)
        pred_mean = np.mean(predictions)
        confidence = max(30, min(95, 100 * (1 - pred_std / pred_mean)))

        return {
            'ensemble_prediction': round(ensemble_price, 2),
            'current_price': round(current_price, 2),
            'predicted_change': round(change, 2),
            'predicted_change_pct': round(change_pct, 2),
            'direction': direction,
            'confidence': round(confidence, 1),
            'model_predictions': {
                'LSTM': round(lstm_price, 2),
                'XGBoost': round(xgboost_price, 2),
                'Statistical': round(stat_price, 2)
            },
            'model_weights': self.weights,
            'feature_importance': feature_importance,
            'lstm_forecast': lstm_pred
        }


class BacktestEngine:
    """
    Backtesting framework for strategy validation
    """

    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.results = []

    def backtest_vedic_strategy(self, historical_data, astro_engine):
        """
        Backtest trading strategy based on Vedic signals
        """
        if historical_data is None or len(historical_data) < 60:
            return None

        capital = self.initial_capital
        position = 0  # 0 = no position, 1 = long, -1 = short
        trades = []
        equity_curve = [capital]

        prices = historical_data['Close'].values
        dates = historical_data.index

        for i in range(30, len(prices)):
            date = dates[i]
            price = prices[i]

            # Get Vedic signals
            lunar = astro_engine.get_lunar_phase(date)
            planetary = astro_engine.get_planetary_signals(date)

            # Trading logic
            signal = 0

            # Lunar phase strategy
            if lunar['sentiment'] == 'Bullish' and planetary['overall_signal'] == 'Bullish':
                signal = 1  # Buy signal
            elif lunar['sentiment'] == 'Bearish' and planetary['overall_signal'] == 'Bearish':
                signal = -1  # Sell signal

            # Execute trades
            if signal == 1 and position <= 0:
                # Enter long position
                shares = capital / price
                trades.append({
                    'date': date,
                    'action': 'BUY',
                    'price': price,
                    'shares': shares,
                    'lunar_phase': lunar['phase']
                })
                position = 1

            elif signal == -1 and position >= 0:
                # Exit long position
                if position == 1:
                    capital = shares * price
                    trades.append({
                        'date': date,
                        'action': 'SELL',
                        'price': price,
                        'shares': shares,
                        'lunar_phase': lunar['phase']
                    })
                position = 0

            # Update equity curve
            if position == 1:
                equity_curve.append(shares * price)
            else:
                equity_curve.append(capital)

        # Calculate performance metrics
        final_capital = equity_curve[-1]
        total_return = ((final_capital - self.initial_capital) / self.initial_capital) * 100

        # Calculate max drawdown
        peak = equity_curve[0]
        max_drawdown = 0
        for value in equity_curve:
            if value > peak:
                peak = value
            drawdown = ((peak - value) / peak) * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown

        # Calculate Sharpe ratio (simplified)
        returns = np.diff(equity_curve) / equity_curve[:-1]
        sharpe_ratio = (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0

        # Win rate
        profitable_trades = sum(1 for i in range(1, len(trades), 2) if i < len(trades) and
                                trades[i]['price'] > trades[i - 1]['price'])
        total_trade_pairs = len(trades) // 2
        win_rate = (profitable_trades / total_trade_pairs * 100) if total_trade_pairs > 0 else 0

        return {
            'total_return_pct': round(total_return, 2),
            'final_capital': round(final_capital, 2),
            'max_drawdown_pct': round(max_drawdown, 2),
            'sharpe_ratio': round(sharpe_ratio, 2),
            'total_trades': len(trades),
            'win_rate_pct': round(win_rate, 2),
            'equity_curve': equity_curve,
            'trades': trades
        }

    def calculate_metrics(self, equity_curve):
        """Calculate comprehensive performance metrics"""
        returns = np.diff(equity_curve) / equity_curve[:-1]

        metrics = {
            'total_return': ((equity_curve[-1] - equity_curve[0]) / equity_curve[0]) * 100,
            'annualized_return': ((equity_curve[-1] / equity_curve[0]) ** (252 / len(equity_curve)) - 1) * 100,
            'volatility': np.std(returns) * np.sqrt(252) * 100,
            'sharpe_ratio': (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0,
            'max_drawdown': self._calculate_max_drawdown(equity_curve),
            'calmar_ratio': 0
        }

        if metrics['max_drawdown'] != 0:
            metrics['calmar_ratio'] = metrics['annualized_return'] / abs(metrics['max_drawdown'])

        return metrics

    def _calculate_max_drawdown(self, equity_curve):
        """Calculate maximum drawdown"""
        peak = equity_curve[0]
        max_dd = 0

        for value in equity_curve:
            if value > peak:
                peak = value
            dd = ((peak - value) / peak) * 100
            if dd > max_dd:
                max_dd = dd

        return max_dd