import { FileText, Clock, XCircle, FileCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useState, useEffect } from 'react';
import { ticketService } from '../services/ticketService';
import { useNavigate } from 'react-router-dom';

function StatCard({ icon: Icon, iconBg, iconColor, label, count, changeColor, onClick }) {
  return (
    <button
      className={`bg-white rounded-2xl border border-gray-100 shadow-sm p-6 flex flex-col gap-3 text-left transition hover:shadow-md active:scale-[0.98] focus:outline-none focus:ring-2 focus:ring-blue-400`}
      style={{ cursor: onClick ? 'pointer' : 'default' }}
      onClick={onClick}
      type="button"
    >
      <div className="flex items-start gap-4">
        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${iconBg}`}>
          <Icon size={24} className={iconColor} />
        </div>
        <div>
          <p className="text-sm text-gray-500 font-medium">{label}</p>
          <p className="text-4xl font-bold text-gray-900 mt-0.5">{count}</p>
        </div>
      </div>
    </button>
  );
}

export default function BerandaDosen() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [stats, setStats] = useState({
    total_tickets: 0,
    pending_tickets: 0,
    completed_tickets: 0,
    rejected_tickets: 0,
  });

  useEffect(() => {
    const fetchStats = async () => {
      try {
        // Gunakan endpoint stats yang tersedia di service
        const data = await ticketService.getStats();
        setStats(data);
      } catch (error) {
        console.error("Gagal mengambil statistik dosen:", error);
      }
    };
    fetchStats();
  }, []);

  // Mapping label ke tab di PengajuanDosen
  const statItems = [
    {
      icon: FileText, iconBg: 'bg-blue-50', iconColor: 'text-blue-600',
      label: 'Total Masuk', count: stats.total_tickets,
      changeColor: 'text-blue-600',
      tab: 'Semua',
    },
    {
      icon: Clock, iconBg: 'bg-yellow-50', iconColor: 'text-yellow-600',
      label: 'Menunggu', count: stats.pending_tickets,
      changeColor: 'text-yellow-600',
      tab: 'Menunggu',
    },
    {
      icon: FileCheck, iconBg: 'bg-green-50', iconColor: 'text-green-600',
      label: 'Selesai', count: stats.completed_tickets,
      changeColor: 'text-green-600',
      tab: 'Selesai',
    },
    {
      icon: XCircle, iconBg: 'bg-red-50', iconColor: 'text-red-500',
      label: 'Ditolak', count: stats.rejected_tickets,
      changeColor: 'text-red-500',
      tab: 'Ditolak',
    },
  ];

  // const stats = [
  //   {
  //     icon: FileText, iconBg: 'bg-blue-50', iconColor: 'text-blue-600',
  //     label: 'Total', count: statsData.total,
  //     change: '30% dari minggu lalu', changeColor: 'text-green-600',
  //   },
  //   {
  //     icon: Clock, iconBg: 'bg-yellow-50', iconColor: 'text-yellow-500',
  //     label: 'Menunggu', count: statsData.menunggu,
  //     change: '75% dari minggu lalu', changeColor: 'text-green-600',
  //   },
  //   {
  //     icon: CheckCircle, iconBg: 'bg-green-50', iconColor: 'text-green-600',
  //     label: 'Disetujui', count: statsData.disetujui,
  //     change: '42% dari minggu lalu', changeColor: 'text-green-600',
  //   },
  //   {
  //     icon: XCircle, iconBg: 'bg-red-50', iconColor: 'text-red-500',
  //     label: 'Ditolak', count: statsData.ditolak,
  //     change: '24% dari minggu lalu', changeColor: 'text-red-500',
  //   },
  //   {
  //     icon: FileCheck, iconBg: 'bg-purple-50', iconColor: 'text-purple-600',
  //     label: 'Selesai', count: statsData.selesai,
  //     change: '30% dari minggu lalu', changeColor: 'text-green-600',
  //   },
  // ];


  return (
    <div className="min-h-screen bg-transparent">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {/* Greeting */}
        <div className="mb-8">
          <h1 className="text-xl sm:text-2xl font-bold text-gray-900">
            Selamat datang di IPB Logicore Help Center
          </h1>
          <p className="text-lg sm:text-xl font-semibold text-gray-700 mt-1">Halo, {user?.nama} 👋</p>
          <p className="text-sm sm:text-base font-bold text-gray-800 mt-4">Dashboard Dosen</p>
        </div>

        {/* Stats grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5 mb-4 sm:mb-5">
          {statItems.slice(0, 3).map((s) => (
            <StatCard
              key={s.label}
              {...s}
              onClick={() => navigate(`/dosen/pengajuan?tab=${encodeURIComponent(s.tab)}`)}
            />
          ))}
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 sm:gap-5 max-w-2xl">
          {statItems.slice(3).map((s) => (
            <StatCard
              key={s.label}
              {...s}
              onClick={() => navigate(`/dosen/pengajuan?tab=${encodeURIComponent(s.tab)}`)}
            />
          ))}
        </div>
      </div>
    </div>
  );
}
