import { useState } from 'react'
import { API_BASE } from '../lib/apiBase'
import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'

interface Props { onUploaded: () => void }

export default function CsvUpload({ onUploaded }: Props) {
  const [uploadKey, _setUploadKey] = useState(0);

  const onDrop = useCallback(async (files: File[]) => {
    const f = files[0]
    if (!f) return
    const form = new FormData()
    form.append('file', f)
    try {
      await axios.post(`${API_BASE}/upload-csv`, form, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      onUploaded()
    } catch (e) {
      console.error('CSV upload failed', e)
    }
  }, [onUploaded])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'text/csv': ['.csv'] },
    multiple: false,
  })

  return (
    <div
      {...getRootProps()}
      className={`border border-dashed rounded-lg p-4 text-center text-sm cursor-pointer ${
        isDragActive
          ? 'border-blue-500 text-blue-300'
          : 'border-slate-700 text-slate-400'
      }`}
    >
      <input key={uploadKey} {...getInputProps()} />
      {isDragActive ? 'Drop the CSV here…' : 'Drag & drop a CSV, or click to select'}
    </div>
  )
}
