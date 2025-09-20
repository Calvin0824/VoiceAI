from openai import OpenAI
from pinecone import Pinecone
import json
import os


pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index("menu")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

class MenuRAG:
    def __init__(self):
        self.index = index
        self.client = client
        
    def embed_query(self, query):
        response = self.client.embeddings.create(
            model="text-embedding-3-small",
            input=query
        )
        return response.data[0].embedding
    
    def retrieve_relevant_items(self, query, top_k=3):
        query_embedding = self.embed_query(query)
        
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        
        print(f"Query: {query}")
        print(f"Retrieved items: {[match.metadata['name'] for match in results.matches]}")
        
        return results.matches
    
    def format_context(self, retrieved_items):
        context = "Menu Items:\n"
        for item in retrieved_items:
            metadata = item.metadata
            context += f"- {metadata['name']}: {metadata['description']} (Price: {metadata['price']}, Category: {metadata['category']})\n"
        return context
    
    def get_menu_context(self, query):
        retrieved_items = self.retrieve_relevant_items(query)
        context = self.format_context(retrieved_items)
        return context
        

    