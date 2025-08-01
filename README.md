# GoodWords: Bible Moral Evolution Analysis

An AI-powered system that analyzes moral dimensions across the Bible using semantic embeddings and natural language processing. Search for verses by belief, explore moral evolution through biblical history, and compare similarity between different biblical text categories.

## Features

### 🔍 Belief Matcher
- Search 31,100 Bible verses using natural language queries
- Find verses that match your beliefs or moral principles
- Powered by sentence embeddings for semantic similarity

### 📊 Moral Evolution Visualization
- Interactive graphs showing moral dimensions across all 66 books
- Tracks dimensions like love, justice, mercy, forgiveness, and more
- Scrollable and zoomable interface for detailed exploration

### 🤝 Category Similarity Analysis
- Compare similarity between biblical text groups
- Pre-defined categories: Genesis, The Law, Prophets, Psalms, Synoptics, John, Paul's Letters, James, Peter, Revelation
- Interactive selection for custom group comparisons

## Technology Stack

- **Backend**: Python, Flask, SQLite
- **Frontend**: React, Tailwind CSS, Plotly.js
- **AI/ML**: Sentence Transformers (all-MiniLM-L6-v2), NumPy
- **Data**: Complete King James Version Bible

## Installation

### Prerequisites
- Python 3.8+ with Anaconda/Conda
- Node.js 14+
- 4GB+ RAM recommended

### Backend Setup

1. Create and activate conda environment:
```bash
conda create -n MageEnv python=3.10
conda activate MageEnv
```

2. Install Python dependencies:
```bash
cd backend
pip install flask flask-cors sentence-transformers numpy tqdm psutil
```

3. Download Bible data and generate embeddings:
```bash
python complete_bible_downloader.py
python safe_embeddings_processor.py
python generate_moral_dimensions.py
```

### Frontend Setup

1. Install Node dependencies:
```bash
cd frontend
npm install
```

## Running the Application

1. Start the backend API (from backend directory):
```bash
python api/app.py
```
The API will run on http://localhost:5001

2. Start the frontend (from frontend directory):
```bash
PORT=4200 npm start
```
The app will open at http://localhost:4200

## API Endpoints

- `GET /api/health` - System health check
- `POST /api/search` - Search verses by belief
- `GET /api/moral-evolution` - Get moral evolution data by book
- `GET /api/testament-comparison` - Compare Old vs New Testament
- `GET /api/category-similarity` - Get similarity matrix between categories
- `POST /api/category-groups-similarity` - Compare custom groups
- `GET /api/stats` - System statistics

## Project Structure

```
GoodWords/
├── backend/
│   ├── api/
│   │   └── app.py              # Flask API server
│   ├── embeddings/             # SQLite database (generated)
│   ├── data/                   # Bible JSON data (generated)
│   ├── complete_bible_downloader.py
│   ├── safe_embeddings_processor.py
│   ├── generate_moral_dimensions.py
│   └── memory_efficient_embeddings.py
├── frontend/
│   ├── src/
│   │   ├── App.js             # Main React component
│   │   └── App.css            # Styles
│   ├── public/
│   └── package.json
└── README.md
```

## How It Works

1. **Data Processing**: The system downloads the complete KJV Bible and stores it in a SQLite database
2. **Embeddings**: Each verse is converted to a 384-dimensional vector using Sentence Transformers
3. **Moral Dimensions**: Verses are scored on various moral dimensions using cosine similarity
4. **Search**: User queries are embedded and compared against all verse embeddings
5. **Visualization**: Results are displayed using interactive Plotly charts

## Memory Management

The system includes comprehensive guardrails to prevent crashes:
- Batch processing with checkpointing
- Memory monitoring (80% threshold)
- Connection pooling for database efficiency
- Rate limiting on API endpoints

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License.