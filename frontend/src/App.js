import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Plot from 'react-plotly.js';
import { Search, BookOpen, BarChart3, Heart, Scale, Sparkles } from 'lucide-react';
import './App.css';

const API_BASE = process.env.NODE_ENV === 'production' ? '/api' : 'http://localhost:5001/api';

function App() {
  const [activeTab, setActiveTab] = useState('search');
  const [systemStats, setSystemStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [categorySimilarity, setCategorySimilarity] = useState(null);
  
  // Interactive category comparison state
  const [group1Selected, setGroup1Selected] = useState([]);
  const [group2Selected, setGroup2Selected] = useState([]);
  const [groupComparison, setGroupComparison] = useState(null);
  const [isComparing, setIsComparing] = useState(false);

  // Search state
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [isSearching, setIsSearching] = useState(false);

  // Moral evolution state
  const [moralEvolution, setMoralEvolution] = useState(null);
  const [testamentComparison, setTestamentComparison] = useState(null);

  useEffect(() => {
    fetchSystemStats();
  }, []);

  const fetchSystemStats = async () => {
    try {
      const response = await axios.get(`${API_BASE}/stats`);
      setSystemStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const handleSearch = async () => {
    if (!searchQuery.trim()) return;

    setIsSearching(true);
    try {
      const response = await axios.post(`${API_BASE}/search`, {
        query: searchQuery,
        top_k: 10
      });
      setSearchResults(response.data.results);
    } catch (error) {
      console.error('Error searching:', error);
      alert('Error searching verses. Please try again.');
    } finally {
      setIsSearching(false);
    }
  };

  const fetchMoralEvolution = async () => {
    setLoading(true);
    try {
      const [evolutionResponse, comparisonResponse, similarityResponse] = await Promise.all([
        axios.get(`${API_BASE}/moral-evolution`),
        axios.get(`${API_BASE}/testament-comparison`),
        axios.get(`${API_BASE}/category-similarity`)
      ]);
      
      setMoralEvolution(evolutionResponse.data);
      setTestamentComparison(comparisonResponse.data);
      setCategorySimilarity(similarityResponse.data);
    } catch (error) {
      console.error('Error fetching moral evolution:', error);
    } finally {
      setLoading(false);
    }
  };

  const createMoralEvolutionPlot = () => {
    if (!moralEvolution) return null;

    const books = moralEvolution.books;
    const bookNames = books.map(book => book.book);
    
    // Create traces for key moral dimensions
    const dimensions = ['love', 'justice', 'mercy', 'grace', 'law'];
    const colors = {
      love: '#e91e63',
      justice: '#ff9800', 
      mercy: '#4caf50',
      grace: '#9c27b0',
      law: '#f44336'
    };

    const traces = dimensions.map(dim => ({
      x: bookNames,
      y: books.map(book => book.moral_dimensions[dim] || 0),
      type: 'scatter',
      mode: 'lines+markers',
      name: dim.charAt(0).toUpperCase() + dim.slice(1),
      line: { color: colors[dim], width: 3 },
      marker: { size: 8 }
    }));

    return (
      <Plot
        data={traces}
        layout={{
          title: {
            text: 'Bible Moral Evolution by Book',
            font: { size: 20 }
          },
          xaxis: { 
            title: 'Books (Biblical Order)',
            tickangle: -45,
            tickfont: { size: 10 },
            range: [-0.5, Math.min(bookNames.length - 0.5, 20)]
          },
          yaxis: { title: 'Moral Dimension Score' },
          height: 600,
          hovermode: 'x unified',
          dragmode: 'pan'
        }}
        style={{ width: '100%' }}
        config={{ 
          responsive: true,
          scrollZoom: true,
          displayModeBar: true,
          modeBarButtonsToAdd: ['pan2d', 'zoomIn2d', 'zoomOut2d', 'resetScale2d']
        }}
      />
    );
  };
  
  const compareGroups = async () => {
    setIsComparing(true);
    try {
      const response = await axios.post(`${API_BASE}/category-groups-similarity`, {
        group1: group1Selected,
        group2: group2Selected
      });
      setGroupComparison(response.data);
    } catch (error) {
      console.error('Error comparing groups:', error);
      alert('Error comparing groups. Please try again.');
    } finally {
      setIsComparing(false);
    }
  };

  const createCategorySimilarityPlot = () => {
    if (!categorySimilarity) return null;

    const categories = categorySimilarity.categories;
    const matrix = [];
    const text = [];
    
    // Build matrix for heatmap
    for (let i = 0; i < categories.length; i++) {
      const row = [];
      const textRow = [];
      for (let j = 0; j < categories.length; j++) {
        const value = categorySimilarity.similarity_matrix[categories[i]][categories[j]];
        row.push(value || 0);
        textRow.push(value ? value.toFixed(3) : 'N/A');
      }
      matrix.push(row);
      text.push(textRow);
    }

    const data = [{
      type: 'heatmap',
      x: categories,
      y: categories,
      z: matrix,
      text: text,
      texttemplate: '%{text}',
      colorscale: [
        [0, '#3b82f6'],     // Blue
        [0.5, '#10b981'],   // Green  
        [0.8, '#f59e0b'],   // Amber
        [1, '#ef4444']      // Red
      ],
      reversescale: true,
      showscale: true,
      colorbar: {
        title: 'Similarity',
        titleside: 'right'
      }
    }];

    return (
      <Plot
        data={data}
        layout={{
          title: {
            text: 'Cosine Similarity Between Biblical Categories',
            font: { size: 18 }
          },
          xaxis: { 
            title: '',
            tickangle: -45,
            side: 'bottom'
          },
          yaxis: { 
            title: '',
            autorange: 'reversed'
          },
          height: 600,
          annotations: []
        }}
        style={{ width: '100%' }}
        config={{ responsive: true }}
      />
    );
  };

  const createTestamentComparisonPlot = () => {
    if (!testamentComparison || !testamentComparison.OT || !testamentComparison.NT) return null;

    const dimensions = ['love', 'mercy', 'justice', 'law', 'grace', 'forgiveness'];
    const otValues = dimensions.map(dim => testamentComparison.OT.moral_dimensions[dim] || 0);
    const ntValues = dimensions.map(dim => testamentComparison.NT.moral_dimensions[dim] || 0);

    const data = [
      {
        x: dimensions,
        y: otValues,
        type: 'bar',
        name: 'Old Testament',
        marker: { color: '#ff9800' }
      },
      {
        x: dimensions,
        y: ntValues,
        type: 'bar',
        name: 'New Testament',
        marker: { color: '#2196f3' }
      }
    ];

    return (
      <Plot
        data={data}
        layout={{
          title: {
            text: 'Old Testament vs New Testament Moral Emphasis',
            font: { size: 20 }
          },
          xaxis: { title: 'Moral Dimensions' },
          yaxis: { title: 'Average Score' },
          barmode: 'group',
          height: 500
        }}
        style={{ width: '100%' }}
        config={{ responsive: true }}
      />
    );
  };

  const renderSearchTab = () => (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
        <h2 className="text-2xl font-bold text-gray-800 mb-4 flex items-center">
          <Search className="mr-2" />
          Find Bible Verses That Match Your Beliefs
        </h2>
        
        {systemStats && (
          <div className="bg-blue-50 p-4 rounded-lg mb-6">
            <p className="text-blue-800">
              <strong>Complete Bible Search:</strong> {systemStats.total_verses.toLocaleString()} verses • 
              {systemStats.total_books} books • {systemStats.completeness_percent.toFixed(1)}% ready
            </p>
          </div>
        )}

        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Enter your belief or moral principle:
            </label>
            <textarea
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Example: I believe we should help those who cannot help themselves and speak up for those who have no voice. True compassion means taking action, not just feeling sympathy."
              className="w-full h-32 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
            />
          </div>
          
          <button
            onClick={handleSearch}
            disabled={isSearching || !searchQuery.trim()}
            className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center justify-center"
          >
            {isSearching ? (
              <>
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                Searching {systemStats?.total_verses.toLocaleString()} verses...
              </>
            ) : (
              <>
                <Search className="mr-2 h-4 w-4" />
                Find Matching Verses
              </>
            )}
          </button>
        </div>
      </div>

      {searchResults.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-800 mb-4">
            Most Similar Verses ({searchResults.length} found)
          </h3>
          
          <div className="space-y-4">
            {searchResults.map((result, index) => (
              <div key={index} className="border-l-4 border-blue-500 pl-4 py-3 bg-gray-50 rounded-r-lg">
                <div className="flex justify-between items-start mb-2">
                  <div className="flex items-center space-x-2">
                    <span className="font-bold text-blue-600">{result.reference}</span>
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      result.testament === 'NT' ? 'bg-blue-100 text-blue-800' : 'bg-orange-100 text-orange-800'
                    }`}>
                      {result.testament === 'NT' ? 'New Testament' : 'Old Testament'}
                    </span>
                  </div>
                  <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-bold">
                    {(result.similarity * 100).toFixed(0)}% match
                  </span>
                </div>
                
                <p className="text-gray-700 italic text-lg leading-relaxed mb-3">
                  "{result.text}"
                </p>
                
                {result.moral_dimensions && (
                  <div className="flex space-x-4 text-sm text-gray-600">
                    <span>Love: {(result.moral_dimensions.love * 100).toFixed(1)}%</span>
                    <span>Justice: {(result.moral_dimensions.justice * 100).toFixed(1)}%</span>
                    <span>Mercy: {(result.moral_dimensions.mercy * 100).toFixed(1)}%</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );

  const renderEvolutionTab = () => {
    if (!moralEvolution) {
      return (
        <div className="max-w-6xl mx-auto">
          <div className="bg-white rounded-lg shadow-lg p-6 text-center">
            <h2 className="text-2xl font-bold text-gray-800 mb-4 flex items-center justify-center">
              <BarChart3 className="mr-2" />
              Bible Moral Evolution Analysis
            </h2>
            <p className="text-gray-600 mb-6">
              Explore how moral dimensions evolved across biblical history
            </p>
            <button
              onClick={fetchMoralEvolution}
              disabled={loading}
              className="bg-purple-600 text-white py-3 px-6 rounded-lg hover:bg-purple-700 disabled:bg-gray-400"
            >
              {loading ? 'Loading...' : 'Load Moral Evolution Data'}
            </button>
          </div>
        </div>
      );
    }

    return (
      <div className="max-w-6xl mx-auto space-y-6">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-4 flex items-center">
            <BarChart3 className="mr-2" />
            Moral Evolution Through Biblical History
          </h2>
          {createMoralEvolutionPlot()}
        </div>

        {testamentComparison && (
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
              <Scale className="mr-2" />
              Testament Comparison
            </h3>
            {createTestamentComparisonPlot()}
            
            {testamentComparison.changes && (
              <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-green-50 p-4 rounded-lg">
                  <h4 className="font-bold text-green-800 flex items-center">
                    <Heart className="mr-1 h-4 w-4" />
                    Love Increase
                  </h4>
                  <p className="text-green-700">
                    {testamentComparison.changes.love.percent_change.toFixed(0)}% increase from OT to NT
                  </p>
                </div>
                
                <div className="bg-purple-50 p-4 rounded-lg">
                  <h4 className="font-bold text-purple-800 flex items-center">
                    <Sparkles className="mr-1 h-4 w-4" />
                    Grace Emergence
                  </h4>
                  <p className="text-purple-700">
                    {testamentComparison.changes.grace.percent_change > 1000 ? '∞' : testamentComparison.changes.grace.percent_change.toFixed(0)}% increase
                  </p>
                </div>
                
                <div className="bg-orange-50 p-4 rounded-lg">
                  <h4 className="font-bold text-orange-800 flex items-center">
                    <Scale className="mr-1 h-4 w-4" />
                    Justice Change
                  </h4>
                  <p className="text-orange-700">
                    {testamentComparison.changes.justice.percent_change.toFixed(0)}% change from OT to NT
                  </p>
                </div>
              </div>
            )}
          </div>
        )}
        
        {categorySimilarity && (
          <>
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
                <BookOpen className="mr-2" />
                Biblical Category Similarity Matrix
              </h3>
              <p className="text-gray-600 mb-4">
                Cosine similarity between major biblical categories (0 = unrelated, 1 = identical)
              </p>
              {createCategorySimilarityPlot()}
            </div>
            
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
                <Scale className="mr-2" />
                Interactive Category Comparison
              </h3>
              <p className="text-gray-600 mb-4">
                Select categories to compare. You can select multiple categories for each group to compare their average similarity.
              </p>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
                <div>
                  <h4 className="font-semibold text-gray-700 mb-3">Group 1</h4>
                  <div className="space-y-2">
                    {categorySimilarity.categories.map(cat => (
                      <label key={cat} className="flex items-center space-x-2 p-2 hover:bg-gray-50 rounded">
                        <input
                          type="checkbox"
                          checked={group1Selected.includes(cat)}
                          onChange={(e) => {
                            if (e.target.checked) {
                              setGroup1Selected([...group1Selected, cat]);
                            } else {
                              setGroup1Selected(group1Selected.filter(c => c !== cat));
                            }
                          }}
                          className="h-4 w-4 text-blue-600 rounded"
                        />
                        <span className="text-gray-700">{cat}</span>
                      </label>
                    ))}
                  </div>
                  {group1Selected.length > 0 && (
                    <div className="mt-3 p-2 bg-blue-50 rounded">
                      <p className="text-sm text-blue-700">
                        Selected: {group1Selected.join(', ')}
                      </p>
                    </div>
                  )}
                </div>
                
                <div>
                  <h4 className="font-semibold text-gray-700 mb-3">Group 2</h4>
                  <div className="space-y-2">
                    {categorySimilarity.categories.map(cat => (
                      <label key={cat} className="flex items-center space-x-2 p-2 hover:bg-gray-50 rounded">
                        <input
                          type="checkbox"
                          checked={group2Selected.includes(cat)}
                          onChange={(e) => {
                            if (e.target.checked) {
                              setGroup2Selected([...group2Selected, cat]);
                            } else {
                              setGroup2Selected(group2Selected.filter(c => c !== cat));
                            }
                          }}
                          className="h-4 w-4 text-purple-600 rounded"
                        />
                        <span className="text-gray-700">{cat}</span>
                      </label>
                    ))}
                  </div>
                  {group2Selected.length > 0 && (
                    <div className="mt-3 p-2 bg-purple-50 rounded">
                      <p className="text-sm text-purple-700">
                        Selected: {group2Selected.join(', ')}
                      </p>
                    </div>
                  )}
                </div>
              </div>
              
              <button
                onClick={compareGroups}
                disabled={group1Selected.length === 0 || group2Selected.length === 0 || isComparing}
                className="w-full bg-gradient-to-r from-blue-600 to-purple-600 text-white py-3 px-6 rounded-lg hover:from-blue-700 hover:to-purple-700 disabled:from-gray-400 disabled:to-gray-400 disabled:cursor-not-allowed flex items-center justify-center"
              >
                {isComparing ? (
                  <>
                    <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                    Comparing...
                  </>
                ) : (
                  <>
                    <Scale className="mr-2 h-4 w-4" />
                    Compare Selected Groups
                  </>
                )}
              </button>
              
              {groupComparison && (
                <div className="mt-6 p-6 bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg">
                  <h5 className="font-bold text-gray-800 mb-2">Comparison Result</h5>
                  <div className="text-center">
                    <div className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-purple-600">
                      {(groupComparison.similarity * 100).toFixed(1)}%
                    </div>
                    <p className="text-gray-600 mt-2">
                      Similarity between {groupComparison.group1.join(' + ')} and {groupComparison.group2.join(' + ')}
                    </p>
                  </div>
                </div>
              )}
            </div>
          </>
        )}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-4">
            🕊️ GoodWords: Bible Moral Evolution
          </h1>
          <p className="text-xl text-gray-600">
            Discover moral wisdom across biblical history through AI-powered analysis
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="flex justify-center mb-8">
          <div className="bg-white rounded-lg shadow-lg p-1 flex">
            <button
              onClick={() => setActiveTab('search')}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeTab === 'search' 
                  ? 'bg-blue-600 text-white' 
                  : 'text-gray-600 hover:text-blue-600'
              }`}
            >
              <Search className="inline mr-2 h-4 w-4" />
              Belief Matcher
            </button>
            <button
              onClick={() => setActiveTab('evolution')}
              className={`px-6 py-3 rounded-lg font-medium transition-colors ${
                activeTab === 'evolution' 
                  ? 'bg-purple-600 text-white' 
                  : 'text-gray-600 hover:text-purple-600'
              }`}
            >
              <BarChart3 className="inline mr-2 h-4 w-4" />
              Moral Evolution
            </button>
          </div>
        </div>

        {/* Tab Content */}
        {activeTab === 'search' && renderSearchTab()}
        {activeTab === 'evolution' && renderEvolutionTab()}
        
        {/* Instructions for scrolling */}
        {activeTab === 'evolution' && moralEvolution && (
          <div className="text-center mt-4 text-gray-600">
            <p className="text-sm">
              💡 Tip: Use mouse wheel to zoom in/out. Click and drag to pan through all 66 books.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;