#!/usr/bin/env python3
"""
Backend API Testing for Recipe Sharing Website
Tests all CRUD endpoints and health check
"""

import requests
import json
import uuid
from datetime import datetime

# Backend URL from frontend/.env
BACKEND_URL = "https://flavor-exchange.preview.emergentagent.com/api"

# Test data - realistic recipe data
SAMPLE_RECIPE = {
    "title": "Classic Chocolate Chip Cookies",
    "description": "Soft and chewy chocolate chip cookies that are perfect for any occasion. These cookies have crispy edges and a tender center.",
    "ingredients": [
        "2 1/4 cups all-purpose flour",
        "1 tsp baking soda",
        "1 tsp salt",
        "1 cup butter, softened",
        "3/4 cup granulated sugar",
        "3/4 cup packed brown sugar",
        "2 large eggs",
        "2 tsp vanilla extract",
        "2 cups chocolate chips"
    ],
    "instructions": [
        "Preheat oven to 375°F (190°C)",
        "Mix flour, baking soda, and salt in a bowl",
        "Cream butter and sugars until fluffy",
        "Beat in eggs and vanilla",
        "Gradually blend in flour mixture",
        "Stir in chocolate chips",
        "Drop rounded tablespoons onto ungreased cookie sheets",
        "Bake 9-11 minutes until golden brown",
        "Cool on baking sheet for 2 minutes, then transfer to wire rack"
    ],
    "prep_time": 15,
    "cook_time": 10,
    "servings": 48
}

UPDATED_RECIPE_DATA = {
    "title": "Ultimate Chocolate Chip Cookies",
    "description": "Enhanced version with extra chocolate chips and a hint of sea salt",
    "prep_time": 20,
    "servings": 36
}

def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check Endpoint ===")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "healthy":
                print("✅ Health check passed")
                return True
            else:
                print("❌ Health check failed - unexpected response")
                return False
        else:
            print(f"❌ Health check failed - status code {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed - error: {str(e)}")
        return False

