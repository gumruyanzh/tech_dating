# Tech Dating

A modern dating platform designed specifically for tech professionals to connect and build meaningful relationships.

## Features

### User Account Creation (TDP-1)
- User registration with secure authentication
- Secure password hashing with bcrypt
- JWT-based authentication
- Comprehensive profile fields including:
  - Basic info (name, email, age, gender, location)
  - Tech stack preferences
  - Bio and personal description
  - Social links (GitHub, LinkedIn)
- Input validation on both frontend and backend
- Responsive React UI with form validation

### User Tech Profile (TDP-2)
- **Comprehensive Profile Creation**: Users can build detailed tech profiles including:
  - Personal bio and basic information
  - Profile photo upload with automatic optimization
  - Current job title and company
  - Years of experience
  - Social links (GitHub, LinkedIn, Portfolio)

- **Technical Skills Management**:
  - Add multiple skills with proficiency levels (beginner, intermediate, advanced, expert)
  - Track years of experience per skill
  - Categorize skills (programming languages, frameworks, tools, databases, etc.)
  - Easy add/remove functionality

- **Work Experience Tracking**:
  - Detailed work history with company, job title, and description
  - Date ranges with support for current positions
  - Technologies used per position
  - Timeline view of career progression

### Swipe & Match System (TDP-31)
- **Smart Swipe Functionality**:
  - Swipe left to pass, right to like profiles
  - Automatic match detection on mutual likes
  - Profile availability filtering (never see the same profile twice)

- **Premium User Benefits**:
  - **Unlimited swipes** for premium users
  - Free users limited to 50 swipes per day
  - Automatic daily limit reset at midnight
  - Premium status with expiration tracking

- **Match Management**:
  - View all your matches in one place
  - Real-time match notifications
  - Match history tracking

- **Swipe Statistics**:
  - Total swipes, likes, and passes
  - Match success rate
  - Daily swipe usage tracking

## Tech Stack

### Backend
- **Runtime**: Node.js with TypeScript
- **Framework**: Express.js (Node.js) / FastAPI (Python)
- **Database**: PostgreSQL with Prisma ORM
- **Authentication**: JWT (JSON Web Tokens)
- **Password Hashing**: bcrypt
- **Validation**: Zod
- **Testing**: Jest with Supertest

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Form Handling**: React Hook Form
- **Validation**: Zod with @hookform/resolvers
- **HTTP Client**: Axios
- **Testing**: Vitest

## Project Structure

```
tech_dating/
├── backend/
│   ├── prisma/
│   │   └── schema.prisma          # Database schema
│   ├── src/
│   │   ├── controllers/           # Route controllers
│   │   ├── middleware/            # Express middleware
│   │   ├── routes/                # API routes
│   │   ├── types/                 # TypeScript type definitions
│   │   ├── utils/                 # Utility functions
│   │   └── server.ts              # Express app entry point
│   ├── uploads/                   # User uploaded files
│   ├── package.json
│   └── tsconfig.json
├── frontend/
│   ├── src/
│   │   ├── components/            # React components
│   │   ├── services/              # API services
│   │   ├── types/                 # TypeScript types
│   │   ├── utils/                 # Utility functions
│   │   ├── App.tsx                # Main App component
│   │   └── main.tsx               # Entry point
│   ├── package.json
│   └── vite.config.ts
└── package.json                   # Root package.json
```

## Getting Started

### Prerequisites

- Node.js (v18 or higher)
- PostgreSQL (v14 or higher)
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/gumruyanzh/tech_dating.git
   cd tech_dating
   ```

2. **Install dependencies**
   ```bash
   npm run setup
   ```
   This will install dependencies for root, backend, and frontend.

3. **Set up environment variables**

   Backend:
   ```bash
   cd backend
   cp .env.example .env
   ```

   Edit `backend/.env` with your database credentials:
   ```env
   PORT=3000
   NODE_ENV=development
   DATABASE_URL="postgresql://username:password@localhost:5432/tech_dating?schema=public"
   JWT_SECRET=your-secret-key-here
   JWT_EXPIRES_IN=7d
   CORS_ORIGIN=http://localhost:5173
   ```

   Frontend:
   ```bash
   cd frontend
   cp .env.example .env
   ```

4. **Set up the database**
   ```bash
   cd backend
   npm run prisma:generate
   npm run prisma:migrate
   ```

5. **Start the development servers**

   From the root directory:
   ```bash
   npm run dev
   ```

   Or start them separately:
   ```bash
   # Terminal 1 - Backend
   npm run dev:backend

   # Terminal 2 - Frontend
   npm run dev:frontend
   ```

   - Backend API: http://localhost:3000
   - Frontend: http://localhost:5173

## API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePass123",
  "firstName": "John",
  "lastName": "Doe",
  "age": 28,
  "gender": "Male",
  "location": "San Francisco, CA",
  "techStack": ["JavaScript", "Python", "React"],
  "bio": "Full-stack developer passionate about building great products",
  "githubUrl": "https://github.com/johndoe",
  "linkedinUrl": "https://linkedin.com/in/johndoe"
}
```

