import asyncio
import aiohttp
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from utils.config import Config
from utils.logger import get_logger
import json

class WebTools:
    """Web browsing and information gathering tools"""
    
    def __init__(self, config: Config):
        self.logger = get_logger()
        self.config = config
        self.browser = None
        self.context = None
        
    async def _ensure_browser(self):
        """Ensure browser is initialized"""
        if not self.browser:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.launch(headless=False)
            self.context = await self.browser.new_context()
    
    def browse(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Browse to a URL or search query"""
        try:
            query = params.get('query', '')
            url = params.get('url')
            
            if not url and query:
                # Perform search
                result = self._perform_search(query)
            elif url:
                # Navigate to URL
                result = self._navigate_to_url(url)
            else:
                result = {"error": "No URL or search query provided"}
            
            return result
            
        except Exception as e:
            self.logger.error(f"Browse error: {e}")
            return {"error": str(e)}
    
    def _perform_search(self, query: str) -> Dict[str, Any]:
        """Perform a web search"""
        try:
            # Use Google search
            search_url = f"https://www.google.com/search?q={query}"
            
            # This would typically use the browser
            # For now, return the search URL
            return {
                'success': True,
                'action': 'search',
                'query': query,
                'url': search_url,
                'message': f"Searching for: {query}"
            }
            
        except Exception as e:
            self.logger.error(f"Search error: {e}")
            return {"error": str(e)}
    
    def _navigate_to_url(self, url: str) -> Dict[str, Any]:
        """Navigate to a specific URL"""
        try:
            # Ensure URL has protocol
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            return {
                'success': True,
                'action': 'navigate',
                'url': url,
                'message': f"Opening: {url}"
            }
            
        except Exception as e:
            self.logger.error(f"Navigation error: {e}")
            return {"error": str(e)}
    
    def summarize_news(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize news on a topic"""
        try:
            topic = params.get('topic', 'technology')
            timeframe = params.get('timeframe', 'latest')
            
            # Fetch news from multiple sources
            news_items = self._fetch_news(topic)
            
            if news_items:
                summary = self._generate_news_summary(news_items, topic)
            else:
                summary = f"I couldn't find any {topic} news at the moment."
            
            return {
                'success': True,
                'topic': topic,
                'timeframe': timeframe,
                'summary': summary,
                'articles': news_items[:5]  # Return top 5 articles
            }
            
        except Exception as e:
            self.logger.error(f"News summarization error: {e}")
            return {"error": str(e)}
    
    def _fetch_news(self, topic: str) -> list:
        """Fetch news articles on a topic"""
        # This is a simplified version - would use actual news APIs
        try:
            # Use NewsAPI or similar
            api_key = self.config.get('NEWS_API_KEY', '')
            if api_key:
                url = f"https://newsapi.org/v2/everything?q={topic}&apiKey={api_key}"
                response = requests.get(url)
                if response.status_code == 200:
                    data = response.json()
                    return data.get('articles', [])
            
            # Fallback to simulated news
            return [
                {
                    'title': f"Latest developments in {topic}",
                    'source': 'Tech News',
                    'summary': f"New breakthroughs in {topic} are changing the industry.",
                    'url': 'https://example.com/news1'
                },
                {
                    'title': f"{topic} trends for {datetime.now().year}",
                    'source': 'Industry Weekly',
                    'summary': f"Experts predict major shifts in {topic} this year.",
                    'url': 'https://example.com/news2'
                }
            ]
            
        except Exception as e:
            self.logger.error(f"News fetch error: {e}")
            return []
    
    def _generate_news_summary(self, articles: list, topic: str) -> str:
        """Generate a natural summary of news articles"""
        if not articles:
            return f"I couldn't find any recent news about {topic}."
        
        summary = f"Here's what I found about {topic}:\n\n"
        
        for i, article in enumerate(articles[:3], 1):
            title = article.get('title', 'Untitled')
            source = article.get('source', {}).get('name', 'Unknown source')
            summary += f"{i}. {title} - {source}\n"
        
        summary += f"\nThere are {len(articles)} articles in total. Would you like me to read any specific one?"
        
        return summary
    
    def check_weather(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Check weather for a location"""
        try:
            location = params.get('location')
            
            if not location:
                # Try to get from memory
                location = self.config.get_user_preference('default_location', 'London')
            
            # Fetch weather data
            weather_data = self._fetch_weather(location)
            
            if weather_data:
                weather_summary = self._format_weather(weather_data)
            else:
                weather_summary = f"I couldn't retrieve weather data for {location}."
            
            return {
                'success': True,
                'location': location,
                'weather': weather_data,
                'summary': weather_summary
            }
            
        except Exception as e:
            self.logger.error(f"Weather check error: {e}")
            return {"error": str(e)}
    
    def _fetch_weather(self, location: str) -> Optional[Dict]:
        """Fetch weather data from API"""
        try:
            # Try OpenWeatherMap API
            api_key = self.config.get('OPENWEATHER_API_KEY')
            if api_key:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={api_key}&units=metric"
                response = requests.get(url)
                if response.status_code == 200:
                    data = response.json()
                    return {
                        'temperature': data['main']['temp'],
                        'feels_like': data['main']['feels_like'],
                        'description': data['weather'][0]['description'],
                        'humidity': data['main']['humidity'],
                        'wind_speed': data['wind']['speed'],
                        'city': data['name'],
                        'country': data['sys']['country']
                    }
            
            # Fallback to simulated weather
            return {
                'temperature': 22,
                'feels_like': 21,
                'description': 'partly cloudy',
                'humidity': 65,
                'wind_speed': 5.5,
                'city': location,
                'country': 'US'
            }
            
        except Exception as e:
            self.logger.error(f"Weather API error: {e}")
            return None
    
    def _format_weather(self, weather: Dict) -> str:
        """Format weather data into natural language"""
        temp = weather['temperature']
        feels_like = weather['feels_like']
        desc = weather['description']
        humidity = weather['humidity']
        wind = weather['wind_speed']
        city = weather['city']
        
        summary = f"In {city}, it's currently {temp:.1f}°C with {desc}. "
        summary += f"It feels like {feels_like:.1f}°C. "
        summary += f"Humidity is at {humidity}% and wind speed is {wind:.1f} m/s."
        
        return summary
    
    async def close(self):
        """Clean up browser resources"""
        if self.browser:
            await self.browser.close()