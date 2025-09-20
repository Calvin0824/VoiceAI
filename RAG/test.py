# test_llm_emulator.py
import os
from openai import OpenAI
from functions.get_menu import get_menu_context, tools
import json

class LLMEmulator:
    def __init__(self):
        # You can set these directly or use environment variables
        self.client = OpenAI(api_key="YOUR_OPENAI_API_KEY")
        self.conversation_history = []
        self.system_prompt = """You are a helpful restaurant assistant for a Chinese restaurant. You can help customers with menu questions, recommendations, and general inquiries.

When customers ask about menu items, prices, categories, or any menu-related questions, you should use the get_menu_context function to retrieve relevant information.

Key capabilities:
- Answer questions about menu items, prices, and descriptions
- Provide recommendations based on preferences
- Help with dietary restrictions (vegetarian, seafood, etc.)
- Suggest pairings and complete meals
- Answer questions about categories, pricing tiers, and popular items

Always be friendly, helpful, and provide accurate information based on the menu data you retrieve."""

    def add_message(self, role: str, content: str):
        """Add a message to the conversation history"""
        self.conversation_history.append({"role": role, "content": content})

    def get_response(self, user_message: str) -> str:
        """Get a response from the LLM emulator"""
        
        self.add_message("user", user_message)
        
        # Prepare messages for OpenAI
        messages = [{"role": "system", "content": self.system_prompt}] + self.conversation_history
        
        try:
            # Let the LLM decide whether to use function calling
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                tools=tools,
                tool_choice="auto"  # Let the model decide when to use tools
            )
            
            response_message = response.choices[0].message
            
            # Check if the model wants to call a function
            if response_message.tool_calls:
                # Add the assistant's message (with tool calls) to the conversation
                messages.append(response_message)
                
                # Process each tool call
                for tool_call in response_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    # Call the appropriate function
                    if function_name == "get_menu_context":
                        function_result = get_menu_context(function_args["query"])
                    else:
                        function_result = f"Unknown function: {function_name}"
                    
                    # Add the function result to the conversation
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": function_result
                    })
                
                # Get the final response from the LLM
                final_response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=messages
                )
                
                response_text = final_response.choices[0].message.content
            else:
                # No function call needed, use the direct response
                response_text = response_message.content
            
            # Add assistant response to history
            self.add_message("assistant", response_text)
            return response_text
            
        except Exception as e:
            error_message = f"Sorry, I encountered an error: {str(e)}"
            self.add_message("assistant", error_message)
            return error_message

    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []

def test_menu_queries():
    """Test various menu-related queries"""
    
    print("🧪 Testing LLM Emulator with Menu Queries\n")
    print("=" * 50)
    
    # Initialize the emulator
    emulator = LLMEmulator()
    
    # Test queries
    test_queries = [
        "What vegetarian options do you have?",
        "What are your best sellers?",
        "What's the price range for entrees?",
        "Do you have any seafood dishes?",
        "What are some budget-friendly options?",
        "Can you recommend something spicy?",
        "What's the most expensive item on the menu?",
        "Do you have any soup options?",
        "What comes with the General Tso's Chicken?",
        "Can you suggest a complete meal for two people?",
        "What are your appetizer options?",
        "Do you have any rice dishes?",
        "What's the difference between Orange Chicken and Sesame Chicken?",
        "Are there any healthy options?",
        "What's your most popular chicken dish?"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 40)
        
        try:
            response = emulator.get_response(query)
            print(f"🤖 Response: {response}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-" * 40)
    
    print("\n✅ Testing completed!")

def interactive_test():
    """Interactive testing mode"""
    
    print(" Interactive LLM Emulator Test")
    print("=" * 40)
    print("Type your questions about the menu. Type 'quit' to exit, 'reset' to clear conversation.")
    print("-" * 40)
    
    emulator = LLMEmulator()
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() == 'quit':
                print("👋 Goodbye!")
                break
            elif user_input.lower() == 'reset':
                emulator.reset_conversation()
                print(" Conversation reset!")
                continue
            elif user_input.lower() == 'help':
                print("\n Available commands:")
                print("- Type any question about the menu")
                print("- 'quit': Exit the program")
                print("- 'reset': Clear conversation history")
                print("- 'help': Show this help message")
                continue
            elif not user_input:
                continue
            
            print("\n🤖 Assistant: ", end="")
            response = emulator.get_response(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {str(e)}")

def test_mixed_queries():
    """Test both menu and non-menu queries to see how the LLM handles them"""
    
    print("🧪 Testing Mixed Queries (Menu + General)\n")
    print("=" * 50)
    
    emulator = LLMEmulator()
    
    mixed_queries = [
        "Hello, how are you?",
        "What vegetarian options do you have?",
        "What's the weather like today?",
        "Can you recommend your best chicken dish?",
        "Tell me a joke",
        "What's the price of your most expensive item?",
        "Do you have delivery service?",
        "What comes with the Orange Chicken?",
        "What's your restaurant's address?",
        "Can you suggest a complete meal for a family of four?"
    ]
    
    for i, query in enumerate(mixed_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 40)
        
        try:
            response = emulator.get_response(query)
            print(f"🤖 Response: {response}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        print("-" * 40)
    
    print("\n✅ Mixed testing completed!")

if __name__ == "__main__":
    print("🚀 LLM Emulator Test Suite")
    print("=" * 40)
    
    while True:
        print("\nChoose a test mode:")
        print("1. Run predefined menu queries test")
        print("2. Run mixed queries test (menu + general)")
        print("3. Interactive mode")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            test_menu_queries()
        elif choice == "2":
            test_mixed_queries()
        elif choice == "3":
            interactive_test()
        elif choice == "4":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please try again.")