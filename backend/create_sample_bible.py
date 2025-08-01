"""
Create sample Bible data for testing while full download completes
"""

import json
import requests
from pathlib import Path
import time

def create_sample_bible_data():
    """Create a sample Bible with key books to test the system"""
    
    # Key books that show moral evolution
    sample_books = {
        'Genesis': {'chapters': 50},
        'Exodus': {'chapters': 40},
        'Leviticus': {'chapters': 27},
        'Psalms': {'chapters': 150},
        'Proverbs': {'chapters': 31},
        'Isaiah': {'chapters': 66},
        'Matthew': {'chapters': 28},
        'John': {'chapters': 21},
        'Romans': {'chapters': 16},
        '1 Corinthians': {'chapters': 16},
        '1 John': {'chapters': 5},
        'Revelation': {'chapters': 22}
    }
    
    bible_data = {}
    total_verses = 0
    
    print("📖 Creating sample Bible data...")
    
    for book_name, book_info in sample_books.items():
        print(f"Fetching {book_name}...")
        bible_data[book_name] = {}
        
        # For sample, just get first few chapters
        max_chapters = min(5, book_info['chapters'])  # First 5 chapters
        
        for chapter in range(1, max_chapters + 1):
            try:
                # Use Bible API
                url = f"https://bible-api.com/{book_name.replace(' ', '+')}+{chapter}"
                response = requests.get(url, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    verses = {}
                    
                    if 'verses' in data:
                        for verse_data in data['verses']:
                            verse_num = verse_data['verse']
                            verse_text = verse_data['text']
                            verses[str(verse_num)] = verse_text
                            total_verses += 1
                    
                    bible_data[book_name][str(chapter)] = verses
                    print(f"  ✓ {book_name} {chapter}: {len(verses)} verses")
                
                time.sleep(0.2)  # Rate limiting
                
            except Exception as e:
                print(f"  ⚠️  Error with {book_name} {chapter}: {e}")
                # Add some sample verses manually
                bible_data[book_name][str(chapter)] = {
                    "1": f"Sample verse from {book_name} chapter {chapter}"
                }
    
    # Add key verses manually to ensure we have good examples
    key_verses = {
        'Genesis': {
            '1': {
                '1': 'In the beginning God created the heaven and the earth.',
                '27': 'So God created man in his own image, in the image of God created he him; male and female created he them.'
            }
        },
        'Matthew': {
            '5': {
                '39': 'But I say unto you, That ye resist not evil: but whosoever shall smite thee on thy right cheek, turn to him the other also.',
                '44': 'But I say unto you, Love your enemies, bless them that curse you, do good to them that hate you, and pray for them which despitefully use you, and persecute you'
            },
            '22': {
                '37': 'Jesus said unto him, Thou shalt love the Lord thy God with all thy heart, and with all thy soul, and with all thy mind.',
                '39': 'And the second is like unto it, Thou shalt love thy neighbour as thyself.'
            }
        },
        '1 John': {
            '4': {
                '8': 'He that loveth not knoweth not God; for God is love.',
                '19': 'We love him, because he first loved us.'
            }
        },
        'Romans': {
            '12': {
                '20': 'Therefore if thine enemy hunger, feed him; if he thirst, give him drink: for in so doing thou shalt heap coals of fire on his head.',
                '21': 'Be not overcome of evil, but overcome evil with good.'
            }
        }
    }
    
    # Merge key verses
    for book, chapters in key_verses.items():
        if book not in bible_data:
            bible_data[book] = {}
        for chapter, verses in chapters.items():
            if chapter not in bible_data[book]:
                bible_data[book][chapter] = {}
            bible_data[book][chapter].update(verses)
            total_verses += len(verses)
    
    # Save to file
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(exist_ok=True)
    
    output_file = data_dir / "complete_bible.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(bible_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Sample Bible created!")
    print(f"   Books: {len(bible_data)}")
    print(f"   Verses: {total_verses}")
    print(f"   Saved to: {output_file}")
    
    return bible_data

if __name__ == "__main__":
    create_sample_bible_data()