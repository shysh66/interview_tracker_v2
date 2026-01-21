import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from 'recharts';
import type { ActivityStats, ActivityType } from '@/types';

interface ActivityChartProps {
  data: ActivityStats[];
}

export function ActivityChart({ data }: ActivityChartProps) {
  const chartData = data.map((item) => ({
    name: getActivityLabel(item.activity_type),
    count: item.count,
    color: getActivityColor(item.activity_type),
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis
          dataKey="name"
          angle={-45}
          textAnchor="end"
          height={100}
          interval={0}
          tick={{ fontSize: 12 }}
        />
        <YAxis />
        <Tooltip />
        <Bar dataKey="count" radius={[8, 8, 0, 0]}>
          {chartData.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}

function getActivityLabel(activityType: ActivityType): string {
  const labels: Record<ActivityType, string> = {
    found_position: 'Found',
    sent_cv: 'CV Sent',
    cv_forwarded: 'Forwarded',
    screening_interview: 'Screening',
    technical_interview: 'Technical',
    director_vp_interview: 'Director',
    hr_interview: 'HR',
    references_check: 'References',
    offer: 'Offer',
    rejection: 'Rejected',
    other: 'Other',
  };
  return labels[activityType] || activityType;
}

function getActivityColor(activityType: ActivityType): string {
  const colors: Record<ActivityType, string> = {
    found_position: '#3b82f6',
    sent_cv: '#6366f1',
    cv_forwarded: '#8b5cf6',
    screening_interview: '#eab308',
    technical_interview: '#f97316',
    director_vp_interview: '#ec4899',
    hr_interview: '#06b6d4',
    references_check: '#14b8a6',
    offer: '#22c55e',
    rejection: '#ef4444',
    other: '#6b7280',
  };
  return colors[activityType] || colors.other;
}
