import { useState, useEffect } from 'react'

const SERVICE1_URL = 'http://localhost:8000'
const SERVICE2_URL = 'http://localhost:8001'

function App() {
  const [service1Data, setService1Data] = useState([])
  const [service2Data, setService2Data] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')
  const [editingItem, setEditingItem] = useState(null)
  const [editForm, setEditForm] = useState({ token: '', payload: '' })
  const [serviceType, setServiceType] = useState(null) // 'service1' or 'service2'

  const fetchService1Data = async () => {
    try {
      const response = await fetch(`${SERVICE1_URL}/data`)
      if (response.ok) {
        const data = await response.json()
        setService1Data(data)
      }
    } catch (error) {
      console.error('Error fetching Service 1 data:', error)
    }
  }

  const fetchService2Data = async () => {
    try {
      const response = await fetch(`${SERVICE2_URL}/data`)
      if (response.ok) {
        const data = await response.json()
        setService2Data(data)
      }
    } catch (error) {
      console.error('Error fetching Service 2 data:', error)
    }
  }

  const fetchAllData = async () => {
    await Promise.all([fetchService1Data(), fetchService2Data()])
  }

  useEffect(() => {
    fetchAllData()
    // Auto-refresh every 10 seconds
    const interval = setInterval(fetchAllData, 10000)
    return () => clearInterval(interval)
  }, [])

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    if (!file.name.endsWith('.exe')) {
      setUploadStatus('Error: Please upload a .exe file')
      setTimeout(() => setUploadStatus(''), 3000)
      return
    }

    setLoading(true)
    setUploadStatus('Uploading...')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch(`${SERVICE1_URL}/upload`, {
        method: 'POST',
        body: formData,
      })

      if (response.ok) {
        const result = await response.json()
        setUploadStatus(`Success! Found ${result.tokens_found} token(s)`)
        await fetchAllData()
        event.target.value = ''
        setTimeout(() => setUploadStatus(''), 3000)
      } else {
        const error = await response.json()
        setUploadStatus(`Error: ${error.detail || 'Upload failed'}`)
        setTimeout(() => setUploadStatus(''), 3000)
      }
    } catch (error) {
      setUploadStatus(`Error: ${error.message}`)
      setTimeout(() => setUploadStatus(''), 3000)
    } finally {
      setLoading(false)
    }
  }

  const handleEdit = (item, service) => {
    setEditingItem(item.id)
    setServiceType(service)
    setEditForm({ token: item.token, payload: item.payload })
  }

  const handleCancelEdit = () => {
    setEditingItem(null)
    setServiceType(null)
    setEditForm({ token: '', payload: '' })
  }

  const handleUpdate = async () => {
    if (!editingItem || !serviceType) {
      console.error('Missing editingItem or serviceType', { editingItem, serviceType })
      return
    }

    const url = serviceType === 'service1' 
      ? `${SERVICE1_URL}/data/${editingItem}`
      : `${SERVICE2_URL}/data/${editingItem}`

    console.log('Updating:', { url, serviceType, editingItem, editForm })

    try {
      const response = await fetch(url, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          token: editForm.token,
          payload: editForm.payload,
        }),
      })

      console.log('Update response:', { status: response.status, statusText: response.statusText })

      if (response.ok) {
        const updatedData = await response.json()
        console.log('Update successful:', updatedData)
        await fetchAllData()
        handleCancelEdit()
        setUploadStatus(`${serviceType === 'service1' ? 'Service 1 data' : 'Service 2 data'} updated successfully`)
        setTimeout(() => setUploadStatus(''), 3000)
      } else {
        const errorText = await response.text()
        let errorDetail = 'Update failed'
        try {
          const errorJson = JSON.parse(errorText)
          errorDetail = errorJson.detail || errorDetail
        } catch (e) {
          errorDetail = errorText || `HTTP ${response.status}: ${response.statusText}`
        }
        console.error('Update failed:', { status: response.status, errorDetail })
        setUploadStatus(`Error: ${errorDetail}`)
        setTimeout(() => setUploadStatus(''), 5000)
      }
    } catch (error) {
      console.error('Update error:', error)
      setUploadStatus(`Error: ${error.message}`)
      setTimeout(() => setUploadStatus(''), 5000)
    }
  }

  const handleDelete = async (id, service) => {
    if (!confirm(`Are you sure you want to delete this item from ${service === 'service1' ? 'Service 1' : 'Service 2'}?`)) {
      return
    }

    const url = service === 'service1'
      ? `${SERVICE1_URL}/data/${id}`
      : `${SERVICE2_URL}/data/${id}`

    try {
      const response = await fetch(url, {
        method: 'DELETE',
      })

      if (response.ok) {
        await fetchAllData()
        setUploadStatus(`${service === 'service1' ? 'Service 1 data' : 'Service 2 data'} deleted successfully`)
        setTimeout(() => setUploadStatus(''), 3000)
      } else {
        const error = await response.json()
        setUploadStatus(`Error: ${error.detail || 'Delete failed'}`)
        setTimeout(() => setUploadStatus(''), 3000)
      }
    } catch (error) {
      setUploadStatus(`Error: ${error.message}`)
      setTimeout(() => setUploadStatus(''), 3000)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-white mb-2 bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            Limbic Project Dashboard
          </h1>
          <p className="text-gray-300 text-sm">Manage your data across services</p>
        </div>

        {/* Data Panels */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Service 1 Panel */}
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 border border-blue-500/30">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-base font-bold text-blue-400 mb-1">Service 1 Data</h2>
                <p className="text-gray-300 text-xs">{service1Data.length} item(s)</p>
              </div>
              <div className="w-10 h-10 bg-blue-500/20 rounded-full flex items-center justify-center">
                <span className="text-base">🔍</span>
              </div>
            </div>
            <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
              {service1Data.length === 0 ? (
                <div className="text-center py-12">
                  <p className="text-gray-400 text-sm">No data yet</p>
                  <p className="text-gray-500 text-xs mt-2">Upload a file to get started</p>
                </div>
              ) : (
                service1Data.map((scan) => (
                  <div key={scan.id} className="bg-white/5 rounded-xl p-4 border border-blue-500/20 hover:border-blue-500/50 transition-all hover:bg-white/10">
                    {editingItem === scan.id && serviceType === 'service1' ? (
                      <div className="space-y-3">
                        <div>
                          <label className="block text-xs font-medium text-blue-300 mb-1">Token</label>
                          <textarea
                            value={editForm.token}
                            onChange={(e) => setEditForm({ ...editForm, token: e.target.value })}
                            className="w-full bg-white/10 border border-blue-500/30 rounded-lg px-2 py-1 text-white text-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
                            rows="2"
                          />
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-blue-300 mb-1">Payload</label>
                          <input
                            type="text"
                            value={editForm.payload}
                            onChange={(e) => setEditForm({ ...editForm, payload: e.target.value })}
                            className="w-full bg-white/10 border border-blue-500/30 rounded-lg px-2 py-1 text-white text-xs focus:outline-none focus:ring-2 focus:ring-blue-500"
                          />
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={handleUpdate}
                            className="flex-1 bg-green-500 hover:bg-green-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
                          >
                            Save
                          </button>
                          <button
                            onClick={handleCancelEdit}
                            className="flex-1 bg-gray-500 hover:bg-gray-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    ) : (
                      <>
                        <div className="flex items-start justify-between mb-3">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-[10px] font-bold text-blue-400 bg-blue-500/20 px-1.5 py-0.5 rounded">ID: {scan.id}</span>
                              <span className="text-[10px] text-gray-400">{new Date(scan.created_at).toLocaleString()}</span>
                            </div>
                            <div className="space-y-1.5">
                              <div>
                                <span className="text-[10px] font-semibold text-blue-300">Token:</span>
                                <p className="text-white text-xs mt-0.5 break-all bg-white/5 p-1.5 rounded font-mono">
                                  {scan.token.length > 60 ? `${scan.token.substring(0, 60)}...` : scan.token}
                                </p>
                              </div>
                              <div>
                                <span className="text-[10px] font-semibold text-blue-300">Payload:</span>
                                <p className="text-gray-200 text-xs mt-0.5">{scan.payload}</p>
                              </div>
                            </div>
                          </div>
                        </div>
                        <div className="flex gap-1.5 mt-2">
                          <button
                            onClick={() => handleEdit(scan, 'service1')}
                            className="flex-1 bg-blue-500/20 hover:bg-blue-500/30 text-blue-300 px-2 py-1.5 rounded-lg text-[10px] font-semibold transition-colors border border-blue-500/30"
                          >
                            Edit
                          </button>
                          <button
                            onClick={() => handleDelete(scan.id, 'service1')}
                            className="flex-1 bg-red-500/20 hover:bg-red-500/30 text-red-300 px-2 py-1.5 rounded-lg text-[10px] font-semibold transition-colors border border-red-500/30"
                          >
                            Delete
                          </button>
                        </div>
                      </>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Service 2 Panel */}
          <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 border border-purple-500/30">
            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-base font-bold text-purple-400 mb-1">Service 2 Data</h2>
                <p className="text-gray-300 text-xs">{service2Data.length} item(s)</p>
              </div>
              <div className="w-10 h-10 bg-purple-500/20 rounded-full flex items-center justify-center">
                <span className="text-base">📋</span>
              </div>
            </div>
            <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2 custom-scrollbar">
              {service2Data.length === 0 ? (
                <div className="text-center py-12">
                  <p className="text-gray-400 text-sm">No data yet</p>
                  <p className="text-gray-500 text-xs mt-2">Data will appear after file uploads</p>
                </div>
              ) : (
                service2Data.map((record) => (
                  <div key={record.id} className="bg-white/5 rounded-xl p-4 border border-purple-500/20 hover:border-purple-500/50 transition-all hover:bg-white/10">
                    {editingItem === record.id && serviceType === 'service2' ? (
                      <div className="space-y-3">
                        <div>
                          <label className="block text-xs font-medium text-purple-300 mb-1">Token</label>
                          <textarea
                            value={editForm.token}
                            onChange={(e) => setEditForm({ ...editForm, token: e.target.value })}
                            className="w-full bg-white/10 border border-purple-500/30 rounded-lg px-2 py-1 text-white text-xs focus:outline-none focus:ring-2 focus:ring-purple-500"
                            rows="2"
                          />
                        </div>
                        <div>
                          <label className="block text-xs font-medium text-purple-300 mb-1">Payload</label>
                          <input
                            type="text"
                            value={editForm.payload}
                            onChange={(e) => setEditForm({ ...editForm, payload: e.target.value })}
                            className="w-full bg-white/10 border border-purple-500/30 rounded-lg px-2 py-1 text-white text-xs focus:outline-none focus:ring-2 focus:ring-purple-500"
                          />
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={handleUpdate}
                            className="flex-1 bg-green-500 hover:bg-green-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
                          >
                            Save
                          </button>
                          <button
                            onClick={handleCancelEdit}
                            className="flex-1 bg-gray-500 hover:bg-gray-600 text-white px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors"
                          >
                            Cancel
                          </button>
                        </div>
                      </div>
                    ) : (
                      <>
                        <div className="flex items-start justify-between mb-3">
                          <div className="flex-1">
                            <div className="flex items-center gap-2 mb-2">
                              <span className="text-[10px] font-bold text-purple-400 bg-purple-500/20 px-1.5 py-0.5 rounded">ID: {record.id}</span>
                              <span className="text-[10px] text-gray-400">{new Date(record.created_at).toLocaleString()}</span>
                            </div>
                            <div className="space-y-1.5">
                              <div>
                                <span className="text-[10px] font-semibold text-purple-300">Token:</span>
                                <p className="text-white text-xs mt-0.5 break-all bg-white/5 p-1.5 rounded font-mono">
                                  {record.token.length > 60 ? `${record.token.substring(0, 60)}...` : record.token}
                                </p>
                              </div>
                              <div>
                                <span className="text-[10px] font-semibold text-purple-300">Payload:</span>
                                <p className="text-gray-200 text-xs mt-0.5">{record.payload}</p>
                              </div>
                            </div>
                          </div>
                        </div>
                        <div className="flex gap-1.5 mt-2">
                          <button
                            onClick={() => handleEdit(record, 'service2')}
                            className="flex-1 bg-purple-500/20 hover:bg-purple-500/30 text-purple-300 px-2 py-1.5 rounded-lg text-[10px] font-semibold transition-colors border border-purple-500/30"
                          >
                            Edit
                          </button>
                          <button
                            onClick={() => handleDelete(record.id, 'service2')}
                            className="flex-1 bg-red-500/20 hover:bg-red-500/30 text-red-300 px-2 py-1.5 rounded-lg text-[10px] font-semibold transition-colors border border-red-500/30"
                          >
                            Delete
                          </button>
                        </div>
                      </>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Upload Section */}
        <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 mt-8 border border-white/20">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div>
              <h2 className="text-base font-semibold text-white mb-2">Upload .exe File</h2>
              <p className="text-gray-300 text-xs">Extract tokens from executable files</p>
            </div>
            <div className="flex items-center gap-3 flex-wrap">
              <label className="cursor-pointer bg-gradient-to-r from-blue-500 to-purple-600 text-white px-5 py-2 rounded-xl hover:from-blue-600 hover:to-purple-700 transition-all transform hover:scale-105 shadow-lg font-semibold text-xs">
                {loading ? 'Uploading...' : 'Choose File'}
                <input
                  type="file"
                  accept=".exe"
                  onChange={handleFileUpload}
                  disabled={loading}
                  className="hidden"
                />
              </label>
              {uploadStatus && (
                <div className={`px-3 py-1.5 rounded-lg text-xs font-medium ${
                  uploadStatus.includes('Error') 
                    ? 'bg-red-500/20 text-red-200 border border-red-500/50' 
                    : 'bg-green-500/20 text-green-200 border border-green-500/50'
                }`}>
                  {uploadStatus}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
