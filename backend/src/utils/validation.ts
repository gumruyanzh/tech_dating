import { z } from 'zod';

export const createUserSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z
    .string()
    .min(8, 'Password must be at least 8 characters')
    .regex(
      /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/,
      'Password must contain at least one uppercase letter, one lowercase letter, and one number'
    ),
  firstName: z.string().min(1, 'First name is required').max(50, 'First name is too long'),
  lastName: z.string().min(1, 'Last name is required').max(50, 'Last name is too long'),
  age: z.number().int().min(18, 'Must be at least 18 years old').max(120).optional(),
  gender: z.string().max(50).optional(),
  location: z.string().max(100).optional(),
  techStack: z.array(z.string()).max(20, 'Too many tech stack items').optional(),
  bio: z.string().max(1000, 'Bio is too long').optional(),
  githubUrl: z.string().url('Invalid GitHub URL').optional().or(z.literal('')),
  linkedinUrl: z.string().url('Invalid LinkedIn URL').optional().or(z.literal('')),
});

export type CreateUserInput = z.infer<typeof createUserSchema>;
