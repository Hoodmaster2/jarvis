import requests
from typing import Dict, Any, Optional
from utils.config import Config
from utils.logger import get_logger
import wikipedia

class KnowledgeTools:
    """Knowledge retrieval and explanation tools"""
    
    def __init__(self, config: Config):
        self.logger = get_logger()
        self.config = config
        
        # Configure Wikipedia
        wikipedia.set_lang('en')
    
    def explain_topic(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Explain a topic in simple terms"""
        try:
            topic = params.get('topic', '')
            
            if not topic:
                return {"error": "No topic specified"}
            
            # Try to get explanation from multiple sources
            explanation = self._get_explanation(topic)
            
            if explanation:
                return {
                    'success': True,
                    'topic': topic,
                    'explanation': explanation
                }
            else:
                return {
                    'success': False,
                    'message': f"I couldn't find information about {topic}"
                }
                
        except Exception as e:
            self.logger.error(f"Error explaining topic: {e}")
            return {"error": str(e)}
    
    def _get_explanation(self, topic: str) -> Optional[str]:
        """Get explanation from various sources"""
        
        # Try Wikipedia first
        wiki_summary = self._get_wikipedia_summary(topic)
        if wiki_summary:
            return wiki_summary
        
        # Fallback to simple explanation
        return self._generate_simple_explanation(topic)
    
    def _get_wikipedia_summary(self, topic: str) -> Optional[str]:
        """Get summary from Wikipedia"""
        try:
            # Search for the topic
            search_results = wikipedia.search(topic, results=3)
            
            if search_results:
                # Try each result until we get a good summary
                for result in search_results:
                    try:
                        summary = wikipedia.summary(result, sentences=3, auto_suggest=False)
                        if summary and len(summary) > 50:
                            return summary
                    except (wikipedia.DisambiguationError, wikipedia.PageError):
                        continue
            
            return None
            
        except Exception as e:
            self.logger.error(f"Wikipedia error: {e}")
            return None
    
    def _generate_simple_explanation(self, topic: str) -> str:
        """Generate a simple explanation for common topics"""
        
        # Common topics dictionary
        explanations = {
            'quantum computer': (
                "A quantum computer is a special type of computer that uses quantum mechanics "
                "to solve certain problems much faster than regular computers. Instead of using "
                "bits (0s and 1s), it uses quantum bits or 'qubits' that can be both 0 and 1 at "
                "the same time. This allows it to process many possibilities simultaneously."
            ),
            'artificial intelligence': (
                "Artificial Intelligence, or AI, is the ability of machines to think and learn "
                "like humans. It involves creating computer programs that can do things that "
                "normally require human intelligence, such as understanding language, recognizing "
                "patterns, solving problems, and making decisions."
            ),
            'blockchain': (
                "Blockchain is like a digital ledger or record book that's shared across many "
                "computers. Once information is recorded, it cannot be changed without changing "
                "all subsequent blocks, which makes it very secure. It's best known as the "
                "technology behind cryptocurrencies like Bitcoin."
            ),
            'machine learning': (
                "Machine learning is a subset of AI where computers learn from data without being "
                "explicitly programmed. Instead of following specific instructions, the computer "
                "analyzes examples and finds patterns, getting better at tasks over time. It's "
                "like how you learn to recognize faces or understand speech through experience."
            )
        }
        
        # Check if we have a predefined explanation
        topic_lower = topic.lower()
        for key, explanation in explanations.items():
            if key in topic_lower:
                return explanation
        
        # Generic explanation
        return f"I don't have specific information about {topic}, but I'd be happy to help you search for more information about it."
    
    def get_definition(self, term: str) -> Optional[str]:
        """Get definition of a term"""
        try:
            # Try Wikipedia
            wiki_summary = self._get_wikipedia_summary(term)
            if wiki_summary:
                return wiki_summary
            
            # Try dictionary API
            response = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{term}")
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    meanings = data[0].get('meanings', [])
                    if meanings:
                        definitions = meanings[0].get('definitions', [])
                        if definitions:
                            return definitions[0].get('definition')
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error getting definition: {e}")
            return None
    
    def calculate(self, expression: str) -> Optional[float]:
        """Perform simple calculations"""
        try:
            # Safe evaluation of mathematical expressions
            # This is a simplified version - in production, use a proper expression evaluator
            allowed_chars = set('0123456789+-*/(). ')
            if all(c in allowed_chars for c in expression):
                result = eval(expression)
                return float(result)
            return None
        except:
            return None
    
    def get_fun_fact(self) -> str:
        """Get a random fun fact"""
        facts = [
            "Honey never spoils. Archaeologists have found pots of honey in ancient Egyptian tombs that are over 3,000 years old and still perfectly edible.",
            "A day on Venus is longer than its year. It takes Venus longer to rotate on its axis than to orbit the Sun.",
            "Bananas are berries, but strawberries aren't. Botanically, a berry is a fruit produced from the ovary of a single flower with seeds embedded in the flesh.",
            "Octopuses have three hearts. Two pump blood to the gills, while the third pumps it to the rest of the body.",
            "The Eiffel Tower can be 15 cm taller during the summer due to thermal expansion of the iron.",
            "A group of flamingos is called a 'flamboyance'.",
            "The shortest war in history was between Britain and Zanzibar on August 27, 1896. Zanzibar surrendered after just 38 minutes.",
            "Cows have best friends and become stressed when separated from them.",
            "The human brain can generate about 23 watts of power when awake—enough to power a light bulb.",
            "A jiffy is an actual unit of time: 1/100th of a second."
        ]
        
        import random
        return random.choice(facts)