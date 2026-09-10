import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { TrendingUp, TrendingDown, Users, AlertTriangle, FileText } from 'lucide-react'
import api from '@/lib/axios'

interface Stats {
  scan_hari_ini: number
  scan_pct_change: number
  juru_legal: number
  juru_total: number
  pct_legal: number
  tidak_terdaftar: number
  laporan_masuk: number
  laporan_pending: number
}

interface Aktivitas {
  id: number
  nama: string
  initials: string
  hasil: string
  waktu_scan: string
}

interface TrenItem {
  bulan: number
  tahun: number
  hasil: string
  total: number
}

const BULAN = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Ags','Sep','Okt','Nov','Des']

export default function DashboardHome() {
  const [stats, setStats] = useState<Stats | null>(null)
  const [aktivitas, setAktivitas] = useState<Aktivitas[]>([])
  const [tren, setTren] = useState<TrenItem[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = () => Promise.all([
      api.get('/dashboard/stats'),
      api.get('/dashboard/aktivitas-terbaru?limit=5'),
      api.get('/dashboard/tren-scan'),
    ]).then(([s, a, t]) => {
      setStats(s.data)
      setAktivitas(a.data)
      setTren(t.data)
    }).catch(() => {
      // silent — biar ga ngeblank
    }).finally(() => setLoading(false))

    load()
    const interval = setInterval(load, 10000)
    return () => clearInterval(interval)
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  // Build tren chart data - last 7 months
  const trenMonths = Array.from(new Set(tren.map(t => `${t.tahun}-${t.bulan}`)))
    .sort((a, b) => {
      const [yearA, monthA] = a.split('-').map(Number)
      const [yearB, monthB] = b.split('-').map(Number)
      return yearA === yearB ? monthA - monthB : yearA - yearB
    })
    .slice(-7)
  const legalData = trenMonths.map(key => {
    const [y, m] = key.split('-').map(Number)
    return tren.find(t => t.tahun === y && t.bulan === m && t.hasil === 'terdaftar')?.total ?? 0
  })
  const illegalData = trenMonths.map(key => {
    const [y, m] = key.split('-').map(Number)
    return tren.find(t => t.tahun === y && t.bulan === m && t.hasil === 'tidak_terdaftar')?.total ?? 0
  })
  const monthLabels = trenMonths.map(key => BULAN[parseInt(key.split('-')[1]) - 1])
  const trenChartData = trenMonths.map((key, i) => ({
    key,
    label: monthLabels[i],
    legal: legalData[i],
    illegal: illegalData[i],
  }))
  const maxTrendValue = Math.max(...legalData, ...illegalData, 1)
  const chartMax = Math.max(4, Math.ceil(maxTrendValue / 4) * 4)
  const yAxisTicks = [chartMax, Math.round(chartMax * 0.75), Math.round(chartMax * 0.5), Math.round(chartMax * 0.25), 0]
  const totalLegal = legalData.reduce((sum, value) => sum + value, 0)
  const totalIllegal = illegalData.reduce((sum, value) => sum + value, 0)

  const statCards = stats ? [
    {
      label: 'Total Scan Hari Ini',
      value: stats.scan_hari_ini.toString(),
      sub: `${stats.scan_pct_change >= 0 ? '+' : ''}${stats.scan_pct_change}% dari kemarin`,
      subColor: stats.scan_pct_change >= 0 ? 'text-green-600' : 'text-red-500',
      icon: TrendingUp, iconBg: 'bg-blue-100 text-blue-600',
    },
    {
      label: 'Juru Parkir Legal',
      value: stats.juru_legal.toString(),
      sub: `${stats.pct_legal}% terverifikasi`,
      subColor: 'text-green-600',
      icon: Users, iconBg: 'bg-green-100 text-green-600',
    },
    {
      label: 'Tidak Terdaftar',
      value: stats.tidak_terdaftar.toString(),
      sub: 'total terdeteksi',
      subColor: 'text-red-500',
      icon: TrendingDown, iconBg: 'bg-red-100 text-red-600',
    },
    {
      label: 'Laporan Masuk',
      value: stats.laporan_masuk.toString(),
      sub: `${stats.laporan_pending} belum diproses`,
      subColor: 'text-orange-500',
      icon: FileText, iconBg: 'bg-orange-100 text-orange-600',
    },
  ] : []

  return (
    <div className="space-y-6">
      {/* Stat cards */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((s) => (
          <div key={s.label} className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
            <div className="flex items-start justify-between mb-3">
              <p className="text-xs text-gray-500 leading-tight">{s.label}</p>
              <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${s.iconBg}`}>
                <s.icon className="w-4 h-4" />
              </div>
            </div>
            <p className="text-3xl font-bold text-gray-900">{s.value}</p>
            <p className={`text-xs mt-1 ${s.subColor}`}>{s.sub}</p>
          </div>
        ))}
      </div>

      {/* Charts row */}
      <div className="grid lg:grid-cols-5 gap-4">
        {/* Bar chart tren */}
        <div className="lg:col-span-5 bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between mb-5">
            <div>
              <p className="font-semibold text-gray-800">Tren Scan per Bulan</p>
              <p className="text-xs text-gray-400 mt-1">Perbandingan scan legal dan tidak terdaftar</p>
            </div>
            <div className="flex gap-4">
              <div>
                <p className="text-[11px] text-gray-400">Legal</p>
                <p className="text-sm font-bold text-blue-600">{totalLegal}</p>
              </div>
              <div>
                <p className="text-[11px] text-gray-400">Tidak terdaftar</p>
                <p className="text-sm font-bold text-red-500">{totalIllegal}</p>
              </div>
            </div>
          </div>
          {tren.length === 0 ? (
            <div className="h-56 rounded-xl border border-dashed border-gray-200 bg-gray-50/70 flex items-center justify-center">
              <p className="text-sm text-gray-400">Belum ada data tren</p>
            </div>
          ) : (
            <>
              <div className="overflow-x-auto pb-1">
                <div className="min-w-[460px]">
                  <div className="grid h-56 grid-cols-[34px_1fr] gap-3">
                    <div className="relative h-48">
                      {yAxisTicks.map((tick, index) => (
                        <span
                          key={`${tick}-${index}`}
                          className="absolute right-0 translate-y-1/2 text-[11px] tabular-nums text-gray-400"
                          style={{ bottom: `${(tick / chartMax) * 100}%` }}
                        >
                          {tick}
                        </span>
                      ))}
                    </div>
                    <div className="relative h-48 border-b border-l border-gray-200">
                      {yAxisTicks.slice(0, -1).map((tick, index) => (
                        <span
                          key={`${tick}-${index}`}
                          className="absolute left-0 right-0 border-t border-gray-100"
                          style={{ bottom: `${(tick / chartMax) * 100}%` }}
                        />
                      ))}
                      <div className="absolute inset-0 flex items-end justify-around gap-3 px-3">
                        {trenChartData.map((item) => (
                          <div key={item.key} className="relative flex h-full flex-1 min-w-0 items-end justify-center gap-1.5">
                            <div className="group/legal relative flex h-full w-5 max-w-[28px] items-end justify-center">
                              {item.legal > 0 && (
                                <span className="absolute -top-7 hidden rounded-md bg-gray-900 px-2 py-1 text-[11px] font-semibold text-white shadow-sm group-hover/legal:block">
                                  {item.legal}
                                </span>
                              )}
                              <div
                                className="w-full rounded-t-md bg-blue-500 shadow-[0_6px_14px_rgba(59,130,246,0.2)] transition-all duration-300 group-hover/legal:bg-blue-600"
                                style={{ height: `${(item.legal / chartMax) * 100}%`, minHeight: item.legal > 0 ? '8px' : '0' }}
                              />
                            </div>
                            <div className="group/illegal relative flex h-full w-5 max-w-[28px] items-end justify-center">
                              {item.illegal > 0 && (
                                <span className="absolute -top-7 hidden rounded-md bg-gray-900 px-2 py-1 text-[11px] font-semibold text-white shadow-sm group-hover/illegal:block">
                                  {item.illegal}
                                </span>
                              )}
                              <div
                                className="w-full rounded-t-md bg-red-400 shadow-[0_6px_14px_rgba(248,113,113,0.2)] transition-all duration-300 group-hover/illegal:bg-red-500"
                                style={{ height: `${(item.illegal / chartMax) * 100}%`, minHeight: item.illegal > 0 ? '8px' : '0' }}
                              />
                            </div>
                            <p className="absolute -bottom-7 left-1/2 -translate-x-1/2 text-xs font-medium text-gray-500">
                              {item.label}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                  <div className="ml-[46px] mt-2 flex items-center justify-center gap-5">
                    <div className="flex items-center gap-1.5 text-xs text-gray-500">
                      <span className="w-3 h-3 rounded-sm bg-blue-500" /> Scan legal
                    </div>
                    <div className="flex items-center gap-1.5 text-xs text-gray-500">
                      <span className="w-3 h-3 rounded-sm bg-red-400" /> Tidak terdaftar
                    </div>
                  </div>
                </div>
              </div>
            </>
          )}
        </div>

      </div>

      {/* Activity + Warnings */}
      <div className="grid lg:grid-cols-2 gap-4">
        {/* Recent activity */}
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <p className="font-semibold text-gray-800">Aktivitas Terbaru</p>
            <Link to="/dashboard/aktivitas" className="text-xs text-blue-600 hover:underline">Lihat semua</Link>
          </div>
          {aktivitas.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-6">Belum ada aktivitas scan</p>
          ) : (
            <div className="space-y-3">
              {aktivitas.map((a) => {
                const legal = a.hasil === 'terdaftar'
                const waktu = new Date(a.waktu_scan).toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
                return (
                  <div key={a.id} className="flex items-center gap-3">
                    <div className={`w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold shrink-0 ${legal ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'}`}>
                      {a.initials}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-gray-800 truncate">{a.nama}</p>
                    </div>
                    <div className="text-right shrink-0">
                      <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${legal ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-600'}`}>
                        {legal ? 'LEGAL' : 'ILEGAL'}
                      </span>
                      <p className="text-xs text-gray-400 mt-0.5">{waktu}</p>
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>

        {/* Ringkasan + peringatan */}
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <p className="font-semibold text-gray-800">Peringatan Aktif</p>
          </div>
          <div className="space-y-3">
            {stats && stats.laporan_pending > 0 && (
              <div className="flex gap-3 p-3 rounded-xl border-l-4 bg-red-50 border-red-400">
                <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0 text-red-500" />
                <div>
                  <p className="text-sm font-medium text-gray-800">Laporan belum diproses</p>
                  <p className="text-xs text-gray-500 mt-0.5">{stats.laporan_pending} laporan menunggu tindak lanjut</p>
                </div>
              </div>
            )}
            {stats && stats.tidak_terdaftar > 0 && (
              <div className="flex gap-3 p-3 rounded-xl border-l-4 bg-red-50 border-red-400">
                <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0 text-red-500" />
                <div>
                  <p className="text-sm font-medium text-gray-800">Parkir ilegal terdeteksi</p>
                  <p className="text-xs text-gray-500 mt-0.5">{stats.tidak_terdaftar} scan tidak terdaftar</p>
                </div>
              </div>
            )}
            {stats && stats.laporan_pending === 0 && stats.tidak_terdaftar === 0 && (
              <p className="text-sm text-gray-400 text-center py-6">Tidak ada peringatan aktif</p>
            )}
          </div>

          {/* Progress bar */}
          {stats && (
            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex justify-between text-sm mb-1">
                <span className="text-gray-500">Juru Parkir Terverifikasi</span>
                <span className="font-semibold text-gray-800">{stats.juru_legal} / {stats.juru_total}</span>
              </div>
              <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                <div className="h-full bg-blue-600 rounded-full" style={{ width: `${stats.pct_legal}%` }} />
              </div>
              <p className="text-xs text-gray-400 mt-1">{stats.pct_legal}% terverifikasi</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
