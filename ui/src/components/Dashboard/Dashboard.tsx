import { useEffect, useState } from 'react';
import { api } from '@/services/api';
import {
  Briefcase,
  CheckCircle,
  XCircle,
  Clock,
  TrendingUp,
  Calendar,
} from 'lucide-react';
import type { DashboardStats, ActivityStats } from '@/types';
import { ApplicationsList } from './ApplicationsList';
import { ActivityChart } from './ActivityChart';

export function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [activityStats, setActivityStats] = useState<ActivityStats[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setIsLoading(true);
    try {
      const [dashboardStats, actStats] = await Promise.all([
        api.getDashboardStats(),
        api.getActivityStats(),
      ]);
      setStats(dashboardStats);
      setActivityStats(actStats);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="text-center text-gray-500">
          <p>Failed to load dashboard data</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard
          icon={<Briefcase className="w-6 h-6" />}
          label="Total Applications"
          value={stats.total_applications}
          color="blue"
        />
        <StatCard
          icon={<Clock className="w-6 h-6" />}
          label="Active"
          value={stats.active_applications}
          color="yellow"
        />
        <StatCard
          icon={<Calendar className="w-6 h-6" />}
          label="Pending Interviews"
          value={stats.pending_interviews}
          color="purple"
        />
        <StatCard
          icon={<CheckCircle className="w-6 h-6" />}
          label="Offers"
          value={stats.offers}
          color="green"
        />
        <StatCard
          icon={<XCircle className="w-6 h-6" />}
          label="Rejections"
          value={stats.rejections}
          color="red"
        />
      </div>

      {/* Activity Chart */}
      {activityStats.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-primary-600" />
            Activity Breakdown
          </h2>
          <ActivityChart data={activityStats} />
        </div>
      )}

      {/* Applications List */}
      <div className="bg-white rounded-lg shadow">
        <ApplicationsList applications={stats.applications} onUpdate={loadData} />
      </div>
    </div>
  );
}

interface StatCardProps {
  icon: React.ReactNode;
  label: string;
  value: number;
  color: 'blue' | 'green' | 'red' | 'yellow' | 'purple';
}

function StatCard({ icon, label, value, color }: StatCardProps) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600 border-blue-200',
    green: 'bg-green-50 text-green-600 border-green-200',
    red: 'bg-red-50 text-red-600 border-red-200',
    yellow: 'bg-yellow-50 text-yellow-600 border-yellow-200',
    purple: 'bg-purple-50 text-purple-600 border-purple-200',
  };

  return (
    <div className={`rounded-lg border-2 p-4 ${colorClasses[color]}`}>
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium opacity-75">{label}</p>
          <p className="text-3xl font-bold mt-1">{value}</p>
        </div>
        <div className="opacity-75">{icon}</div>
      </div>
    </div>
  );
}
