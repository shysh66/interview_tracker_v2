import { useState } from 'react';
import { Building2, Briefcase, Calendar, Activity as ActivityIcon } from 'lucide-react';
import { format } from 'date-fns';
import type { ApplicationSummary, ActivityType } from '@/types';

interface ApplicationsListProps {
  applications: ApplicationSummary[];
  onUpdate?: () => void;
}

export function ApplicationsList({ applications }: ApplicationsListProps) {
  const [filter, setFilter] = useState<'all' | 'active' | 'closed'>('all');

  const filteredApplications = applications.filter((app) => {
    if (filter === 'all') return true;
    if (filter === 'closed') {
      return app.latest_activity === 'offer' || app.latest_activity === 'rejection';
    }
    return app.latest_activity !== 'offer' && app.latest_activity !== 'rejection';
  });

  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold">Applications</h2>
        <div className="flex gap-2">
          <FilterButton
            active={filter === 'all'}
            onClick={() => setFilter('all')}
            label="All"
          />
          <FilterButton
            active={filter === 'active'}
            onClick={() => setFilter('active')}
            label="Active"
          />
          <FilterButton
            active={filter === 'closed'}
            onClick={() => setFilter('closed')}
            label="Closed"
          />
        </div>
      </div>

      {filteredApplications.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          <p>No applications yet</p>
          <p className="text-sm mt-2">Start by adding activities via the chat!</p>
        </div>
      ) : (
        <div className="space-y-3">
          {filteredApplications.map((app) => (
            <ApplicationCard key={app.id} application={app} />
          ))}
        </div>
      )}
    </div>
  );
}

interface FilterButtonProps {
  active: boolean;
  onClick: () => void;
  label: string;
}

function FilterButton({ active, onClick, label }: FilterButtonProps) {
  return (
    <button
      onClick={onClick}
      className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
        active
          ? 'bg-primary-600 text-white'
          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
      }`}
    >
      {label}
    </button>
  );
}

interface ApplicationCardProps {
  application: ApplicationSummary;
}

function ApplicationCard({ application }: ApplicationCardProps) {
  const activityLabel = getActivityLabel(application.latest_activity);
  const activityColor = getActivityColor(application.latest_activity);

  return (
    <div className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-2 mb-2">
            <Building2 className="w-5 h-5 text-gray-600" />
            <h3 className="text-lg font-semibold text-gray-800">{application.company}</h3>
          </div>
          <div className="flex items-center gap-2 text-gray-600 mb-2">
            <Briefcase className="w-4 h-4" />
            <span className="text-sm">{application.position}</span>
          </div>
          <div className="flex items-center gap-4 text-sm text-gray-500">
            <div className="flex items-center gap-1">
              <Calendar className="w-4 h-4" />
              <span>{format(new Date(application.latest_activity_date), 'MMM dd, yyyy')}</span>
            </div>
            <div className="flex items-center gap-1">
              <ActivityIcon className="w-4 h-4" />
              <span>{application.total_activities} activities</span>
            </div>
          </div>
        </div>
        <div>
          <span
            className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${activityColor}`}
          >
            {activityLabel}
          </span>
        </div>
      </div>
    </div>
  );
}

function getActivityLabel(activityType: ActivityType): string {
  const labels: Record<ActivityType, string> = {
    found_position: 'Found Position',
    sent_cv: 'CV Sent',
    cv_forwarded: 'CV Forwarded',
    screening_interview: 'Screening',
    technical_interview: 'Technical',
    director_vp_interview: 'Director/VP',
    hr_interview: 'HR Interview',
    references_check: 'References',
    offer: 'Offer',
    rejection: 'Rejected',
    other: 'Other',
  };
  return labels[activityType] || activityType;
}

function getActivityColor(activityType: ActivityType): string {
  const colors: Record<ActivityType, string> = {
    found_position: 'bg-blue-100 text-blue-800',
    sent_cv: 'bg-indigo-100 text-indigo-800',
    cv_forwarded: 'bg-purple-100 text-purple-800',
    screening_interview: 'bg-yellow-100 text-yellow-800',
    technical_interview: 'bg-orange-100 text-orange-800',
    director_vp_interview: 'bg-pink-100 text-pink-800',
    hr_interview: 'bg-cyan-100 text-cyan-800',
    references_check: 'bg-teal-100 text-teal-800',
    offer: 'bg-green-100 text-green-800',
    rejection: 'bg-red-100 text-red-800',
    other: 'bg-gray-100 text-gray-800',
  };
  return colors[activityType] || colors.other;
}
