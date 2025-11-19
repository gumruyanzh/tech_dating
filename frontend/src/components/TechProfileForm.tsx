import React, { useState } from 'react';
import { TechProfile, TechSkill, WorkExperience, NatureTheme } from '../types';
import { createTechProfile, uploadProfilePhoto } from '../services/api';
import NatureThemeSelector from './NatureThemeSelector';

interface TechProfileFormProps {
  userId: number;
  onSuccess: () => void;
}

const TechProfileForm: React.FC<TechProfileFormProps> = ({ userId, onSuccess }) => {
  const [profile, setProfile] = useState<TechProfile>({
    bio: '',
    github_url: '',
    linkedin_url: '',
    portfolio_url: '',
    years_of_experience: 0,
    job_title: '',
    company: '',
    nature_theme: '',
    nature_elements: '',
    skills: [],
    work_experiences: [],
  });

  const [selectedElements, setSelectedElements] = useState<string[]>([]);

  const [currentSkill, setCurrentSkill] = useState<TechSkill>({
    skill_name: '',
    proficiency_level: 'intermediate',
    years_used: 0,
    category: '',
  });

  const [currentExperience, setCurrentExperience] = useState<WorkExperience>({
    company: '',
    job_title: '',
    description: '',
    start_date: '',
    end_date: '',
    is_current: false,
    technologies_used: '',
  });

  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleProfileChange = (field: keyof TechProfile, value: any) => {
    setProfile({ ...profile, [field]: value });
  };

  const handleThemeChange = (theme: NatureTheme) => {
    setProfile({ ...profile, nature_theme: theme });
    setSelectedElements([]); // Reset elements when theme changes
  };

  const handleElementsChange = (elements: string[]) => {
    setSelectedElements(elements);
    setProfile({ ...profile, nature_elements: elements.join(',') });
  };

  const addSkill = () => {
    if (currentSkill.skill_name.trim()) {
      setProfile({
        ...profile,
        skills: [...profile.skills, { ...currentSkill }],
      });
      setCurrentSkill({
        skill_name: '',
        proficiency_level: 'intermediate',
        years_used: 0,
        category: '',
      });
    }
  };

  const removeSkill = (index: number) => {
    setProfile({
      ...profile,
      skills: profile.skills.filter((_, i) => i !== index),
    });
  };

  const addExperience = () => {
    if (currentExperience.company.trim() && currentExperience.job_title.trim()) {
      setProfile({
        ...profile,
        work_experiences: [...profile.work_experiences, { ...currentExperience }],
      });
      setCurrentExperience({
        company: '',
        job_title: '',
        description: '',
        start_date: '',
        end_date: '',
        is_current: false,
        technologies_used: '',
      });
    }
  };

  const removeExperience = (index: number) => {
    setProfile({
      ...profile,
      work_experiences: profile.work_experiences.filter((_, i) => i !== index),
    });
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      // Create tech profile
      await createTechProfile(userId, profile);

      // Upload photo if selected
      if (selectedFile) {
        await uploadProfilePhoto(userId, selectedFile);
      }

      onSuccess();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create profile');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="tech-profile-form">
      <h2>Create Your Tech Profile</h2>

      {error && <div className="error-message">{error}</div>}

      <form onSubmit={handleSubmit}>
        {/* Basic Info */}
        <section>
          <h3>Basic Information</h3>

          <div className="form-group">
            <label>Bio</label>
            <textarea
              value={profile.bio || ''}
              onChange={(e) => handleProfileChange('bio', e.target.value)}
              placeholder="Tell us about yourself..."
              rows={4}
            />
          </div>

          <div className="form-group">
            <label>Profile Photo</label>
            <input type="file" accept="image/*" onChange={handleFileChange} />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Current Job Title</label>
              <input
                type="text"
                value={profile.job_title || ''}
                onChange={(e) => handleProfileChange('job_title', e.target.value)}
                placeholder="e.g., Senior Software Engineer"
              />
            </div>

            <div className="form-group">
              <label>Current Company</label>
              <input
                type="text"
                value={profile.company || ''}
                onChange={(e) => handleProfileChange('company', e.target.value)}
                placeholder="e.g., Tech Corp"
              />
            </div>
          </div>

          <div className="form-group">
            <label>Years of Experience</label>
            <input
              type="number"
              min="0"
              value={profile.years_of_experience}
              onChange={(e) => handleProfileChange('years_of_experience', parseInt(e.target.value) || 0)}
            />
          </div>
        </section>

        {/* Nature Theme */}
        <section>
          <NatureThemeSelector
            selectedTheme={profile.nature_theme}
            selectedElements={selectedElements}
            onThemeChange={handleThemeChange}
            onElementsChange={handleElementsChange}
          />
        </section>

        {/* Social Links */}
        <section>
          <h3>Social Links</h3>

          <div className="form-group">
            <label>GitHub URL</label>
            <input
              type="url"
              value={profile.github_url || ''}
              onChange={(e) => handleProfileChange('github_url', e.target.value)}
              placeholder="https://github.com/yourusername"
            />
          </div>

          <div className="form-group">
            <label>LinkedIn URL</label>
            <input
              type="url"
              value={profile.linkedin_url || ''}
              onChange={(e) => handleProfileChange('linkedin_url', e.target.value)}
              placeholder="https://linkedin.com/in/yourusername"
            />
          </div>

          <div className="form-group">
            <label>Portfolio URL</label>
            <input
              type="url"
              value={profile.portfolio_url || ''}
              onChange={(e) => handleProfileChange('portfolio_url', e.target.value)}
              placeholder="https://yourportfolio.com"
            />
          </div>
        </section>

        {/* Skills */}
        <section>
          <h3>Technical Skills</h3>

          <div className="skills-list">
            {profile.skills.map((skill, index) => (
              <div key={index} className="skill-item">
                <span>{skill.skill_name}</span>
                <span>({skill.proficiency_level})</span>
                <span>{skill.years_used} years</span>
                <button type="button" onClick={() => removeSkill(index)}>Remove</button>
              </div>
            ))}
          </div>

          <div className="add-skill-form">
            <input
              type="text"
              placeholder="Skill name (e.g., Python)"
              value={currentSkill.skill_name}
              onChange={(e) => setCurrentSkill({ ...currentSkill, skill_name: e.target.value })}
            />

            <select
              value={currentSkill.proficiency_level}
              onChange={(e) => setCurrentSkill({ ...currentSkill, proficiency_level: e.target.value as any })}
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
              <option value="expert">Expert</option>
            </select>

            <input
              type="number"
              min="0"
              placeholder="Years"
              value={currentSkill.years_used}
              onChange={(e) => setCurrentSkill({ ...currentSkill, years_used: parseInt(e.target.value) || 0 })}
            />

            <input
              type="text"
              placeholder="Category (optional)"
              value={currentSkill.category}
              onChange={(e) => setCurrentSkill({ ...currentSkill, category: e.target.value })}
            />

            <button type="button" onClick={addSkill}>Add Skill</button>
          </div>
        </section>

        {/* Work Experience */}
        <section>
          <h3>Work Experience</h3>

          <div className="experience-list">
            {profile.work_experiences.map((exp, index) => (
              <div key={index} className="experience-item">
                <h4>{exp.job_title} at {exp.company}</h4>
                <p>{exp.start_date} - {exp.is_current ? 'Present' : exp.end_date}</p>
                <p>{exp.description}</p>
                <p>Technologies: {exp.technologies_used}</p>
                <button type="button" onClick={() => removeExperience(index)}>Remove</button>
              </div>
            ))}
          </div>

          <div className="add-experience-form">
            <input
              type="text"
              placeholder="Company"
              value={currentExperience.company}
              onChange={(e) => setCurrentExperience({ ...currentExperience, company: e.target.value })}
            />

            <input
              type="text"
              placeholder="Job Title"
              value={currentExperience.job_title}
              onChange={(e) => setCurrentExperience({ ...currentExperience, job_title: e.target.value })}
            />

            <textarea
              placeholder="Description"
              value={currentExperience.description}
              onChange={(e) => setCurrentExperience({ ...currentExperience, description: e.target.value })}
              rows={2}
            />

            <input
              type="text"
              placeholder="Start Date (YYYY-MM)"
              value={currentExperience.start_date}
              onChange={(e) => setCurrentExperience({ ...currentExperience, start_date: e.target.value })}
            />

            <input
              type="text"
              placeholder="End Date (YYYY-MM)"
              value={currentExperience.end_date}
              onChange={(e) => setCurrentExperience({ ...currentExperience, end_date: e.target.value })}
              disabled={currentExperience.is_current}
            />

            <label>
              <input
                type="checkbox"
                checked={currentExperience.is_current}
                onChange={(e) => setCurrentExperience({ ...currentExperience, is_current: e.target.checked })}
              />
              Currently working here
            </label>

            <input
              type="text"
              placeholder="Technologies used"
              value={currentExperience.technologies_used}
              onChange={(e) => setCurrentExperience({ ...currentExperience, technologies_used: e.target.value })}
            />

            <button type="button" onClick={addExperience}>Add Experience</button>
          </div>
        </section>

        <button type="submit" disabled={loading} className="submit-button">
          {loading ? 'Creating Profile...' : 'Create Profile'}
        </button>
      </form>
    </div>
  );
};

export default TechProfileForm;
