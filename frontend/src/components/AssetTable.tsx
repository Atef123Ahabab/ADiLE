import { API_BASE } from '../lib/apiBase'
import { useEffect, useState } from 'react'
import axios from 'axios'

interface Asset {
  "Asset ID": string
  "Asset": string
  "Centre": string
  "Status": string
  "Value (RM)": number
}

interface Props {
  pageSize?: number
}

export default function AssetTable({ pageSize = 50 }: Props) {
  useEffect(() => {
    const handler = () => { if (typeof load === 'function') load(); };
    window.addEventListener('adile:refresh-assets', handler);
    return () => window.removeEventListener('adile:refresh-assets', handler);
  }, []);

  const [rows, setRows] = useState<Asset[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState<string | null>(null)
  const [editingId, setEditingId] = useState<string | null>(null)
  const [draft, setDraft] = useState<Partial<Asset>>({})
  const [saving, setSaving] = useState(false)

  const load = async (p: number = 1) => {
    setLoading(true); setErr(null)
    try {
      const { data } = await axios.get(`${API_BASE}/assets`, { params: { page: p, page_size: pageSize } })
      setRows(data.rows ?? data.items ?? data.records ?? [])
      setTotal(data.total_rows ?? data.total ?? data.count ?? 0)
    } catch (e: any) {
      setErr(e?.response?.data?.detail ?? e?.message ?? 'Failed to load assets')
    } finally { setLoading(false) }
  }

  useEffect(() => { load(page) }, [page])

  const startEdit = (r: Asset) => {
    setEditingId(r["Asset ID"])
    setDraft({ ...r })
  }
  const cancelEdit = () => { setEditingId(null); setDraft({}) }

  const saveEdit = async () => {
    if (!editingId) return
    setSaving(true); setErr(null)
    try {
      await axios.put(`${API_BASE}/assets`, { updates: [draft] })
      setEditingId(null); setDraft({})
      await load(page)
    } catch (e: any) {
      setErr(e?.response?.data?.detail ?? e?.message ?? 'Save failed')
    } finally { setSaving(false) }
  }

  const pages = Math.max(1, Math.ceil(total / pageSize))

  return (
    <div className="bg-slate-900 border border-slate-700 rounded-lg p-4 space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">Assets</h2>
        <a href={`${API_BASE}/assets.csv`} download className="text-xs text-blue-300 hover:text-blue-200 underline">
          Download CSV
        </a>
      </div>

      {err && <p className="text-sm text-red-300">{err}</p>}

      <div className="overflow-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left border-b border-slate-700 text-slate-400">
              <th className="py-2 pr-3">Asset ID</th>
              <th className="py-2 pr-3">Asset</th>
              <th className="py-2 pr-3">Centre</th>
              <th className="py-2 pr-3">Status</th>
              <th className="py-2 pr-3 text-right">Value (RM)</th>
              <th className="py-2 pr-3"></th>
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => {
              const isEditing = editingId === r["Asset ID"]
              return (
                <tr key={r["Asset ID"]} className="border-b border-slate-800">
                  <td className="py-2 pr-3">{r["Asset ID"]}</td>
                  <td className="py-2 pr-3">
                    {isEditing ? (
                      <input
                        value={draft["Asset"] ?? ""}
                        onChange={(e) => setDraft({ ...draft, "Asset": e.target.value })}
                        className="bg-slate-800 border border-slate-700 rounded px-2 py-1 w-full"
                      />
                    ) : r["Asset"]}
                  </td>
                  <td className="py-2 pr-3">
                    {isEditing ? (
                      <input
                        value={draft["Centre"] ?? ""}
                        onChange={(e) => setDraft({ ...draft, "Centre": e.target.value })}
                        className="bg-slate-800 border border-slate-700 rounded px-2 py-1 w-full"
                      />
                    ) : r["Centre"]}
                  </td>
                  <td className="py-2 pr-3">
                    {isEditing ? (
                      <input
                        value={draft["Status"] ?? ""}
                        onChange={(e) => setDraft({ ...draft, "Status": e.target.value })}
                        className="bg-slate-800 border border-slate-700 rounded px-2 py-1 w-full"
                      />
                    ) : r["Status"]}
                  </td>
                  <td className="py-2 pr-3 text-right">
                    {isEditing ? (
                      <input
                        type="number"
                        value={draft["Value (RM)"] ?? 0}
                        onChange={(e) => setDraft({ ...draft, "Value (RM)": Number(e.target.value) })}
                        className="bg-slate-800 border border-slate-700 rounded px-2 py-1 w-24 text-right"
                      />
                    ) : r["Value (RM)"].toLocaleString()}
                  </td>
                  <td className="py-2 pr-3 text-right">
                    {isEditing ? (
                      <div className="flex gap-1 justify-end">
                        <button onClick={saveEdit} disabled={saving}
                          className="text-xs px-2 py-1 bg-green-700 hover:bg-green-600 rounded disabled:opacity-40">
                          {saving ? '…' : 'Save'}
                        </button>
                        <button onClick={cancelEdit} disabled={saving}
                          className="text-xs px-2 py-1 border border-slate-700 rounded">
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <button onClick={() => startEdit(r)}
                        className="text-xs px-2 py-1 border border-slate-700 rounded hover:border-blue-500">
                        Edit
                      </button>
                    )}
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between text-xs text-slate-400">
        <span>{loading ? 'Loading…' : `Page ${page} of ${pages} · ${total} records`}</span>
        <div className="flex gap-2">
          <button disabled={page <= 1 || loading} onClick={() => setPage((p) => Math.max(1, p - 1))}
            className="px-2 py-1 border border-slate-700 rounded disabled:opacity-40">Prev</button>
          <button disabled={page >= pages || loading} onClick={() => setPage((p) => p + 1)}
            className="px-2 py-1 border border-slate-700 rounded disabled:opacity-40">Next</button>
        </div>
      </div>
    </div>
  )
}