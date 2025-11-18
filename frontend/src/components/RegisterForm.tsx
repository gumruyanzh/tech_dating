import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { registerSchema } from '../utils/validation';
import { authService } from '../services/authService';
import { RegisterFormData } from '../types';
import './RegisterForm.css';

export function RegisterForm() {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitSuccess, setSubmitSuccess] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
  } = useForm<RegisterFormData>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (data: RegisterFormData) => {
    setIsSubmitting(true);
    setSubmitError(null);

    try {
      const techStackArray = data.techStack
        ? data.techStack.split(',').map((item) => item.trim()).filter(Boolean)
        : [];

      const { confirmPassword, techStack, ...registerData } = data;

      const response = await authService.register({
        ...registerData,
        techStack: techStackArray,
      });

      // Store token in localStorage
      localStorage.setItem('token', response.token);
      localStorage.setItem('user', JSON.stringify(response.user));

      setSubmitSuccess(true);
      reset();
    } catch (error: any) {
      setSubmitError(error.response?.data?.message || error.message || 'Registration failed');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (submitSuccess) {
    return (
      <div className="success-message">
        <h2>Registration Successful!</h2>
        <p>Welcome to Tech Dating! Your account has been created.</p>
      </div>
    );
  }

  return (
    <div className="register-container">
      <h1>Create Your Account</h1>
      <p className="subtitle">Join the tech dating community</p>

      {submitError && <div className="error-banner">{submitError}</div>}

      <form onSubmit={handleSubmit(onSubmit)} className="register-form">
        <div className="form-section">
          <h2>Basic Information</h2>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="firstName">First Name *</label>
              <input
                id="firstName"
                type="text"
                {...register('firstName')}
                className={errors.firstName ? 'error' : ''}
              />
              {errors.firstName && <span className="error-text">{errors.firstName.message}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="lastName">Last Name *</label>
              <input
                id="lastName"
                type="text"
                {...register('lastName')}
                className={errors.lastName ? 'error' : ''}
              />
              {errors.lastName && <span className="error-text">{errors.lastName.message}</span>}
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="email">Email *</label>
            <input
              id="email"
              type="email"
              {...register('email')}
              className={errors.email ? 'error' : ''}
            />
            {errors.email && <span className="error-text">{errors.email.message}</span>}
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="password">Password *</label>
              <input
                id="password"
                type="password"
                {...register('password')}
                className={errors.password ? 'error' : ''}
              />
              {errors.password && <span className="error-text">{errors.password.message}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="confirmPassword">Confirm Password *</label>
              <input
                id="confirmPassword"
                type="password"
                {...register('confirmPassword')}
                className={errors.confirmPassword ? 'error' : ''}
              />
              {errors.confirmPassword && (
                <span className="error-text">{errors.confirmPassword.message}</span>
              )}
            </div>
          </div>
        </div>

        <div className="form-section">
          <h2>Profile Details</h2>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="age">Age</label>
              <input
                id="age"
                type="number"
                {...register('age')}
                className={errors.age ? 'error' : ''}
              />
              {errors.age && <span className="error-text">{errors.age.message}</span>}
            </div>

            <div className="form-group">
              <label htmlFor="gender">Gender</label>
              <input id="gender" type="text" {...register('gender')} />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="location">Location</label>
            <input id="location" type="text" {...register('location')} placeholder="City, Country" />
          </div>

          <div className="form-group">
            <label htmlFor="techStack">Tech Stack</label>
            <input
              id="techStack"
              type="text"
              {...register('techStack')}
              placeholder="JavaScript, Python, React, Node.js (comma-separated)"
            />
            <span className="hint">Enter technologies separated by commas</span>
          </div>

          <div className="form-group">
            <label htmlFor="bio">Bio</label>
            <textarea
              id="bio"
              {...register('bio')}
              rows={4}
              placeholder="Tell us about yourself..."
              className={errors.bio ? 'error' : ''}
            />
            {errors.bio && <span className="error-text">{errors.bio.message}</span>}
          </div>
        </div>

        <div className="form-section">
          <h2>Social Links (Optional)</h2>

          <div className="form-group">
            <label htmlFor="githubUrl">GitHub URL</label>
            <input
              id="githubUrl"
              type="url"
              {...register('githubUrl')}
              placeholder="https://github.com/yourusername"
              className={errors.githubUrl ? 'error' : ''}
            />
            {errors.githubUrl && <span className="error-text">{errors.githubUrl.message}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="linkedinUrl">LinkedIn URL</label>
            <input
              id="linkedinUrl"
              type="url"
              {...register('linkedinUrl')}
              placeholder="https://linkedin.com/in/yourusername"
              className={errors.linkedinUrl ? 'error' : ''}
            />
            {errors.linkedinUrl && (
              <span className="error-text">{errors.linkedinUrl.message}</span>
            )}
          </div>
        </div>

        <button type="submit" disabled={isSubmitting} className="submit-button">
          {isSubmitting ? 'Creating Account...' : 'Create Account'}
        </button>
      </form>
    </div>
  );
}
