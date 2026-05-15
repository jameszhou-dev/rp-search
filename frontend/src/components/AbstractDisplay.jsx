function AbstractDisplay({ abstract }) {
  return (
    <div className="result-section">
      <div className="result-title">Extracted Abstract</div>
      <div className="abstract-box">{abstract}</div>
    </div>
  )
}

export default AbstractDisplay
