import pytest
from fastapi.testclient import TestClient


class TestTechProfiles:
    """Test suite for tech profile endpoints"""

    def test_create_user_and_tech_profile(self, client: TestClient):
        """Test creating a user and their tech profile"""
        # Create user
        user_data = {
            "email": "test@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        assert response.status_code == 201
        user = response.json()
        user_id = user["id"]

        # Create tech profile
        profile_data = {
            "bio": "Passionate full-stack developer",
            "github_url": "https://github.com/testdev",
            "linkedin_url": "https://linkedin.com/in/testdev",
            "portfolio_url": "https://testdev.com",
            "years_of_experience": 5,
            "job_title": "Senior Software Engineer",
            "company": "Tech Corp",
            "skills": [
                {
                    "skill_name": "Python",
                    "proficiency_level": "expert",
                    "years_used": 5,
                    "category": "programming_language"
                },
                {
                    "skill_name": "FastAPI",
                    "proficiency_level": "advanced",
                    "years_used": 2,
                    "category": "framework"
                }
            ],
            "work_experiences": [
                {
                    "company": "Tech Corp",
                    "job_title": "Senior Software Engineer",
                    "description": "Building scalable web applications",
                    "start_date": "2020-01",
                    "end_date": None,
                    "is_current": True,
                    "technologies_used": "Python, FastAPI, PostgreSQL, Docker"
                }
            ]
        }

        response = client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)
        assert response.status_code == 201
        profile = response.json()

        assert profile["user_id"] == user_id
        assert profile["bio"] == profile_data["bio"]
        assert profile["github_url"] == profile_data["github_url"]
        assert profile["years_of_experience"] == 5
        assert len(profile["skills"]) == 2
        assert len(profile["work_experiences"]) == 1

    def test_get_tech_profile(self, client: TestClient):
        """Test retrieving a tech profile"""
        # Create user
        user_data = {
            "email": "test2@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer 2"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        user_id = response.json()["id"]

        # Create tech profile
        profile_data = {
            "bio": "Backend specialist",
            "years_of_experience": 3,
            "skills": []
        }
        client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # Get tech profile
        response = client.get(f"/api/v1/tech-profiles/{user_id}")
        assert response.status_code == 200
        profile = response.json()
        assert profile["bio"] == "Backend specialist"
        assert profile["years_of_experience"] == 3

    def test_update_tech_profile(self, client: TestClient):
        """Test updating a tech profile"""
        # Create user and profile
        user_data = {
            "email": "test3@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer 3"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        user_id = response.json()["id"]

        profile_data = {
            "bio": "Initial bio",
            "years_of_experience": 2,
            "skills": []
        }
        client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # Update profile
        update_data = {
            "bio": "Updated bio with more details",
            "years_of_experience": 3,
            "job_title": "Lead Developer"
        }
        response = client.put(f"/api/v1/tech-profiles/{user_id}", json=update_data)
        assert response.status_code == 200
        profile = response.json()
        assert profile["bio"] == "Updated bio with more details"
        assert profile["years_of_experience"] == 3
        assert profile["job_title"] == "Lead Developer"

    def test_add_skill_to_profile(self, client: TestClient):
        """Test adding a skill to a tech profile"""
        # Create user and profile
        user_data = {
            "email": "test4@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer 4"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        user_id = response.json()["id"]

        profile_data = {"bio": "Developer", "skills": []}
        client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # Add skill
        skill_data = {
            "skill_name": "JavaScript",
            "proficiency_level": "intermediate",
            "years_used": 3,
            "category": "programming_language"
        }
        response = client.post(f"/api/v1/tech-profiles/{user_id}/skills", json=skill_data)
        assert response.status_code == 201
        skill = response.json()
        assert skill["skill_name"] == "JavaScript"
        assert skill["proficiency_level"] == "intermediate"

    def test_add_work_experience(self, client: TestClient):
        """Test adding work experience to a tech profile"""
        # Create user and profile
        user_data = {
            "email": "test5@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer 5"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        user_id = response.json()["id"]

        profile_data = {"bio": "Developer", "skills": []}
        client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # Add work experience
        experience_data = {
            "company": "Startup Inc",
            "job_title": "Full Stack Developer",
            "description": "Building web apps",
            "start_date": "2021-06",
            "end_date": "2023-12",
            "is_current": False,
            "technologies_used": "React, Node.js, MongoDB"
        }
        response = client.post(f"/api/v1/tech-profiles/{user_id}/experiences", json=experience_data)
        assert response.status_code == 201
        experience = response.json()
        assert experience["company"] == "Startup Inc"
        assert experience["job_title"] == "Full Stack Developer"

    def test_list_tech_profiles(self, client: TestClient):
        """Test listing all tech profiles"""
        # Create multiple users and profiles
        for i in range(3):
            user_data = {
                "email": f"test{i+10}@example.com",
                "password": "testpassword123",
                "full_name": f"Test Developer {i+10}"
            }
            response = client.post("/api/v1/users/register", json=user_data)
            user_id = response.json()["id"]

            profile_data = {
                "bio": f"Developer {i+10}",
                "years_of_experience": i + 1,
                "skills": []
            }
            client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # List profiles
        response = client.get("/api/v1/tech-profiles/")
        assert response.status_code == 200
        profiles = response.json()
        assert len(profiles) >= 3

    def test_create_profile_for_nonexistent_user(self, client: TestClient):
        """Test that creating a profile for non-existent user fails"""
        profile_data = {
            "bio": "Test bio",
            "skills": []
        }
        response = client.post("/api/v1/tech-profiles/9999", json=profile_data)
        assert response.status_code == 404

    def test_duplicate_profile_creation(self, client: TestClient):
        """Test that creating duplicate profile fails"""
        # Create user and profile
        user_data = {
            "email": "test6@example.com",
            "password": "testpassword123",
            "full_name": "Test Developer 6"
        }
        response = client.post("/api/v1/users/register", json=user_data)
        user_id = response.json()["id"]

        profile_data = {"bio": "First profile", "skills": []}
        client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)

        # Try to create another profile for same user
        response = client.post(f"/api/v1/tech-profiles/{user_id}", json=profile_data)
        assert response.status_code == 400
