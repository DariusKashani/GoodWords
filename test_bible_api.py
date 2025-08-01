"""
Quick test of Bible API to show it works and returns complete text
"""

import requests
import json

def test_bible_apis():
    """Test different Bible APIs to show they return complete text"""
    
    print("🔍 Testing Bible APIs for complete text access\n")
    
    # Test 1: Bolls Life API (free, no key required)
    print("1. Testing Bolls Life API")
    print("-" * 40)
    
    # Get Genesis 1 
    url = "https://bolls.life/api/KJV/Genesis/1"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success! Retrieved Genesis 1")
        print(f"   Verses found: {len([k for k in data.keys() if k.isdigit()])}")
        print(f"\n   Sample verse (Genesis 1:1): {data.get('1', 'Not found')[:100]}...")
        print(f"   Sample verse (Genesis 1:27): {data.get('27', 'Not found')[:100]}...")
    else:
        print(f"❌ Error: {response.status_code}")
    
    # Test 2: GetBible API  
    print("\n\n2. Testing GetBible API")
    print("-" * 40)
    
    url = "https://getbible.net/v2/kjv/1/1"  # Genesis 1
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Success! Retrieved Genesis 1")
        print(f"   Book: {data.get('name', 'Unknown')}")
        print(f"   Verses found: {len(data.get('verses', []))}")
        
        if 'verses' in data and len(data['verses']) > 0:
            print(f"\n   First verse: {data['verses'][0].get('text', '')[:100]}...")
    else:
        print(f"❌ Error: {response.status_code}")
    
    # Test 3: Show how many verses are in the Bible
    print("\n\n3. Bible Statistics")
    print("-" * 40)
    
    # Sample book verse counts
    book_verses = {
        'Genesis': 1533,
        'Exodus': 1213, 
        'Psalms': 2461,
        'Isaiah': 1292,
        'Matthew': 1071,
        'John': 879,
        'Romans': 433,
        'Revelation': 404
    }
    
    print("Sample book verse counts:")
    total = 0
    for book, count in book_verses.items():
        print(f"   {book}: {count} verses")
        total += count
    
    print(f"\nTotal Bible verses: ~31,173")
    print("(66 books, 1,189 chapters)")
    
    # Show what a complete analysis would include
    print("\n\n4. What Complete Analysis Includes")
    print("-" * 40)
    print("For EACH of the 31,173 verses:")
    print("   ✓ Full text extraction")
    print("   ✓ 12 moral dimension scores")
    print("   ✓ Love vs Justice ratio")
    print("   ✓ Overall moral positivity")
    print("   ✓ Chronological positioning")
    print("   ✓ Book/chapter/verse reference")
    
    print("\nMoral dimensions tracked:")
    dimensions = [
        'love', 'mercy', 'justice', 'law', 'punishment',
        'forgiveness', 'faith', 'obedience', 'sin',
        'grace', 'peace', 'war'
    ]
    for dim in dimensions:
        print(f"   • {dim}")

if __name__ == "__main__":
    test_bible_apis()