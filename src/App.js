import React, { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  // Dark mode toggle state
  const [darkMode, setDarkMode] = useState(true);

  // File upload and Q&A states
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [uploadStatus, setUploadStatus] = useState('');
  const [loading, setLoading] = useState(false);

  // Toggle dark mode handler
  const toggleDarkMode = () => setDarkMode(!darkMode);

  // Handle file input change
  const handleFileChange = (e) => {
    setFile(e.target.files[0]);
    setUploadStatus('');
    setAnswer('');
  };

  // Handle file upload
  const handleUpload = async () => {
    if (!file) return alert("Please select a file.");

    const formData = new FormData();
    formData.append('file', file);

    try {
      setUploadStatus('Uploading...');
      const res = await axios.post('http://localhost:8000/upload/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setUploadStatus(res.data.message || 'Upload successful!');
    } catch (err) {
      console.error(err);
      setUploadStatus('Upload failed.');
    }
  };

  // Handle question query
  const handleQuery = async () => {
    if (!question) return;

    try {
      setLoading(true);
      setAnswer('');
      const res = await axios.post('http://localhost:8000/query/', {
        question,
      });
      setAnswer(res.data.answer || 'No answer returned.');
    } catch (err) {
      console.error(err);
      setAnswer('Error fetching answer.');
    } finally {
      setLoading(false);
    }
  };

  // Handle refresh button click
  const handleRefresh = () => {
    window.location.reload();
  };

  return (
    <div className={darkMode ? 'dark' : 'light'}>

      <div className="App">
        <h1>📄 Gemini Doc Chat</h1>

        {/* File upload section */}
        <div>
          <input
            type="file"
            accept=".txt,.pdf"
            onChange={handleFileChange}
          />
          <button onClick={handleUpload} style={{ marginLeft: '10px' }}>
            Upload Document
          </button>
          <p>{uploadStatus}</p>
        </div>

        {/* Question input and buttons */}
        <div style={{ marginTop: '20px', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <input
            type="text"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about the document"
            disabled={loading}
            style={{ flexGrow: 1, minWidth: '0' }}  // input grows to fill available space
          />
          <button
            onClick={handleQuery}
            disabled={loading}
          >
            Ask
          </button>
          <button
            onClick={handleRefresh}
            disabled={loading}
          >
            Refresh
          </button> 
      </div>


        {/* Loading indicator */}
        {loading && <p style={{ marginTop: '10px' }}>Loading...</p>}

        {/* Answer display */}
        {answer && !loading && (
          <div style={{ marginTop: '30px' }}>
            <h3>Answer:</h3>
            <p>{answer}</p>
          </div>
        )}
      </div>

      <div className="toggle-container">
        <div className="toggle-switch" style={{ marginBottom: '100px' }}>
          <input
            type="checkbox"
            id="darkModeToggle"
            checked={darkMode}
            onChange={toggleDarkMode}
          />
          <label htmlFor="darkModeToggle">Toggle Dark Mode</label>
        </div>
      </div>
    </div>
  );
}

export default App;