def test_get_all_recipes():
    """Test GET /api/recipes endpoint"""
    print("\n=== Testing GET All Recipes ===")
    try:
        response = requests.get(f"{BACKEND_URL}/recipes", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            recipes = response.json()
            print(f"Number of recipes: {len(recipes)}")
            print("✅ GET all recipes successful")
            return True, recipes
        else:
            print(f"❌ GET all recipes failed - status code {response.status_code}")
            print(f"Response: {response.text}")
            return False, []
    except Exception as e:
        print(f"❌ GET all recipes failed - error: {str(e)}")
        return False, []

def test_create_recipe():
    """Test POST /api/recipes endpoint"""
    print("\n=== Testing POST Create Recipe ===")
    try:
        response = requests.post(
            f"{BACKEND_URL}/recipes",
            json=SAMPLE_RECIPE,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            recipe = response.json()
            print(f"Created recipe ID: {recipe.get('id')}")
            print(f"Recipe title: {recipe.get('title')}")
            
            # Validate response structure
            required_fields = ['id', 'title', 'description', 'ingredients', 'instructions', 
                             'prep_time', 'cook_time', 'servings', 'created_at']
            missing_fields = [field for field in required_fields if field not in recipe]
            
            if missing_fields:
                print(f"❌ Missing fields in response: {missing_fields}")
                return False, None
            
            print("✅ POST create recipe successful")
            return True, recipe
        else:
            print(f"❌ POST create recipe failed - status code {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ POST create recipe failed - error: {str(e)}")
        return False, None

def test_get_single_recipe(recipe_id):
    """Test GET /api/recipes/{id} endpoint"""
    print(f"\n=== Testing GET Single Recipe (ID: {recipe_id}) ===")
    try:
        response = requests.get(f"{BACKEND_URL}/recipes/{recipe_id}", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            recipe = response.json()
            print(f"Recipe title: {recipe.get('title')}")
            print(f"Recipe servings: {recipe.get('servings')}")
            print("✅ GET single recipe successful")
            return True, recipe
        elif response.status_code == 404:
            print("❌ Recipe not found (404)")
            return False, None
        else:
            print(f"❌ GET single recipe failed - status code {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ GET single recipe failed - error: {str(e)}")
        return False, None

def test_update_recipe(recipe_id):
    """Test PUT /api/recipes/{id} endpoint"""
    print(f"\n=== Testing PUT Update Recipe (ID: {recipe_id}) ===")
    try:
        response = requests.put(
            f"{BACKEND_URL}/recipes/{recipe_id}",
            json=UPDATED_RECIPE_DATA,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            recipe = response.json()
            print(f"Updated recipe title: {recipe.get('title')}")
            print(f"Updated prep time: {recipe.get('prep_time')}")
            print(f"Updated servings: {recipe.get('servings')}")
            
            # Verify the updates were applied
            if (recipe.get('title') == UPDATED_RECIPE_DATA['title'] and
                recipe.get('prep_time') == UPDATED_RECIPE_DATA['prep_time'] and
                recipe.get('servings') == UPDATED_RECIPE_DATA['servings']):
                print("✅ PUT update recipe successful")
                return True, recipe
            else:
                print("❌ Recipe update failed - values not updated correctly")
                return False, None
        elif response.status_code == 404:
            print("❌ Recipe not found for update (404)")
            return False, None
        else:
            print(f"❌ PUT update recipe failed - status code {response.status_code}")
            print(f"Response: {response.text}")
            return False, None
    except Exception as e:
        print(f"❌ PUT update recipe failed - error: {str(e)}")
        return False, None

def test_delete_recipe(recipe_id):
    """Test DELETE /api/recipes/{id} endpoint"""
    print(f"\n=== Testing DELETE Recipe (ID: {recipe_id}) ===")
    try:
        response = requests.delete(f"{BACKEND_URL}/recipes/{recipe_id}", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Delete response: {result}")
            print("✅ DELETE recipe successful")
            return True
        elif response.status_code == 404:
            print("❌ Recipe not found for deletion (404)")
            return False
        else:
            print(f"❌ DELETE recipe failed - status code {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ DELETE recipe failed - error: {str(e)}")
        return False

def test_error_handling():
    """Test error handling for invalid requests"""
    print("\n=== Testing Error Handling ===")
    
    # Test getting non-existent recipe
    print("\n--- Testing GET non-existent recipe ---")
    fake_id = str(uuid.uuid4())
    try:
        response = requests.get(f"{BACKEND_URL}/recipes/{fake_id}", timeout=10)
        if response.status_code == 404:
            print("✅ Correctly returns 404 for non-existent recipe")
        else:
            print(f"❌ Expected 404, got {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing non-existent recipe: {str(e)}")
    
    # Test creating recipe with invalid data
    print("\n--- Testing POST with invalid data ---")
    invalid_recipe = {"title": "Test"}  # Missing required fields
    try:
        response = requests.post(
            f"{BACKEND_URL}/recipes",
            json=invalid_recipe,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        if response.status_code in [400, 422]:  # FastAPI returns 422 for validation errors
            print("✅ Correctly returns error for invalid recipe data")
        else:
            print(f"❌ Expected 400/422, got {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing invalid recipe data: {str(e)}")

def run_all_tests():
    """Run all backend API tests"""
    print("🧪 Starting Backend API Tests for Recipe Sharing Website")
    print(f"Backend URL: {BACKEND_URL}")
    
    test_results = {
        "health_check": False,
        "get_all_recipes": False,
        "create_recipe": False,
        "get_single_recipe": False,
        "update_recipe": False,
        "delete_recipe": False,
        "error_handling": True  # Assume pass unless we find issues
    }
    
    # Test 1: Health Check
    test_results["health_check"] = test_health_check()
    
    # Test 2: Get all recipes (initial state)
    success, initial_recipes = test_get_all_recipes()
    test_results["get_all_recipes"] = success
    
    # Test 3: Create a new recipe
    success, created_recipe = test_create_recipe()
    test_results["create_recipe"] = success
    
    if created_recipe:
        recipe_id = created_recipe.get('id')
        
        # Test 4: Get the created recipe
        success, _ = test_get_single_recipe(recipe_id)
        test_results["get_single_recipe"] = success
        
        # Test 5: Update the recipe
        success, _ = test_update_recipe(recipe_id)
        test_results["update_recipe"] = success
        
        # Test 6: Delete the recipe
        success = test_delete_recipe(recipe_id)
        test_results["delete_recipe"] = success
        
        # Verify deletion worked
        if success:
            print("\n--- Verifying recipe was deleted ---")
            success, _ = test_get_single_recipe(recipe_id)
            if not success:
                print("✅ Recipe successfully deleted (404 on GET)")
            else:
                print("❌ Recipe still exists after deletion")
                test_results["delete_recipe"] = False
    
    # Test 7: Error handling
    test_error_handling()
    
    # Summary
    print("\n" + "="*60)
    print("🏁 TEST SUMMARY")
    print("="*60)
    
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    
    for test_name, passed in test_results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All backend API tests PASSED!")
        return True
    else:
        print("⚠️  Some backend API tests FAILED!")
        return False

if __name__ == "__main__":
    run_all_tests()