import { useEffect, useState } from 'react'
import axios from 'axios'
import { Camera, ChevronLeft, ChevronRight, Pencil, Plus, Search, Trash2, X } from 'lucide-react'
import api, { photoUrl } from '@/lib/axios'

interface JuruParkir {
  id: number
  nama_lengkap: string
  no_ktp: string | null
  no_telepon: string | null
  status: string
  area: string | null
  koordinator: string | null
  foto_path?: string | null
  has_face_encoding?: boolean
}

interface JuruParkirDetail extends JuruParkir {
  alamat: string | null
  sub_area: string | null
  titik_parkir: string | null
  area_id?: number | null
  koordinator_id?: number | null
  sub_area_id?: number | null
  titik_parkir_id?: number | null
  created_at?: string
  updated_at?: string
}

const STATUS_COLORS: Record<string, string> = {
  aktif: 'bg-green-100 text-green-700',
  nonaktif: 'bg-red-100 text-red-600',
  pending: 'bg-yellow-100 text-yellow-700',
}

const EMPTY_FORM = {
  nama_lengkap: '',
  no_ktp: '',
  no_telepon: '',
  alamat: '',
  status: 'aktif',
  area_id: '',
  koordinator_id: '',
  sub_area_id: '',
  titik_parkir_id: '',
}

function initials(name: string) {
  return name.split(' ').map((w) => w[0]).join('').slice(0, 2).toUpperCase()
}

function nullable(value: string | null | undefined) {
  return value && value.trim() ? value : '-'
}

