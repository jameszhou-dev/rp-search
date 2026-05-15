import { useState, useRef } from 'react'

function FileUpload({ onFileSelect }) {
  const [dragover, setDragover] = useState(false)
  const uploadAreaRef = useRef(null)

  const handleDragOver = (e) => {
    e.preventDefault()
    setDragover(true)
  }

  const handleDragLeave = () => {
    setDragover(false)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragover(false)
    const files = e.dataTransfer.files
    if (files.length > 0) {
      onFileSelect(files[0])
    }
  }

  return (
    <div
      ref={uploadAreaRef}
      className={`upload-area ${dragover ? 'dragover' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={() => document.querySelector('input[type="file"]')?.click()}
    >
      <div className="upload-icon">📁</div>
      <div className="upload-text">Drag and drop your PDF here</div>
      <div className="upload-subtext">or click to select a file</div>
    </div>
  )
}

export default FileUpload
