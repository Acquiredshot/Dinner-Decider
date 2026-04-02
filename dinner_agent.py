import json
import random
import os
from anthropic import Anthropic

# Load recipes from database
def load_recipes():
    """Load recipes from recipes.json file"""
    with open('recipes.json', 'r') as f:
        data = json.load(f)
    return data['recipes']

# Load favorites from file
def load_favorites():
    """Load favorited recipes from favorites.json"""
    try:
        with open('favorites.json', 'r') as f:
            data = json.load(f)
        return data.get('favorites', [])
    except FileNotFoundError:
        return []

# Save recipe to favorites
def save_favorite(recipe):
    """Add a recipe to the favorites list"""
    favorites = load_favorites()
    
    # Check if recipe is already favorited
    if any(fav['name'] == recipe['name'] for fav in favorites):
        return False  # Already favorited
    
    favorites.append(recipe)
    
    with open('favorites.json', 'w') as f:
        json.dump({'favorites': favorites}, f, indent=2)
    return True

# Display all favorites
def display_favorites():
    """Display all favorited recipes"""
    favorites = load_favorites()
    
    if not favorites:
        print("\n❌ You don't have any favorite recipes yet!")
        return
    
    print(f"\n{'='*60}")
    print(f"⭐ YOUR FAVORITE RECIPES ({len(favorites)})")
    print(f"{'='*60}\n")
    
    for i, recipe in enumerate(favorites, 1):
        print(f"{i}. {recipe['name']} ({recipe['cuisine']} - {recipe['difficulty']})")
    
    print(f"\n{'='*60}\n")

# Get a random recipe
def get_random_recipe(recipes):
    """Select a random recipe from the database"""
    return random.choice(recipes)

# Format recipe for display
def format_recipe(recipe):
    """Format recipe data into readable text"""
    output = f"\n{'='*60}\n"
    output += f"🍽️  {recipe['name'].upper()}\n"
    output += f"{'='*60}\n"
    output += f"Cuisine: {recipe['cuisine']}\n"
    output += f"Difficulty: {recipe['difficulty']}\n"
    output += f"Prep Time: {recipe['prep_time']} | Cook Time: {recipe['cook_time']}\n"
    output += f"Servings: {recipe['servings']}\n\n"
    
    output += "INGREDIENTS:\n"
    for ingredient in recipe['ingredients']:
        output += f"  • {ingredient}\n"
    
    output += "\nINSTRUCTIONS:\n"
    for i, instruction in enumerate(recipe['instructions'], 1):
        output += f"  {i}. {instruction}\n"
    
    output += f"\n{'='*60}\n"
    return output

def main():
    """Main function to run the dinner recommendation agent"""
    # Initialize Anthropic client
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set!")
        print("Please add your API key to ~/.zshrc and restart your terminal.")
        return
    
    client = Anthropic(api_key=api_key)
    
    # Load recipes
    recipes = load_recipes()
    print("\n🍳 Welcome to the Dinner Decision Agent!")
    print("I'll help you decide what to cook and provide step-by-step instructions.\n")
    
    # Get a random recipe
    selected_recipe = get_random_recipe(recipes)
    recipe_text = format_recipe(selected_recipe)
    
    print("I've randomly selected a delicious dinner option for you:")
    print(recipe_text)
    
    # Use Claude to provide cooking tips and suggestions
    conversation_history = []
    
    initial_message = f"""I've selected {selected_recipe['name']} for dinner tonight!

Here's what you'll be making:
{recipe_text}

Please provide some helpful cooking tips and suggestions for making this {selected_recipe['name']} successfully."""
    
    conversation_history.append({
        "role": "user",
        "content": initial_message
    })
    
    # Get Claude's suggestions
    response = client.messages.create(
        model="claude-opus-4-1-20250805",
        max_tokens=1024,
        messages=conversation_history
    )
    
    assistant_message = response.content[0].text
    conversation_history.append({
        "role": "assistant",
        "content": assistant_message
    })
    
    print("\n💡 Cooking Tips from Your AI Chef:\n")
    print(assistant_message)
    
    # Interactive conversation loop
    print("\n" + "="*60)
    print("Feel free to ask any questions about this recipe!")
    print("Type 'exit' to quit, 'new' for a different recipe,")
    print("'favorite' to add this recipe to your favorites, or")
    print("'favorites' to view all your favorite recipes.\n")
    
    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() == 'exit':
            print("\n👋 Happy cooking! Enjoy your meal!")
            break
        
        if user_input.lower() == 'new':
            print("\nLet me pick a different dinner for you...\n")
            main()
            break
        
        if user_input.lower() == 'favorite':
            if save_favorite(selected_recipe):
                print(f"\n✅ Added '{selected_recipe['name']}' to your favorites!\n")
            else:
                print(f"\n⭐ '{selected_recipe['name']}' is already in your favorites!\n")
            continue
        
        if user_input.lower() == 'favorites':
            display_favorites()
            continue
        
        if not user_input:
            continue
        
        conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        # Get Claude's response
        response = client.messages.create(
            model="claude-opus-4-1-20250805",
            max_tokens=1024,
            messages=conversation_history
        )
        
        assistant_response = response.content[0].text
        conversation_history.append({
            "role": "assistant",
            "content": assistant_response
        })
        
        print(f"\nChef: {assistant_response}\n")

if __name__ == "__main__":
    main()
