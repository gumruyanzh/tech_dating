import React, { useState, useEffect } from 'react';
import { AnalyticsInsights, DailyAnalytics } from '../types';
import { getAnalyticsInsights } from '../services/analyticsService';

interface MatchAnalyticsDashboardProps {
  className?: string;
}

const MatchAnalyticsDashboard: React.FC<MatchAnalyticsDashboardProps> = ({ className = '' }) => {
  const [insights, setInsights] = useState<AnalyticsInsights | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [days, setDays] = useState<number>(30);

  useEffect(() => {
    fetchAnalytics();
  }, [days]);

  const fetchAnalytics = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getAnalyticsInsights(days);
      setInsights(data);
    } catch (err: any) {
      if (err.response?.status === 403) {
        setError('Premium subscription required to view analytics');
      } else if (err.response?.status === 401) {
        setError('Please log in to view analytics');
      } else {
        setError('Failed to load analytics. Please try again.');
      }
      console.error('Error fetching analytics:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  };

  if (loading) {
    return (
      <div className={`analytics-dashboard ${className}`}>
        <div className="loading-spinner">
          <p>Loading analytics...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`analytics-dashboard ${className}`}>
        <div className="error-message">
          <h3>Unable to Load Analytics</h3>
          <p>{error}</p>
        </div>
      </div>
    );
  }

  if (!insights) {
    return null;
  }

  const { summary } = insights;

  return (
    <div className={`analytics-dashboard ${className}`}>
      <div className="dashboard-header">
        <h1>Match Analytics Dashboard</h1>
        <div className="time-range-selector">
          <label htmlFor="days">Time Range:</label>
          <select
            id="days"
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
          >
            <option value={7}>Last 7 days</option>
            <option value={30}>Last 30 days</option>
            <option value={90}>Last 90 days</option>
            <option value={365}>Last year</option>
          </select>
        </div>
      </div>

      {/* Summary Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-value">{summary.total_profile_views}</div>
          <div className="stat-label">Profile Views</div>
        </div>

        <div className="stat-card">
          <div className="stat-value">{summary.total_likes_received}</div>
          <div className="stat-label">Likes Received</div>
        </div>

        <div className="stat-card">
          <div className="stat-value">{summary.total_mutual_matches}</div>
          <div className="stat-label">Mutual Matches</div>
        </div>

        <div className="stat-card highlight">
          <div className="stat-value">{summary.match_rate.toFixed(1)}%</div>
          <div className="stat-label">Match Rate</div>
        </div>

        <div className="stat-card highlight">
          <div className="stat-value">{summary.response_rate.toFixed(1)}%</div>
          <div className="stat-label">Response Rate</div>
        </div>

        <div className="stat-card">
          <div className="stat-value">{insights.average_daily_views.toFixed(1)}</div>
          <div className="stat-label">Avg Daily Views</div>
        </div>
      </div>

      {/* Insights Section */}
      <div className="insights-section">
        <h2>Key Insights</h2>
        <div className="insights-grid">
          {insights.peak_activity_day && (
            <div className="insight-card">
              <h3>Peak Activity Day</h3>
              <p className="insight-value">{insights.peak_activity_day}</p>
              <p className="insight-description">
                Your profile gets the most views on {insights.peak_activity_day}s
              </p>
            </div>
          )}

          {insights.best_match_day && (
            <div className="insight-card">
              <h3>Best Match Day</h3>
              <p className="insight-value">{formatDate(insights.best_match_day)}</p>
              <p className="insight-description">
                Your most successful day for mutual matches
              </p>
            </div>
          )}

          <div className="insight-card">
            <h3>Activity Level</h3>
            <p className="insight-value">{summary.total_likes_sent}</p>
            <p className="insight-description">Total likes sent in this period</p>
          </div>
        </div>
      </div>

      {/* Recommendations */}
      <div className="recommendations-section">
        <h2>Personalized Recommendations</h2>
        <div className="recommendation-card">
          <p>{insights.recommendation}</p>
        </div>
      </div>

      {/* Daily Analytics Chart */}
      <div className="daily-analytics-section">
        <h2>Daily Activity</h2>
        <div className="chart-container">
          <table className="analytics-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Views</th>
                <th>Likes Sent</th>
                <th>Likes Received</th>
                <th>Matches</th>
              </tr>
            </thead>
            <tbody>
              {summary.daily_analytics.slice(0, 10).map((day: DailyAnalytics) => (
                <tr key={day.date}>
                  <td>{formatDate(day.date)}</td>
                  <td>{day.profile_views}</td>
                  <td>{day.likes_sent}</td>
                  <td>{day.likes_received}</td>
                  <td>{day.mutual_matches}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Additional Metrics */}
      <div className="additional-metrics">
        <h2>Engagement Metrics</h2>
        <div className="metrics-grid">
          <div className="metric-item">
            <span className="metric-label">Total Likes Sent:</span>
            <span className="metric-value">{summary.total_likes_sent}</span>
          </div>
          <div className="metric-item">
            <span className="metric-label">Total Passes Sent:</span>
            <span className="metric-value">{summary.total_passes_sent}</span>
          </div>
          <div className="metric-item">
            <span className="metric-label">Likes Received:</span>
            <span className="metric-value">{summary.total_likes_received}</span>
          </div>
          <div className="metric-item">
            <span className="metric-label">Passes Received:</span>
            <span className="metric-value">{summary.total_passes_received}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MatchAnalyticsDashboard;
