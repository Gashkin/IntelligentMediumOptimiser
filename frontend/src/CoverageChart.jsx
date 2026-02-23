import React from 'react';

const CoverageChart = ({ coverage }) => {
  if (!coverage) {
    return null;
  }

  const totalTags = Object.values(coverage).reduce((sum, count) => sum + count, 0);

  return (
    <div className="coverage-chart">
      <h4>Knowledge Coverage</h4>
      {Object.entries(coverage).map(([pillar, count]) => {
        const percentage = totalTags > 0 ? Math.round((count / totalTags) * 100) : 0;
        return (
          <div key={pillar} className="coverage-item">
            <div className="coverage-label">
              <span>{pillar}</span>
              <span>{percentage}%</span>
            </div>
            <div className="progress-bar-container">
              <div 
                className="progress-bar" 
                style={{ width: `${percentage}%` }}
              ></div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default CoverageChart;