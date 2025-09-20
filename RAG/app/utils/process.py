from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec
import json
import time 
import os


def embed_data(data):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=data
    )
    return response.data[0].embedding

def format_data(item):
    return f"{item['name']}: {item['description']} Category: {item['category']}. Price: {item['price']}."

def load_menu_data():
    """Load menu data from JSON file"""
    with open('data/menu.json', 'r') as f:
        return json.load(f)

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = "menu"
if index_name not in pc.list_indexes():
    pc.create_index(index_name, dimension=1536, metric="cosine", spec=ServerlessSpec(cloud="aws", region="us-east-1"))
index = pc.Index(index_name)


def add_to_index(index, data):
    for item in data:
        try: 
            vector = embed_data(format_data(item))
            index.upsert(vectors=[{"id": item["id"], 
            "values": vector,
            "metadata": {
                "name": item["name"],
                "description": item["description"],
                "category": item["category"],
                "price": item["price"]
            }
            }])
            print(f"Added {item['name']} to index")
            time.sleep(1)
        except Exception as e:
            print(f"Error adding {item['name']} to index: {e}")

def create_embeddings_and_upsert(chunks):
    
def main():
    """Main function to load data and add to index"""
    menu_data = load_menu_data()
    print(f"Loading {len(menu_data)} menu items to Pinecone index...")
    add_to_index(index, menu_data)
    print("Finished adding menu items to index")

if __name__ == "__main__":
    main()












    

