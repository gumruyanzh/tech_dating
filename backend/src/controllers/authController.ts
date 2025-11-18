import { Request, Response, NextFunction } from 'express';
import prisma from '../utils/prisma';
import { hashPassword } from '../utils/password';
import { generateToken } from '../utils/jwt';
import { createUserSchema } from '../utils/validation';
import { AppError } from '../middleware/errorHandler';
import { CreateUserDto, UserResponse, AuthResponse } from '../types';

const mapUserToResponse = (user: any): UserResponse => ({
  id: user.id,
  email: user.email,
  firstName: user.firstName,
  lastName: user.lastName,
  age: user.age,
  gender: user.gender,
  location: user.location,
  techStack: user.techStack,
  bio: user.bio,
  githubUrl: user.githubUrl,
  linkedinUrl: user.linkedinUrl,
  createdAt: user.createdAt,
});

export const register = async (
  req: Request,
  res: Response,
  next: NextFunction
): Promise<void> => {
  try {
    // Validate request body
    const validatedData = createUserSchema.parse(req.body);

    // Check if user already exists
    const existingUser = await prisma.user.findUnique({
      where: { email: validatedData.email },
    });

    if (existingUser) {
      throw new AppError(409, 'User with this email already exists');
    }

    // Hash password
    const hashedPassword = await hashPassword(validatedData.password);

    // Create user
    const user = await prisma.user.create({
      data: {
        email: validatedData.email,
        password: hashedPassword,
        firstName: validatedData.firstName,
        lastName: validatedData.lastName,
        age: validatedData.age,
        gender: validatedData.gender,
        location: validatedData.location,
        techStack: validatedData.techStack || [],
        bio: validatedData.bio,
        githubUrl: validatedData.githubUrl || undefined,
        linkedinUrl: validatedData.linkedinUrl || undefined,
      },
    });

    // Generate JWT token
    const token = generateToken({
      userId: user.id,
      email: user.email,
    });

    // Prepare response
    const response: AuthResponse = {
      user: mapUserToResponse(user),
      token,
    };

    res.status(201).json({
      status: 'success',
      data: response,
    });
  } catch (error) {
    next(error);
  }
};