**Response (201 Created):**
```json
{
  "status": "success",
  "data": {
    "user": {
      "id": "uuid",
      "email": "user@example.com",
      "firstName": "John",
      "lastName": "Doe",
      "age": 28,
      "gender": "Male",
      "location": "San Francisco, CA",
      "techStack": ["JavaScript", "Python", "React"],
      "bio": "Full-stack developer passionate about building great products",
      "githubUrl": "https://github.com/johndoe",
      "linkedinUrl": "https://linkedin.com/in/johndoe",
      "createdAt": "2024-01-01T00:00:00.000Z"
    },
    "token": "jwt_token_here"
  }
}
```

**Error Responses:**
- `400 Bad Request`: Validation errors
- `409 Conflict`: Email already exists
- `500 Internal Server Error`: Server error

### Swipe Endpoints (TDP-31)

#### Get Swipe Limit
```http
GET /api/v1/swipes/limit
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "swipes_today": 10,
  "swipes_remaining": 40,
  "is_premium": false,
  "daily_limit": 50
}
```

**Premium User Response:**
```json
{
  "swipes_today": 150,
  "swipes_remaining": null,
  "is_premium": true,
  "daily_limit": null
}
```
*Note: `null` values indicate unlimited swipes for premium users*

#### Create Swipe
```http
POST /api/v1/swipes/
Authorization: Bearer <token>
Content-Type: application/json

{
  "swiped_profile_id": 123,
  "direction": "right"
}
```

**Response (201 Created):**
```json
{
  "id": 456,
  "user_id": 789,
  "swiped_profile_id": 123,
  "direction": "right",
  "created_at": "2024-01-01T00:00:00Z",
  "is_match": true
}
```

**Error Responses:**
- `400 Bad Request`: Invalid direction or swiping on own profile
- `404 Not Found`: Profile not found
- `409 Conflict`: Already swiped on this profile
- `429 Too Many Requests`: Daily swipe limit reached (free users only)

#### Get Swipe Statistics
```http
GET /api/v1/swipes/stats
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "total_swipes": 120,
  "total_likes": 80,
  "total_passes": 40,
  "total_matches": 25,
  "swipes_today": 10
}
```

#### Get Matches
```http
GET /api/v1/swipes/matches
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "user_id": 789,
    "matched_user_id": 123,
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

#### Get Available Profiles
```http
GET /api/v1/swipes/available-profiles?skip=0&limit=20
Authorization: Bearer <token>
```

Returns profiles that the user hasn't swiped on yet.

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "user_id": 123,
    "bio": "Full-stack developer...",
    "profile_photo_url": "/uploads/photo.jpg",
    "years_of_experience": 5,
    "job_title": "Senior Developer",
    "skills": [...],
    "work_experiences": [...]
  }
]
```

### Health Check
```http
GET /health
```

Returns server status.

## Validation Rules

### User Registration

**Required Fields:**
- `email`: Valid email format
- `password`: Minimum 8 characters, must contain uppercase, lowercase, and number
- `firstName`: 1-50 characters
- `lastName`: 1-50 characters

**Optional Fields:**
- `age`: Integer between 18-120
- `gender`: String up to 50 characters
- `location`: String up to 100 characters
- `techStack`: Array of strings (max 20 items)
- `bio`: String up to 1000 characters
- `githubUrl`: Valid URL format
- `linkedinUrl`: Valid URL format

## Testing

### Backend Tests
```bash
cd backend
npm test                # Run all tests
npm run test:watch     # Watch mode
```

### Frontend Tests
```bash
cd frontend
npm test                # Run all tests
npm run test:ui        # Run with UI
```

## Development

### Database Management

**Generate Prisma Client:**
```bash
cd backend
npm run prisma:generate
```

**Create Migration:**
```bash
cd backend
npm run prisma:migrate
```

**Open Prisma Studio:**
```bash
cd backend
npm run prisma:studio
```

### Build for Production

```bash
# Build everything
npm run build

# Build separately
npm run build:backend
npm run build:frontend
```

## Security Features

- Passwords hashed using bcrypt (10 salt rounds)
- JWT tokens for stateless authentication
- Input validation on both client and server
- CORS protection
- SQL injection protection via Prisma ORM
- XSS protection through React's built-in escaping

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Write/update tests
5. Push to the branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For issues, questions, or contributions, please open an issue in the GitHub repository.
