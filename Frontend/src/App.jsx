import { useState } from 'react'
import './App.css'

function App() {
  const [url, setUrl] = useState('') // Store the input URL
  const [result, setResult] = useState(null) // Store the data from Python

  const handleScrape = async () => {
    const response = await fetch("http://127.0.0.1:8000/get-post-data", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: url }), // Sending URL to Python
    });
    const data = await response.json();
    setResult(data);
  }

  return (
    <div className="App">
      <h1>Instagram Scraper</h1>
      <input 
        type="text" 
        placeholder="Paste Instagram Link " 
        value={url}
        onChange={(e) => setUrl(e.target.value)}
      />
      <button onClick={handleScrape}>Fetch Data</button>

      {result && result.error && (
        <div className="error" style={{ color: 'red', marginTop: '20px' }}>
          <h3>❌ Error</h3>
          <p>{result.error}</p>
        </div>
      )}

      {result && !result.error && (
  <div className="card" style={{ textAlign: 'left', marginTop: '20px' }}>
    <h3>📊 Full Metrics</h3>
    <hr />
    <p><strong>Username:</strong> {result.username} {result.is_verified ? '✅' : ''}</p>
    <p><strong>Full Name:</strong> {result.full_name}</p>
    <p><strong>Followers:</strong> {result.followers.toLocaleString()}</p>
    <p><strong>Following:</strong> {result.following.toLocaleString()}</p>
    <p><strong>Total Posts:</strong> {result.total_posts}</p>
    <p><strong>Post Likes:</strong> {result.likes}</p>
    <p><strong>Post Comments:</strong> {result.comments_count}</p>
    <p><strong>Media Type:</strong> {result.media_type}</p>
    <p><strong>Caption:</strong> {result.caption}...</p>
  </div>
)}
    </div>
  )
}

export default App