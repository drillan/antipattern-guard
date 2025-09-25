"""
Blog Management System - Main Application

This module demonstrates common antipatterns found in web applications:
- Global variables for application state
- Magic numbers hardcoded throughout the code
- Unclear configuration management
"""

import json
import os
import time

# ANTIPATTERN: Global variables for application state
CURRENT_USER = None  # Current authenticated user
DEBUG_MODE = True  # Debug flag
DATABASE_URL = ""  # Database connection string
LOG_LEVEL = "INFO"  # Logging level
UPLOAD_PATH = "/tmp/uploads"  # File upload directory
API_BASE_URL = "https://api.example.com"  # External API base URL


class BlogApp:
    def __init__(self):
        # ANTIPATTERN: Magic numbers without explanation
        self.posts_per_page = 10  # Pagination size
        self.session_timeout = 3600  # Session timeout in seconds
        self.max_file_size = 5242880  # Upload limit in bytes (5MB)
        self.retry_count = 3  # API retry attempts
        self.connection_timeout = 30  # Database timeout
        self.cache_ttl = 1800  # Cache TTL in seconds
        self.rate_limit = 100  # Requests per minute
        self.password_min_length = 8  # Minimum password length

        global CURRENT_USER, DEBUG_MODE
        self.current_user = CURRENT_USER
        self.debug = DEBUG_MODE

    def authenticate_user(self, username: str, password: str) -> bool:
        """Authenticate user with global state management"""
        global CURRENT_USER, LOG_LEVEL

        # ANTIPATTERN: Using magic numbers for validation
        if len(username) < 3:  # Minimum username length
            return False
        if len(password) < 8:  # Password length check
            return False

        # Simulate authentication
        if username == "admin" and password == "password123":
            CURRENT_USER = {"username": username, "role": "admin"}
            if LOG_LEVEL == "DEBUG":
                print(f"User {username} authenticated successfully")
            return True

        return False

    def get_posts(self, page: int = 1) -> list[dict]:
        """Get paginated blog posts"""
        # ANTIPATTERN: Magic number for pagination
        start_index = (page - 1) * 10  # Should use self.posts_per_page
        end_index = start_index + 10  # Hardcoded page size again

        # Simulate fetching posts
        all_posts = self._fetch_all_posts()
        return all_posts[start_index:end_index]

    def upload_file(self, file_data: bytes, filename: str) -> bool:
        """Upload file with size validation"""
        global UPLOAD_PATH

        # ANTIPATTERN: Magic number for file size check
        if len(file_data) > 5242880:  # Should use self.max_file_size
            return False

        file_path = os.path.join(UPLOAD_PATH, filename)

        # ANTIPATTERN: Magic number for retry attempts
        for attempt in range(3):  # Should use self.retry_count
            try:
                with open(file_path, "wb") as f:
                    f.write(file_data)
                return True
            except Exception as e:
                if attempt == 2:  # Last attempt (magic number)
                    print(f"Failed to upload after 3 attempts: {e}")
                    return False
                time.sleep(1)  # Wait before retry (magic number)

        return False

    def create_session(self, user_id: str) -> str:
        """Create user session with timeout"""
        global DEBUG_MODE

        session_data = {
            "user_id": user_id,
            "created_at": time.time(),
            # ANTIPATTERN: Magic number for session duration
            "expires_at": time.time() + 3600,  # Should use self.session_timeout
        }

        session_id = f"session_{user_id}_{int(time.time())}"

        if DEBUG_MODE:
            print(f"Created session {session_id} for user {user_id}")
            # ANTIPATTERN: Session data stored but not used
            print(f"Session data: {session_data}")

        return session_id

    def _fetch_all_posts(self) -> list[dict]:
        """Simulate fetching posts from database"""
        # ANTIPATTERN: Magic numbers for connection parameters
        connection_timeout = 30  # Should use self.connection_timeout
        max_retries = 3  # Should use self.retry_count

        posts = []

        # ANTIPATTERN: Variables defined but simulation doesn't use them
        if connection_timeout > 0 and max_retries > 0:
            for i in range(50):  # Magic number for post count
                posts.append(
                    {
                        "id": i,
                        "title": f"Blog Post {i}",
                        "content": f"Content for post {i}",
                        "author_id": 1,  # Magic number for author
                    }
                )

        return posts

    def get_user_preferences(self, user_id: str) -> dict:
        """Get user preferences with fallback to defaults"""
        try:
            # Try to load from file
            pref_file = f"/tmp/user_prefs_{user_id}.json"
            with open(pref_file) as f:
                preferences = json.load(f)
        except FileNotFoundError:
            # ANTIPATTERN: Silent fallback to hardcoded defaults
            preferences = {
                "theme": "light",
                "posts_per_page": 10,  # Magic number fallback
                "language": "en",
                "notifications": True,
                "auto_save": 5,  # Magic number (minutes)
            }

        return preferences

    def check_rate_limit(self, user_id: str) -> bool:
        """Check if user has exceeded rate limit"""
        # ANTIPATTERN: Magic numbers for rate limiting
        max_requests = 100  # Should use self.rate_limit
        time_window = 60  # Time window in seconds

        # Simulate rate limit check
        current_time = time.time()

        # ANTIPATTERN: Variables defined but not actually used in logic
        return max_requests > 0 and time_window > 0 and current_time > 0


def main():
    """Main application entry point"""
    global DEBUG_MODE, CURRENT_USER, LOG_LEVEL

    app = BlogApp()

    # ANTIPATTERN: Using global state directly
    if DEBUG_MODE:
        LOG_LEVEL = "DEBUG"
        print("Starting blog application in debug mode")

    # Sample usage
    if app.authenticate_user("admin", "password123"):
        posts = app.get_posts(page=1)
        print(f"Loaded {len(posts)} posts")

        # ANTIPATTERN: Magic number for file size
        sample_data = b"x" * 1024  # 1KB test file
        app.upload_file(sample_data, "test.txt")


if __name__ == "__main__":
    main()
