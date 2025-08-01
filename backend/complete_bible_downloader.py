"""
Complete Bible Downloader - Downloads ALL 31,173 verses with multiple fallbacks
"""

import requests
import json
import time
import os
from typing import Dict, List, Optional
import sqlite3
from pathlib import Path

class CompleteBibleDownloader:
    def __init__(self):
        self.data_dir = Path(__file__).parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        # Multiple Bible sources with different APIs and formats
        self.sources = [
            {
                'name': 'Bible Supernova API',
                'method': self.download_from_supernova,
                'url': 'https://bible-supernova.p.rapidapi.com',
                'free': False,  # Requires RapidAPI key
                'format': 'api'
            },
            {
                'name': 'Bible Gateway Scraper',
                'method': self.download_from_gateway_books,
                'url': 'https://www.biblegateway.com',
                'free': True,
                'format': 'scrape'
            },
            {
                'name': 'Open Bible API',
                'method': self.download_from_open_bible,
                'url': 'https://bible-go-api.rkeplin.com',
                'free': True,
                'format': 'api'
            },
            {
                'name': 'Local JSON Files',
                'method': self.download_from_local_sources,
                'url': 'multiple',
                'free': True,
                'format': 'file'
            }
        ]
        
        # Complete Bible structure with verse counts
        self.bible_books = {
            # Old Testament
            'Genesis': {'chapters': 50, 'verses': 1533},
            'Exodus': {'chapters': 40, 'verses': 1213},
            'Leviticus': {'chapters': 27, 'verses': 859},
            'Numbers': {'chapters': 36, 'verses': 1288},
            'Deuteronomy': {'chapters': 34, 'verses': 959},
            'Joshua': {'chapters': 24, 'verses': 658},
            'Judges': {'chapters': 21, 'verses': 618},
            'Ruth': {'chapters': 4, 'verses': 85},
            '1 Samuel': {'chapters': 31, 'verses': 810},
            '2 Samuel': {'chapters': 24, 'verses': 695},
            '1 Kings': {'chapters': 22, 'verses': 816},
            '2 Kings': {'chapters': 25, 'verses': 719},
            '1 Chronicles': {'chapters': 29, 'verses': 942},
            '2 Chronicles': {'chapters': 36, 'verses': 822},
            'Ezra': {'chapters': 10, 'verses': 280},
            'Nehemiah': {'chapters': 13, 'verses': 406},
            'Esther': {'chapters': 10, 'verses': 167},
            'Job': {'chapters': 42, 'verses': 1070},
            'Psalms': {'chapters': 150, 'verses': 2461},
            'Proverbs': {'chapters': 31, 'verses': 915},
            'Ecclesiastes': {'chapters': 12, 'verses': 222},
            'Song of Solomon': {'chapters': 8, 'verses': 117},
            'Isaiah': {'chapters': 66, 'verses': 1292},
            'Jeremiah': {'chapters': 52, 'verses': 1364},
            'Lamentations': {'chapters': 5, 'verses': 154},
            'Ezekiel': {'chapters': 48, 'verses': 1273},
            'Daniel': {'chapters': 12, 'verses': 357},
            'Hosea': {'chapters': 14, 'verses': 197},
            'Joel': {'chapters': 3, 'verses': 73},
            'Amos': {'chapters': 9, 'verses': 146},
            'Obadiah': {'chapters': 1, 'verses': 21},
            'Jonah': {'chapters': 4, 'verses': 48},
            'Micah': {'chapters': 7, 'verses': 105},
            'Nahum': {'chapters': 3, 'verses': 47},
            'Habakkuk': {'chapters': 3, 'verses': 56},
            'Zephaniah': {'chapters': 3, 'verses': 53},
            'Haggai': {'chapters': 2, 'verses': 38},
            'Zechariah': {'chapters': 14, 'verses': 211},
            'Malachi': {'chapters': 4, 'verses': 55},
            # New Testament
            'Matthew': {'chapters': 28, 'verses': 1071},
            'Mark': {'chapters': 16, 'verses': 678},
            'Luke': {'chapters': 24, 'verses': 1151},
            'John': {'chapters': 21, 'verses': 879},
            'Acts': {'chapters': 28, 'verses': 1007},
            'Romans': {'chapters': 16, 'verses': 433},
            '1 Corinthians': {'chapters': 16, 'verses': 437},
            '2 Corinthians': {'chapters': 13, 'verses': 257},
            'Galatians': {'chapters': 6, 'verses': 149},
            'Ephesians': {'chapters': 6, 'verses': 155},
            'Philippians': {'chapters': 4, 'verses': 104},
            'Colossians': {'chapters': 4, 'verses': 95},
            '1 Thessalonians': {'chapters': 5, 'verses': 89},
            '2 Thessalonians': {'chapters': 3, 'verses': 47},
            '1 Timothy': {'chapters': 6, 'verses': 113},
            '2 Timothy': {'chapters': 4, 'verses': 83},
            'Titus': {'chapters': 3, 'verses': 46},
            'Philemon': {'chapters': 1, 'verses': 25},
            'Hebrews': {'chapters': 13, 'verses': 303},
            'James': {'chapters': 5, 'verses': 108},
            '1 Peter': {'chapters': 5, 'verses': 105},
            '2 Peter': {'chapters': 3, 'verses': 61},
            '1 John': {'chapters': 5, 'verses': 105},
            '2 John': {'chapters': 1, 'verses': 13},
            '3 John': {'chapters': 1, 'verses': 14},
            'Jude': {'chapters': 1, 'verses': 25},
            'Revelation': {'chapters': 22, 'verses': 404}
        }
        
        self.total_expected_verses = sum(book['verses'] for book in self.bible_books.values())
        print(f"📊 Expected total verses: {self.total_expected_verses}")
    
    def download_from_local_sources(self) -> Optional[Dict]:
        """Download from various local JSON files and URLs"""
        sources = [
            # Direct JSON files
            'https://raw.githubusercontent.com/aruljohn/Bible-kjv/master/kjv.json',
            'https://raw.githubusercontent.com/honza/bibles/master/json/kjv.json',
            'https://raw.githubusercontent.com/scrollmapper/bible_databases/master/json/kjv.json',
            # Alternative sources
            'https://bible-supernova.p.rapidapi.com/kjv.json',
            'https://bible-api.com/kjv.json'
        ]
        
        for source_url in sources:
            try:
                print(f"🔄 Trying {source_url}")
                response = requests.get(source_url, timeout=60)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Validate the data
                    if self.validate_bible_data(data):
                        print(f"✅ Successfully downloaded from {source_url}")
                        return data
                    else:
                        print(f"⚠️  Invalid data format from {source_url}")
                        
            except Exception as e:
                print(f"❌ Failed {source_url}: {e}")
                continue
        
        return None
    
    def download_from_open_bible(self) -> Optional[Dict]:
        """Download from Open Bible API"""
        try:
            base_url = "https://bible-go-api.rkeplin.com/v1"
            bible_data = {}
            
            # Get list of books
            books_response = requests.get(f"{base_url}/books")
            if books_response.status_code != 200:
                return None
                
            books = books_response.json()
            verse_count = 0
            
            for book in books:
                book_name = book['name']
                if book_name not in self.bible_books:
                    continue
                    
                print(f"📖 Downloading {book_name}...")
                bible_data[book_name] = {}
                
                # Get all chapters for this book
                for chapter in range(1, self.bible_books[book_name]['chapters'] + 1):
                    try:
                        chapter_url = f"{base_url}/books/{book['id']}/chapters/{chapter}"
                        chapter_response = requests.get(chapter_url)
                        
                        if chapter_response.status_code == 200:
                            chapter_data = chapter_response.json()
                            verses = {}
                            
                            for verse in chapter_data.get('verses', []):
                                verses[str(verse['verse'])] = verse['text']
                                verse_count += 1
                            
                            bible_data[book_name][str(chapter)] = verses
                            
                        time.sleep(0.1)  # Rate limiting
                        
                    except Exception as e:
                        print(f"  ⚠️  Error with {book_name} {chapter}: {e}")
            
            print(f"✅ Downloaded {verse_count} verses from Open Bible API")
            return bible_data if verse_count > 25000 else None
            
        except Exception as e:
            print(f"❌ Open Bible API failed: {e}")
            return None
    
    def download_from_gateway_books(self) -> Optional[Dict]:
        """Download by scraping Bible Gateway book by book"""
        try:
            bible_data = {}
            verse_count = 0
            
            session = requests.Session()
            session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            })
            
            for book_name in list(self.bible_books.keys())[:5]:  # Test with first 5 books
                print(f"📖 Scraping {book_name}...")
                bible_data[book_name] = {}
                
                # Format book name for URL
                url_book = book_name.replace(' ', '%20')
                url = f"https://www.biblegateway.com/passage/?search={url_book}&version=KJV"
                
                try:
                    response = session.get(url, timeout=30)
                    if response.status_code == 200:
                        # This would require HTML parsing - simplified for now
                        # In practice, you'd use BeautifulSoup to extract verses
                        print(f"  ✓ Got HTML for {book_name}")
                        
                    time.sleep(2)  # Be respectful
                    
                except Exception as e:
                    print(f"  ⚠️  Error scraping {book_name}: {e}")
            
            # Return None for now since scraping requires more complex parsing
            return None
            
        except Exception as e:
            print(f"❌ Bible Gateway scraping failed: {e}")
            return None
    
    def download_from_supernova(self) -> Optional[Dict]:
        """Download from Bible Supernova API (requires RapidAPI key)"""
        # This would require a RapidAPI key
        print("⚠️  Bible Supernova API requires RapidAPI key - skipping")
        return None
    
    def validate_bible_data(self, data: Dict) -> bool:
        """Validate that Bible data contains expected structure and verse count"""
        try:
            verse_count = 0
            
            # Check different possible formats
            if isinstance(data, dict):
                if 'books' in data:
                    # Format: {"books": [{"name": "Genesis", "chapters": [...]}]}
                    for book in data['books']:
                        if 'chapters' in book:
                            for chapter in book['chapters']:
                                if 'verses' in chapter:
                                    verse_count += len(chapter['verses'])
                
                elif 'Genesis' in data or 'genesis' in data:
                    # Format: {"Genesis": {"1": {"1": "text", "2": "text"}}}
                    for book_name, book_data in data.items():
                        if isinstance(book_data, dict):
                            for chapter_data in book_data.values():
                                if isinstance(chapter_data, dict):
                                    verse_count += len(chapter_data)
            
            print(f"📊 Validation found {verse_count} verses")
            return verse_count > 25000  # Should be close to 31,173
            
        except Exception as e:
            print(f"❌ Validation error: {e}")
            return False
    
    def create_bible_from_api_calls(self) -> Optional[Dict]:
        """Create complete Bible by making individual API calls for each book"""
        print("🔄 Creating Bible from individual API calls...")
        
        bible_data = {}
        verse_count = 0
        
        # Use a free Bible API that works
        api_urls = [
            "https://bible-api.com",
            "https://bible-go-api.rkeplin.com/v1"
        ]
        
        for book_name, book_info in self.bible_books.items():
            print(f"📖 Fetching {book_name} ({book_info['verses']} verses expected)...")
            bible_data[book_name] = {}
            
            for chapter in range(1, book_info['chapters'] + 1):
                try:
                    # Try Bible API format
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
                                verse_count += 1
                        
                        bible_data[book_name][str(chapter)] = verses
                        
                    time.sleep(0.2)  # Rate limiting
                    
                except Exception as e:
                    print(f"  ⚠️  Error with {book_name} {chapter}: {e}")
                    
                # Progress update
                if verse_count % 500 == 0:
                    print(f"  ✓ Progress: {verse_count}/{self.total_expected_verses} verses")
        
        print(f"✅ Created Bible with {verse_count} verses")
        return bible_data if verse_count > 25000 else None
    
    def save_bible_data(self, bible_data: Dict, filename: str = "complete_bible.json"):
        """Save Bible data to JSON file"""
        filepath = self.data_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(bible_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved Bible data to {filepath}")
        return filepath
    
    def load_existing_bible(self, filename: str = "complete_bible.json") -> Optional[Dict]:
        """Load existing Bible data if available"""
        filepath = self.data_dir / filename
        
        if filepath.exists():
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if self.validate_bible_data(data):
                    print(f"✅ Loaded existing Bible data from {filepath}")
                    return data
                else:
                    print(f"⚠️  Existing data invalid, will re-download")
                    
            except Exception as e:
                print(f"❌ Error loading existing data: {e}")
        
        return None
    
    def download_complete_bible(self) -> Optional[Dict]:
        """Download complete Bible using all available methods"""
        print("🚀 Starting Complete Bible Download")
        print("=" * 50)
        
        # Check if we already have valid data
        existing_data = self.load_existing_bible()
        if existing_data:
            return existing_data
        
        # Try each source in order
        for source in self.sources:
            print(f"\n🔄 Trying {source['name']}...")
            
            try:
                bible_data = source['method']()
                
                if bible_data and self.validate_bible_data(bible_data):
                    print(f"✅ Successfully downloaded from {source['name']}")
                    
                    # Save the data
                    self.save_bible_data(bible_data)
                    return bible_data
                else:
                    print(f"❌ {source['name']} failed validation")
                    
            except Exception as e:
                print(f"❌ {source['name']} failed: {e}")
        
        # Final attempt: manual API construction
        print("\n🔄 Final attempt: Manual API construction...")
        bible_data = self.create_bible_from_api_calls()
        
        if bible_data:
            self.save_bible_data(bible_data)
            return bible_data
        
        print("❌ All download methods failed!")
        return None

if __name__ == "__main__":
    downloader = CompleteBibleDownloader()
    bible_data = downloader.download_complete_bible()
    
    if bible_data:
        # Quick stats
        total_verses = 0
        total_books = len(bible_data)
        
        for book_name, book_data in bible_data.items():
            if isinstance(book_data, dict):
                for chapter_data in book_data.values():
                    if isinstance(chapter_data, dict):
                        total_verses += len(chapter_data)
        
        print(f"\n📊 DOWNLOAD COMPLETE!")
        print(f"Books: {total_books}")
        print(f"Verses: {total_verses}")
        print(f"Expected: {downloader.total_expected_verses}")
        print(f"Completeness: {total_verses/downloader.total_expected_verses*100:.1f}%")
        
    else:
        print("\n❌ DOWNLOAD FAILED!")
        print("Try the following:")
        print("1. Check internet connection")
        print("2. Try again later (APIs may be temporarily down)")
        print("3. Manually download Bible JSON from GitHub")