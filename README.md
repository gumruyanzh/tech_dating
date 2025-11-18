# Tech Dating

A modern dating application for tech professionals to connect based on their technical skills, experience, and interests.

## Features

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

## Technology Stack

### Backend
- **FastAPI**: Modern, fast Python web framework
- **SQLAlchemy**: SQL toolkit and ORM
- **PostgreSQL**: Primary database
- **Pydantic**: Data validation using Python type annotations
- **Pillow**: Image processing for profile photos
- **Pytest**: Testing framework

### Frontend
- **React**: UI library
- **TypeScript**: Type-safe JavaScript
- **Axios**: HTTP client for API calls

## Project Structure

```
tech_dating/
├── backend/
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Core configuration
│   │   ├── models/        # Database models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   └── main.py        # Application entry point
│   ├── tests/             # Test suite
│   ├── uploads/           # User uploaded files
│   └── requirements.txt   # Python dependencies
└── frontend/
    ├── src/
    │   ├── components/    # React components
    │   ├── services/      # API service layer
    │   ├── types/         # TypeScript types
    │   └── App.tsx        # Main application
    ├── public/            # Static files
    └── package.json       # Node dependencies
```

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 16+
- PostgreSQL 13+

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database credentials
```

5. Run the application:
```bash
python -m app.main
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The frontend will be available at `http://localhost:3000`

### Running Tests

Backend tests:
```bash
cd backend
pytest
```

## API Endpoints

### Users
- `POST /api/v1/users/register` - Register a new user
- `POST /api/v1/users/login` - User login
- `GET /api/v1/users/me` - Get current user

### Tech Profiles
- `POST /api/v1/tech-profiles/{user_id}` - Create tech profile
- `GET /api/v1/tech-profiles/{user_id}` - Get tech profile
- `PUT /api/v1/tech-profiles/{user_id}` - Update tech profile
- `POST /api/v1/tech-profiles/{user_id}/photo` - Upload profile photo
- `GET /api/v1/tech-profiles/` - List all profiles

### Skills
- `POST /api/v1/tech-profiles/{user_id}/skills` - Add skill
- `DELETE /api/v1/tech-profiles/{user_id}/skills/{skill_id}` - Delete skill

### Work Experience
- `POST /api/v1/tech-profiles/{user_id}/experiences` - Add work experience
- `DELETE /api/v1/tech-profiles/{user_id}/experiences/{experience_id}` - Delete experience

## Database Schema

### Users Table
- id (Primary Key)
- email (Unique)
- hashed_password
- full_name
- is_active
- created_at, updated_at

### Tech Profiles Table
- id (Primary Key)
- user_id (Foreign Key to Users, Unique)
- bio
- profile_photo_url
- github_url, linkedin_url, portfolio_url
- years_of_experience
- job_title, company
- created_at, updated_at

### Tech Skills Table
- id (Primary Key)
- tech_profile_id (Foreign Key)
- skill_name
- proficiency_level
- years_used
- category

### Work Experiences Table
- id (Primary Key)
- tech_profile_id (Foreign Key)
- company, job_title
- description
- start_date, end_date
- is_current
- technologies_used

## Features Implemented (TDP-2)

✅ User registration and authentication
✅ Tech profile creation with comprehensive fields
✅ Profile photo upload with image optimization
✅ Technical skills management with proficiency levels
✅ Work experience tracking with timeline
✅ Social links integration (GitHub, LinkedIn, Portfolio)
✅ RESTful API with automatic documentation
✅ Comprehensive test suite
✅ React frontend with TypeScript
✅ Responsive UI design

## Future Enhancements

- JWT authentication for secure API access
- Profile matching algorithm based on skills
- Real-time chat between matches
- Advanced search and filtering
- Recommendations engine
- Mobile app (React Native)
- Integration with GitHub API for automatic skill detection

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write/update tests
5. Submit a pull request

## License

This project is proprietary and confidential.
