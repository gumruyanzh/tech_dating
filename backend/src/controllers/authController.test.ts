import { Request, Response, NextFunction } from 'express';
import { register } from './authController';
import prisma from '../utils/prisma';
import * as passwordUtils from '../utils/password';
import * as jwtUtils from '../utils/jwt';

jest.mock('../utils/prisma', () => ({
  __esModule: true,
  default: {
    user: {
      findUnique: jest.fn(),
      create: jest.fn(),
    },
  },
}));

jest.mock('../utils/password');
jest.mock('../utils/jwt');

describe('AuthController', () => {
  let mockRequest: Partial<Request>;
  let mockResponse: Partial<Response>;
  let mockNext: NextFunction;

  beforeEach(() => {
    mockRequest = {
      body: {},
    };
    mockResponse = {
      status: jest.fn().mockReturnThis(),
      json: jest.fn().mockReturnThis(),
    };
    mockNext = jest.fn();
    jest.clearAllMocks();
  });

  describe('register', () => {
    const validUserData = {
      email: 'test@example.com',
      password: 'Test1234',
      firstName: 'John',
      lastName: 'Doe',
      age: 25,
      gender: 'Male',
      location: 'San Francisco, CA',
      techStack: ['JavaScript', 'TypeScript', 'React'],
      bio: 'Software engineer passionate about tech',
      githubUrl: 'https://github.com/johndoe',
      linkedinUrl: 'https://linkedin.com/in/johndoe',
    };

    it('should successfully register a new user with valid data', async () => {
      mockRequest.body = validUserData;

      const mockUser = {
        id: '123',
        ...validUserData,
        password: 'hashed_password',
        createdAt: new Date(),
        updatedAt: new Date(),
      };

      (prisma.user.findUnique as jest.Mock).mockResolvedValue(null);
      (passwordUtils.hashPassword as jest.Mock).mockResolvedValue('hashed_password');
      (prisma.user.create as jest.Mock).mockResolvedValue(mockUser);
      (jwtUtils.generateToken as jest.Mock).mockReturnValue('jwt_token');

      await register(mockRequest as Request, mockResponse as Response, mockNext);

      expect(prisma.user.findUnique).toHaveBeenCalledWith({
        where: { email: validUserData.email },
      });
      expect(passwordUtils.hashPassword).toHaveBeenCalledWith(validUserData.password);
      expect(prisma.user.create).toHaveBeenCalled();
      expect(mockResponse.status).toHaveBeenCalledWith(201);
      expect(mockResponse.json).toHaveBeenCalledWith({
        status: 'success',
        data: expect.objectContaining({
          user: expect.objectContaining({
            email: validUserData.email,
            firstName: validUserData.firstName,
          }),
          token: 'jwt_token',
        }),
      });
    });

    it('should register user with only required fields', async () => {
      const minimalUserData = {
        email: 'minimal@example.com',
        password: 'Test1234',
        firstName: 'Jane',
        lastName: 'Smith',
      };

      mockRequest.body = minimalUserData;

      const mockUser = {
        id: '456',
        ...minimalUserData,
        password: 'hashed_password',
        techStack: [],
        createdAt: new Date(),
        updatedAt: new Date(),
      };

      (prisma.user.findUnique as jest.Mock).mockResolvedValue(null);
      (passwordUtils.hashPassword as jest.Mock).mockResolvedValue('hashed_password');
      (prisma.user.create as jest.Mock).mockResolvedValue(mockUser);
      (jwtUtils.generateToken as jest.Mock).mockReturnValue('jwt_token');

      await register(mockRequest as Request, mockResponse as Response, mockNext);

      expect(mockResponse.status).toHaveBeenCalledWith(201);
      expect(prisma.user.create).toHaveBeenCalled();
    });

    it('should handle validation errors for invalid data', async () => {
      mockRequest.body = {
        email: 'invalid-email',
        password: 'short',
        firstName: '',
      };

      await register(mockRequest as Request, mockResponse as Response, mockNext);

      expect(mockNext).toHaveBeenCalled();
      expect(mockResponse.status).not.toHaveBeenCalled();
    });

    it('should handle duplicate email error', async () => {
      mockRequest.body = validUserData;

      (prisma.user.findUnique as jest.Mock).mockResolvedValue({
        id: '789',
        email: validUserData.email,
      });

      await register(mockRequest as Request, mockResponse as Response, mockNext);

      expect(mockNext).toHaveBeenCalled();
      expect(passwordUtils.hashPassword).not.toHaveBeenCalled();
      expect(prisma.user.create).not.toHaveBeenCalled();
    });

    it('should handle database errors', async () => {
      mockRequest.body = validUserData;

      (prisma.user.findUnique as jest.Mock).mockResolvedValue(null);
      (passwordUtils.hashPassword as jest.Mock).mockResolvedValue('hashed_password');
      (prisma.user.create as jest.Mock).mockRejectedValue(new Error('Database error'));

      await register(mockRequest as Request, mockResponse as Response, mockNext);

      expect(mockNext).toHaveBeenCalledWith(expect.any(Error));
    });
  });
});