export default function JuruParkirPage() {
  const [data, setData] = useState<JuruParkir[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(0)
  const [selected, setSelected] = useState<JuruParkirDetail | null>(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const [addOpen, setAddOpen] = useState(false)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [faceFile, setFaceFile] = useState<File | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const limit = 15

  const fetchData = () => {
    setLoading(true)
    const params = new URLSearchParams()
    params.set('skip', String(page * limit))
    params.set('limit', String(limit))
    if (status) params.set('status', status)
    if (search) params.set('search', search)
    api.get(`/juru-parkir/?${params}`).then((res) => {
      setData(res.data.data)
      setTotal(res.data.total)
    }).finally(() => setLoading(false))
  }

  // Reset halaman ke 0 setiap search berubah
  useEffect(() => { setPage(0) }, [search])

  useEffect(() => { fetchData() }, [page, status, search])

  const filtered = data
  const totalPages = Math.ceil(total / limit)

  const openDetail = async (id: number) => {
    setDetailLoading(true)
    setError('')
    try {
      const res = await api.get(`/juru-parkir/${id}`)
      setSelected(res.data)
    } catch {
      setError('Gagal memuat detail juru parkir.')
    } finally {
      setDetailLoading(false)
    }
  }

  const openAddModal = () => {
    setEditingId(null)
    setForm(EMPTY_FORM)
    setFaceFile(null)
    setError('')
    setAddOpen(true)
  }

  const openEditModal = async (id: number) => {
    setError('')
    try {
      const res = await api.get(`/juru-parkir/${id}`)
      const jp = res.data as JuruParkirDetail
      setEditingId(jp.id)
      setForm({
        nama_lengkap: jp.nama_lengkap || '',
        no_ktp: jp.no_ktp || '',
        no_telepon: jp.no_telepon || '',
        alamat: jp.alamat || '',
        status: jp.status || 'aktif',
        area_id: jp.area_id ? String(jp.area_id) : '',
        koordinator_id: jp.koordinator_id ? String(jp.koordinator_id) : '',
        sub_area_id: jp.sub_area_id ? String(jp.sub_area_id) : '',
        titik_parkir_id: jp.titik_parkir_id ? String(jp.titik_parkir_id) : '',
      })
      setFaceFile(null)
      setAddOpen(true)
      setSelected(null)
    } catch {
      setError('Gagal memuat data juru parkir untuk diedit.')
    }
  }

  const deleteJukir = async (id: number, name: string) => {
    if (!window.confirm(`Hapus data juru parkir ${name}?`)) return
    setError('')
    try {
      await api.delete(`/juru-parkir/${id}`)
      setSelected(null)
      fetchData()
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setError(String(err.response?.data?.detail || 'Gagal menghapus juru parkir.'))
      } else {
        setError('Gagal menghapus juru parkir.')
      }
    }
  }

  const submitJukir = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!editingId && !faceFile) {
      setError('Foto wajah wajib diunggah untuk membuat embedding InsightFace.')
      return
    }

    const payload = new FormData()
    Object.entries(form).forEach(([key, value]) => {
      if (value !== '') payload.append(key, value)
    })
    if (faceFile) payload.append('file', faceFile)

    setSubmitting(true)
    setError('')
    try {
      const res = editingId
        ? await api.put(`/juru-parkir/${editingId}`, payload, {
            headers: { 'Content-Type': 'multipart/form-data' },
          })
        : await api.post('/juru-parkir/', payload, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setAddOpen(false)
      setEditingId(null)
      setPage(0)
      fetchData()
      await openDetail(res.data.id)
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setError(String(err.response?.data?.detail || 'Gagal menyimpan juru parkir.'))
      } else {
        setError('Gagal menyimpan juru parkir.')
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-gray-800">Juru Parkir</h2>
          <p className="text-sm text-gray-500">{total} total terdaftar · klik baris untuk melihat detail</p>
        </div>
        <button
          onClick={openAddModal}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 text-white text-sm font-semibold shadow-sm hover:bg-blue-700"
        >
          <Plus className="w-4 h-4" /> Tambah Jukir
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-100 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex gap-3 flex-wrap">
        <div className="relative flex-1 min-w-48">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Cari nama, KTP, atau telepon..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-4 py-2 text-sm border border-gray-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <select
          value={status}
          onChange={(e) => { setStatus(e.target.value); setPage(0) }}
          className="text-sm border border-gray-200 rounded-xl px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Semua Status</option>
          <option value="aktif">Aktif</option>
          <option value="nonaktif">Nonaktif</option>
          <option value="pending">Pending</option>
        </select>
      </div>

      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-gray-50 border-b border-gray-100">
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Nama</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">No. KTP</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Telepon</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Area</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Status</th>
                <th className="text-left px-4 py-3 text-xs font-semibold text-gray-500 uppercase tracking-wide">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {loading ? (
                <tr>
                  <td colSpan={6} className="text-center py-12">
                    <div className="w-6 h-6 border-2 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto" />
                  </td>
                </tr>
              ) : filtered.length === 0 ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-gray-400 text-sm">Tidak ada data</td>
                </tr>
              ) : (
                filtered.map((jp) => (
                  <tr
                    key={jp.id}
                    onClick={() => openDetail(jp.id)}
                    className="hover:bg-gray-50 transition-colors cursor-pointer"
                  >
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        {jp.foto_path ? (
                          <img src={photoUrl(jp.foto_path)} alt={jp.nama_lengkap} className="w-8 h-8 rounded-full object-cover shrink-0" />
                        ) : (
                          <div className="w-8 h-8 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center text-xs font-bold shrink-0">
                            {initials(jp.nama_lengkap)}
                          </div>
                        )}
                        <span className="font-medium text-gray-800">{jp.nama_lengkap}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3 text-gray-500 font-mono text-xs">{jp.no_ktp || '-'}</td>
                    <td className="px-4 py-3 text-gray-500">{jp.no_telepon || '-'}</td>
                    <td className="px-4 py-3 text-gray-600">{jp.area || '-'}</td>
                    <td className="px-4 py-3">
                      <span className={`text-xs font-semibold px-2 py-1 rounded-full ${STATUS_COLORS[jp.status] ?? 'bg-gray-100 text-gray-600'}`}>
                        {jp.status ?? '-'}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1" onClick={(e) => e.stopPropagation()}>
                        <button onClick={() => openEditModal(jp.id)} className="rounded-lg p-1.5 text-blue-600 hover:bg-blue-50" title="Edit">
                          <Pencil className="w-4 h-4" />
                        </button>
                        <button onClick={() => deleteJukir(jp.id, jp.nama_lengkap)} className="rounded-lg p-1.5 text-red-600 hover:bg-red-50" title="Hapus">
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {totalPages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100">
            <p className="text-xs text-gray-500">
              Menampilkan {page * limit + 1}-{Math.min((page + 1) * limit, total)} dari {total}
            </p>
            <div className="flex gap-1">
              <button
                onClick={() => setPage((p) => Math.max(0, p - 1))}
                disabled={page === 0}
                className="p-1.5 rounded-lg hover:bg-gray-100 disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                onClick={() => setPage((p) => Math.min(totalPages - 1, p + 1))}
                disabled={page >= totalPages - 1}
                className="p-1.5 rounded-lg hover:bg-gray-100 disabled:opacity-40 disabled:cursor-not-allowed"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>

      {(selected || detailLoading) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-950/50 p-4" onClick={() => setSelected(null)}>
          <div className="w-full max-w-3xl max-h-[90vh] overflow-y-auto rounded-3xl bg-white shadow-2xl" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between border-b border-gray-100 px-6 py-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">Detail Juru Parkir</h3>
                <p className="text-xs text-gray-500">Data lengkap jukir dan status embedding wajah</p>
              </div>
              <button onClick={() => setSelected(null)} className="rounded-full p-2 hover:bg-gray-100">
                <X className="w-5 h-5" />
              </button>
            </div>
            {detailLoading || !selected ? (
              <div className="py-16 text-center">
                <div className="w-6 h-6 border-2 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto" />
              </div>
            ) : (
              <div className="grid gap-5 p-6 md:grid-cols-[220px,1fr]">
                <div>
                  {selected.foto_path ? (
                    <img src={photoUrl(selected.foto_path)} alt={selected.nama_lengkap} className="aspect-[4/3] w-full rounded-2xl bg-gray-50 object-contain" />
                  ) : (
                    <div className="aspect-[4/3] w-full rounded-2xl bg-blue-100 text-blue-700 flex items-center justify-center text-4xl font-bold">
                      {initials(selected.nama_lengkap)}
                    </div>
                  )}
                  <div className="mt-3 rounded-2xl border border-gray-100 bg-gray-50 p-3 text-sm">
                    <p className="text-xs text-gray-500">Status Wajah</p>
                    <p className="font-semibold text-gray-800">{selected.has_face_encoding ? 'Terdaftar di InsightFace' : 'Belum ada embedding'}</p>
                  </div>
                </div>
                <div className="grid gap-3 text-sm">
                  <Detail label="Nama Lengkap" value={selected.nama_lengkap} />
                  <Detail label="No. KTP" value={nullable(selected.no_ktp)} />
                  <Detail label="No. Telepon" value={nullable(selected.no_telepon)} />
                  <Detail label="Area" value={nullable(selected.area)} />
                  <Detail label="Koordinator" value={nullable(selected.koordinator)} />
                  <Detail label="Sub Area" value={nullable(selected.sub_area)} />
                  <Detail label="Titik Parkir" value={nullable(selected.titik_parkir)} />
                  <Detail label="Alamat" value={nullable(selected.alamat)} />
                  <Detail label="Status" value={selected.status || '-'} />
                  <div className="flex gap-2 pt-1">
                    <button onClick={() => openEditModal(selected.id)} className="inline-flex items-center justify-center gap-2 rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700">
                      <Pencil className="w-4 h-4" /> Edit
                    </button>
                    <button onClick={() => deleteJukir(selected.id, selected.nama_lengkap)} className="inline-flex items-center justify-center gap-2 rounded-xl border border-red-200 px-4 py-2 text-sm font-semibold text-red-600 hover:bg-red-50">
                      <Trash2 className="w-4 h-4" /> Hapus
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {addOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-950/50 p-4" onClick={() => setAddOpen(false)}>
          <form className="w-full max-w-3xl max-h-[90vh] overflow-y-auto rounded-3xl bg-white shadow-2xl" onSubmit={submitJukir} onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between border-b border-gray-100 px-6 py-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">{editingId ? 'Edit Juru Parkir' : 'Tambah Juru Parkir'}</h3>
                <p className="text-xs text-gray-500">{editingId ? 'Kosongkan foto jika tidak ingin mengganti embedding wajah.' : 'Foto akan langsung dibuat embedding menggunakan InsightFace.'}</p>
              </div>
              <button type="button" onClick={() => setAddOpen(false)} className="rounded-full p-2 hover:bg-gray-100">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="grid gap-4 p-6 md:grid-cols-2">
              <FormField label="Nama lengkap *" value={form.nama_lengkap} onChange={(value) => setForm({ ...form, nama_lengkap: value })} required />
              <FormField label="No. KTP *" value={form.no_ktp} onChange={(value) => setForm({ ...form, no_ktp: value })} required />
              <FormField label="No. Telepon" value={form.no_telepon} onChange={(value) => setForm({ ...form, no_telepon: value })} />
              <div>
                <label className="mb-1.5 block text-xs font-semibold text-gray-600">Status</label>
                <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} className="w-full rounded-xl border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
                  <option value="aktif">Aktif</option>
                  <option value="nonaktif">Nonaktif</option>
                  <option value="pending">Pending</option>
                </select>
              </div>
              <FormField label="Area ID" type="number" value={form.area_id} onChange={(value) => setForm({ ...form, area_id: value })} />
              <FormField label="Koordinator ID" type="number" value={form.koordinator_id} onChange={(value) => setForm({ ...form, koordinator_id: value })} />
              <FormField label="Sub Area ID" type="number" value={form.sub_area_id} onChange={(value) => setForm({ ...form, sub_area_id: value })} />
              <FormField label="Titik Parkir ID" type="number" value={form.titik_parkir_id} onChange={(value) => setForm({ ...form, titik_parkir_id: value })} />
              <div className="md:col-span-2">
                <label className="mb-1.5 block text-xs font-semibold text-gray-600">Alamat</label>
                <textarea
                  value={form.alamat}
                  onChange={(e) => setForm({ ...form, alamat: e.target.value })}
                  className="min-h-24 w-full rounded-xl border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div className="md:col-span-2 rounded-2xl border border-dashed border-blue-200 bg-blue-50/50 p-4">
                <label className="mb-2 flex items-center gap-2 text-xs font-semibold text-blue-700">
                  <Camera className="w-4 h-4" /> Foto wajah {editingId ? '(opsional)' : '*'}
                </label>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setFaceFile(e.target.files?.[0] || null)}
                  className="block w-full text-sm text-gray-600 file:mr-4 file:rounded-lg file:border-0 file:bg-blue-600 file:px-3 file:py-2 file:text-sm file:font-semibold file:text-white"
                  required={!editingId}
                />
                <p className="mt-2 text-xs text-gray-500">{editingId ? 'Upload foto baru hanya jika ingin mengganti foto dan embedding wajah.' : 'Gunakan foto wajah jelas dan menghadap kamera agar InsightFace bisa membuat embedding.'}</p>
              </div>
            </div>
            <div className="flex items-center justify-end gap-2 border-t border-gray-100 px-6 py-4">
              <button type="button" onClick={() => { setAddOpen(false); setEditingId(null) }} className="rounded-xl border border-gray-200 px-4 py-2 text-sm font-semibold text-gray-600 hover:bg-gray-50">
                Batal
              </button>
              <button disabled={submitting} className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-60">
                {submitting ? 'Menyimpan...' : editingId ? 'Simpan Perubahan' : 'Simpan & Buat Embedding'}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}

function Detail({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-gray-100 px-4 py-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-gray-400">{label}</p>
      <p className="mt-1 text-gray-800">{value}</p>
    </div>
  )
}

function FormField({ label, value, onChange, type = 'text', required = false }: {
  label: string
  value: string
  onChange: (value: string) => void
  type?: string
  required?: boolean
}) {
  return (
    <div>
      <label className="mb-1.5 block text-xs font-semibold text-gray-600">{label}</label>
      <input
        type={type}
        value={value}
        required={required}
        min={type === 'number' ? 1 : undefined}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-gray-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
      />
    </div>
  )
}
