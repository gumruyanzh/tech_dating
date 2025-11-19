import React, { useEffect, useState } from 'react';
import { TechProfile } from '../types';
import { getTechProfile } from '../services/api';

interface TechProfileViewProps {
  userId: number;
}

const TechProfileView: React.FC<TechProfileViewProps> = ({ userId }) => {
  const [profile, setProfile] = useState<TechProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchProfile = async () => {
      try {
        const data = await getTechProfile(userId);
        setProfile(data);
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Failed to load profile');
      } finally {
        setLoading(false);
      }
    };

    fetchProfile();
  }, [userId]);

  if (loading) {
    return <div className="loading">Loading profile...</div>;
  }

  if (error) {
    return <div className="error-message">{error}</div>;
  }

  if (!profile) {
    return <div>No profile found</div>;
  }

  const getThemeClass = (theme?: string) => {
    return theme ? `theme-${theme}` : '';
  };

  return (
    <div className={`tech-profile-view ${getThemeClass(profile.nature_theme)}`}>
      <div className="profile-header">
        {profile.profile_photo_url && (
          <img
            src={`http://localhost:8000/${profile.profile_photo_url}`}
            alt="Profile"
            className="profile-photo"
          />
        )}

        <div className="profile-info">
          {profile.job_title && <h2>{profile.job_title}</h2>}
          {profile.company && <p className="company">{profile.company}</p>}
          <p className="experience">{profile.years_of_experience} years of experience</p>
        </div>
      </div>

      {profile.nature_theme && (
        <section className="nature-theme-section">
          <h3>Nature Connection</h3>
          <div className="nature-display">
            <div className="theme-badge">
              <span className="theme-label">Theme:</span>
              <span className="theme-value">{profile.nature_theme}</span>
            </div>
            {profile.nature_elements && (
              <div className="nature-elements">
                <span className="elements-label">Favorite Elements:</span>
                <div className="elements-list">
                  {profile.nature_elements.split(',').map((element, index) => (
                    <span key={index} className="element-badge">
                      {element}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </section>
      )}

      {profile.bio && (
        <section className="bio-section">
          <h3>About</h3>
          <p>{profile.bio}</p>
        </section>
      )}

      <section className="links-section">
        <h3>Links</h3>
        <div className="social-links">
          {profile.github_url && (
            <a href={profile.github_url} target="_blank" rel="noopener noreferrer">
              GitHub
            </a>
          )}
          {profile.linkedin_url && (
            <a href={profile.linkedin_url} target="_blank" rel="noopener noreferrer">
              LinkedIn
            </a>
          )}
          {profile.portfolio_url && (
            <a href={profile.portfolio_url} target="_blank" rel="noopener noreferrer">
              Portfolio
            </a>
          )}
        </div>
      </section>

      {profile.skills.length > 0 && (
        <section className="skills-section">
          <h3>Technical Skills</h3>
          <div className="skills-grid">
            {profile.skills.map((skill) => (
              <div key={skill.id} className="skill-card">
                <h4>{skill.skill_name}</h4>
                <p className="proficiency">{skill.proficiency_level}</p>
                <p className="years">{skill.years_used} years</p>
                {skill.category && <span className="category">{skill.category}</span>}
              </div>
            ))}
          </div>
        </section>
      )}

      {profile.work_experiences.length > 0 && (
        <section className="experience-section">
          <h3>Work Experience</h3>
          <div className="experience-timeline">
            {profile.work_experiences.map((exp) => (
              <div key={exp.id} className="experience-card">
                <h4>{exp.job_title}</h4>
                <p className="company">{exp.company}</p>
                <p className="dates">
                  {exp.start_date} - {exp.is_current ? 'Present' : exp.end_date}
                </p>
                {exp.description && <p className="description">{exp.description}</p>}
                {exp.technologies_used && (
                  <div className="technologies">
                    <strong>Technologies:</strong> {exp.technologies_used}
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

export default TechProfileView;
