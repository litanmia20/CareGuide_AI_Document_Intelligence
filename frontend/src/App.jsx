import { useEffect, useState } from 'react'
import {
  LayoutDashboard, FileText, Upload, Search, RefreshCw,
  CheckCircle, AlertCircle, Clock, Eye, Pencil, X,
  FileUp, Activity, Save, History, Menu
} from 'lucide-react'
import './App.css'

const API = '/api/v1/documents'

function App() {
  const [documents, setDocuments] = useState([])
  const [selected, setSelected] = useState(null)
  const [history, setHistory] = useState([])
  const [search, setSearch] = useState('')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [editData, setEditData] = useState({})
  const [showEdit, setShowEdit] = useState(false)

  async function loadDocuments(keyword = '') {
    try {
      const url = keyword
        ? `${API}/search?keyword=${encodeURIComponent(keyword)}`
        : API
      const response = await fetch(url)
      const data = await response.json()
      setDocuments(Array.isArray(data) ? data : data.documents || [])
    } catch {
      setMessage('Backend connection failed. Check server on port 8001.')
    }
  }

  useEffect(() => { loadDocuments() }, [])

  async function uploadDocument(e) {
    e.preventDefault()
    if (!file) return setMessage('Please select a document.')

    setLoading(true)
    setMessage('Uploading and processing document...')

    try {
      const form = new FormData()
      form.append('file', file)
      const response = await fetch(`${API}/upload`, {
        method: 'POST',
        body: form
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail?.error || data.detail || 'Upload failed')
      setMessage('Document processed successfully.')
      setFile(null)
      e.target.reset()
      await loadDocuments()
    } catch (error) {
      setMessage(String(error.message))
      await loadDocuments()
    } finally {
      setLoading(false)
    }
  }

  async function openDocument(id) {
    try {
      const [docRes, historyRes] = await Promise.all([
        fetch(`${API}/${id}`),
        fetch(`${API}/${id}/history`)
      ])
      if (!docRes.ok) throw new Error('Document could not be loaded.')
      const doc = await docRes.json()
      const hist = await historyRes.json()
      setSelected(doc)
      setHistory(Array.isArray(hist) ? hist : hist.history || [])
      setEditData(doc.invoice_data || {})
      setShowEdit(false)
    } catch (error) {
      setMessage(error.message)
    }
  }

  async function saveCorrection() {
    setLoading(true)
    try {
      const response = await fetch(`${API}/${selected.id}/correction`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ invoice_data: editData })
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'Correction failed')
      setMessage('Invoice correction saved.')
      setShowEdit(false)
      await openDocument(selected.id)
      await loadDocuments()
    } catch (error) {
      setMessage(String(error.message))
    } finally {
      setLoading(false)
    }
  }

  async function reprocess(id) {
    setLoading(true)
    try {
      const response = await fetch(`${API}/${id}/reprocess`, { method: 'POST' })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail?.error || data.detail || 'Reprocessing failed')
      setMessage('Document reprocessed successfully.')
      await loadDocuments()
      await openDocument(id)
    } catch (error) {
      setMessage(String(error.message))
      await loadDocuments()
    } finally {
      setLoading(false)
    }
  }

  const completed = documents.filter(d => d.status === 'completed').length
  const failed = documents.filter(d => d.status === 'failed').length

  function field(name, value) {
    return (
      <div className="field" key={name}>
        <label>{name.replaceAll('_', ' ')}</label>
        {showEdit ? (
          <input
            value={value ?? ''}
            onChange={e => setEditData({
              ...editData,
              [name]: e.target.value
            })}
          />
        ) : <div className="field-value">{value ?? '—'}</div>}
      </div>
    )
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand"><div className="brand-icon">CG</div>
          <div><strong>CareGuide</strong><small>Document Intelligence</small></div>
        </div>
        <div className="nav-label">WORKSPACE</div>
        <div className="nav-item active"><LayoutDashboard size={18}/> Dashboard</div>
        <div className="nav-item"><FileText size={18}/> Documents</div>
        <div className="nav-item"><Activity size={18}/> Processing</div>
        <div className="sidebar-bottom">AI-powered invoice management<br/><small>CareGuide AI v1.0</small></div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div><span className="breadcrumb">Workspace /</span> Dashboard</div>
          <div className="online"><span/> Backend connected</div>
        </header>

        <section className="content">
          <div className="page-heading">
            <div><h1>Document Dashboard</h1>
              <p>Manage, extract and validate your invoice documents.</p></div>
            <div className="version">CARE GUIDE AI · MVP</div>
          </div>

          {message && <div className="notice">
            <AlertCircle size={17}/><span>{message}</span>
            <button onClick={() => setMessage('')}><X size={16}/></button>
          </div>}

          <div className="stats">
            <div className="stat-card"><div className="stat-icon blue"><FileText/></div>
              <span>Total documents</span><strong>{documents.length}</strong></div>
            <div className="stat-card"><div className="stat-icon green"><CheckCircle/></div>
              <span>Completed</span><strong>{completed}</strong></div>
            <div className="stat-card"><div className="stat-icon red"><AlertCircle/></div>
              <span>Failed</span><strong>{failed}</strong></div>
            <div className="stat-card"><div className="stat-icon orange"><Clock/></div>
              <span>Needs attention</span><strong>{failed}</strong></div>
          </div>

          <div className="panel upload-panel">
            <div className="panel-title"><div><Upload size={19}/><h2>Upload invoice</h2></div></div>
            <form onSubmit={uploadDocument} className="upload-form">
              <label className="dropzone">
                <FileUp size={30}/>
                <strong>{file ? file.name : 'Choose an invoice document'}</strong>
                <span>PDF, JPG, PNG, TIFF, XLSX, XLS or CSV · Max 25 MB</span>
                <input type="file" accept=".pdf,.jpg,.jpeg,.png,.tiff,.tif,.xlsx,.xls,.csv"
                  onChange={e => setFile(e.target.files[0])}/>
              </label>
              <button className="primary" disabled={loading || !file}>
                <Upload size={17}/> {loading ? 'Processing...' : 'Upload & Process'}
              </button>
            </form>
          </div>

          <div className="panel">
            <div className="panel-title list-heading">
              <div><FileText size={19}/><h2>Recent documents</h2></div>
              <button className="refresh" onClick={() => loadDocuments()}><RefreshCw size={16}/> Refresh</button>
            </div>
            <div className="searchbox"><Search size={18}/>
              <input placeholder="Search documents..." value={search}
                onChange={e => {setSearch(e.target.value); loadDocuments(e.target.value)}}/>
            </div>
            <div className="table-wrap">
              <table>
                <thead><tr><th>Document</th><th>Status</th><th>Invoice number</th><th>Total</th><th>Action</th></tr></thead>
                <tbody>
                  {documents.map(doc => <tr key={doc.id}>
                    <td><div className="doc-name"><FileText size={19}/><div>
                      <strong>{doc.filename}</strong><small>{doc.id.slice(0, 13)}...</small>
                    </div></div></td>
                    <td><span className={`status ${doc.status}`}>{doc.status}</span></td>
                    <td>{doc.invoice_data?.invoice_number || '—'}</td>
                    <td>{doc.invoice_data?.total != null
                      ? `${doc.invoice_data.currency || ''} ${doc.invoice_data.total}` : '—'}</td>
                    <td><button className="icon-btn" onClick={() => openDocument(doc.id)}><Eye size={17}/></button></td>
                  </tr>)}
                  {!documents.length && <tr><td colSpan="5" className="empty">No documents found.</td></tr>}
                </tbody>
              </table>
            </div>
          </div>
        </section>
      </main>

      {selected && <div className="modal-backdrop" onClick={() => setSelected(null)}>
        <div className="modal" onClick={e => e.stopPropagation()}>
          <div className="modal-header"><div><h2>Invoice details</h2>
            <small>{selected.filename}</small></div>
            <button className="icon-btn" onClick={() => setSelected(null)}><X/></button>
          </div>
          <div className="modal-body">
            <div className="detail-status">Status: <span className={`status ${selected.status}`}>{selected.status}</span></div>
            <div className="fields">
              {Object.entries(editData).filter(([k,v]) =>
                !['line_items','uncertain_fields'].includes(k) && (typeof v !== 'object' || v === null)
              ).map(([k,v]) => field(k,v))}
            </div>
            {editData.line_items && <div className="line-items">
              <h3>Line items</h3>
              <pre>{JSON.stringify(editData.line_items, null, 2)}</pre>
            </div>}
            {selected.validation_result && <div className="validation">
              <strong>Validation result</strong>
              <p>{selected.validation_result.is_valid ? 'Valid invoice' :
                (selected.validation_result.errors || []).join(', ') ||
                selected.validation_result.error || 'Review required'}</p>
            </div>}
            <div className="modal-actions">
              {showEdit ? <>
                <button className="primary" onClick={saveCorrection} disabled={loading}><Save size={16}/> Save correction</button>
                <button className="secondary" onClick={() => setShowEdit(false)}>Cancel</button>
              </> : <>
                <button className="primary" onClick={() => setShowEdit(true)}><Pencil size={16}/> Edit invoice</button>
                {selected.status === 'failed' && <button className="secondary" onClick={() => reprocess(selected.id)} disabled={loading}><RefreshCw size={16}/> Reprocess</button>}
              </>}
            </div>
            <div className="history">
              <h3><History size={17}/> Processing history</h3>
              {history.map((item,i) => <div className="history-item" key={i}>
                <strong>{item.action}</strong><small>{item.created_at}</small>
                <p>{item.details}</p>
              </div>)}
              {!history.length && <p>No history available.</p>}
            </div>
          </div>
        </div>
      </div>}
    </div>
  )
}

export default App
