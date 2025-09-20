import os
from openai import OpenAI
from app.app import MenuRAG

rag_system = MenuRAG()

def get_menu_context(query: str) -> str:
    """
    Implementation that uses your RAG system
    """
    try:
    
        context = rag_system.get_menu_context(query)
        return context
    except Exception as e:
        return f"Sorry, I couldn't retrieve menu information: {str(e)}"


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_menu_context",
            "description": "Get the context of the menu",
            "parameters": {
                "type": "object", 
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The query to get the menu context for questions about the menu, including prices, categories, and descriptions"
                    }
                },
                "required": ["query"]
            }
        }
    }
]