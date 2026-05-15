import { useState, useRef } from 'react'
import FileUpload from './components/FileUpload'
import AbstractDisplay from './components/AbstractDisplay'
import './App.css'

function App() {
  const [file, setFile] = useState(null)
  const [abstract, setAbstract] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const fileInputRef = useRef(null)

  const handleFileSelect = (selectedFile) => {
    if (selectedFile && selectedFile.type === 'application/pdf') {
      setFile(selectedFile)
      setError(null)
    } else {
      setError('Please select a valid PDF file')
    }
  }

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!file) return

    setLoading(true)
    setError(null)
    setAbstract(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('/extract', {
        method: 'POST',
        body: formData
      })

      const data = await response.json()

      if (data.success) {
        setAbstract(data.abstract)
      } else {
        setError(data.error || 'Failed to extract abstract')
      }
    } catch (err) {
      setError('Error: ' + err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>📄 PDF Abstract Extractor</h1>
      <p className="subtitle">Upload a research paper PDF to extract its abstract</p>

      <form onSubmit={handleUpload}>
        <FileUpload onFileSelect={handleFileSelect} />

        {file && (
          <div className="file-info">
            File: <strong>{file.name}</strong>
          </div>
        )}

        <div className="button-group">
          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
          >
            Choose File
          </button>
          <button
            type="submit"
            disabled={!file || loading}
          >
            {loading ? 'Extracting...' : 'Extract Abstract'}
          </button>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf"
          onChange={(e) => handleFileSelect(e.target.files?.[0])}
        />
      </form>

      {loading && (
        <div className="loading">
          <div className="spinner"></div>
          <div className="loading-text">Extracting abstract...</div>
        </div>
      )}

      {abstract && <AbstractDisplay abstract={abstract} />}

      {error && <div className="error">{error}</div>}
    </div>
  )
}

export default App
