"""
User Management System

This module demonstrates DRY (Don't Repeat Yourself) violations:
- Duplicated email validation logic
- Repeated database connection patterns
- Redundant error handling code
- Duplicated password hashing logic
"""

import hashlib
import logging
import re
import sqlite3


class UserManager:
    def __init__(self, db_path: str = "/tmp/blog.db"):
        self.db_path = db_path

    def register_user(self, username: str, email: str, password: str) -> bool:
        """Register a new user with validation"""

        # ANTIPATTERN: Duplicated email validation (also in update_profile)
        if not email or "@" not in email:
            logging.error(f"Invalid email format: {email}")
            return False

        if len(email) < 5:
            logging.error(f"Email too short: {email}")
            return False

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            logging.error(f"Email format validation failed: {email}")
            return False

        # ANTIPATTERN: Duplicated password hashing (also in change_password)
        salt = "blog_salt_2023"
        password_with_salt = password + salt
        hashed_password = hashlib.sha256(password_with_salt.encode()).hexdigest()

        # ANTIPATTERN: Duplicated database connection pattern (also in other methods)
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            """,
                (username, email, hashed_password),
            )

            conn.commit()
            conn.close()

            # ANTIPATTERN: Duplicated logging pattern (also in other methods)
            logging.info(f"User registered successfully: {username} ({email})")
            return True

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling (also in other methods)
            logging.error(f"Database error during user registration: {e}")
            if "conn" in locals():
                conn.close()
            return False
        except Exception as e:
            logging.error(f"Unexpected error during user registration: {e}")
            if "conn" in locals():
                conn.close()
            return False

    def update_profile(self, user_id: int, email: str, display_name: str) -> bool:
        """Update user profile information"""

        # ANTIPATTERN: Duplicated email validation (same as in register_user)
        if not email or "@" not in email:
            logging.error(f"Invalid email format: {email}")
            return False

        if len(email) < 5:
            logging.error(f"Email too short: {email}")
            return False

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            logging.error(f"Email format validation failed: {email}")
            return False

        # ANTIPATTERN: Duplicated database connection pattern
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE users SET email = ?, display_name = ?
                WHERE id = ?
            """,
                (email, display_name, user_id),
            )

            conn.commit()
            conn.close()

            # ANTIPATTERN: Duplicated logging pattern
            logging.info(
                f"Profile updated successfully: user_id={user_id}, email={email}"
            )
            return True

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling
            logging.error(f"Database error during profile update: {e}")
            if "conn" in locals():
                conn.close()
            return False
        except Exception as e:
            logging.error(f"Unexpected error during profile update: {e}")
            if "conn" in locals():
                conn.close()
            return False

    def change_password(
        self, user_id: int, old_password: str, new_password: str
    ) -> bool:
        """Change user password"""

        # ANTIPATTERN: Duplicated password hashing (same as in register_user)
        salt = "blog_salt_2023"
        old_password_with_salt = old_password + salt
        old_hashed = hashlib.sha256(old_password_with_salt.encode()).hexdigest()

        new_password_with_salt = new_password + salt
        new_hashed = hashlib.sha256(new_password_with_salt.encode()).hexdigest()

        # ANTIPATTERN: Duplicated database connection pattern
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Verify old password
            cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
            result = cursor.fetchone()

            if not result or result[0] != old_hashed:
                logging.error(f"Password verification failed for user_id: {user_id}")
                conn.close()
                return False

            # Update password
            cursor.execute(
                """
                UPDATE users SET password_hash = ?
                WHERE id = ?
            """,
                (new_hashed, user_id),
            )

            conn.commit()
            conn.close()

            # ANTIPATTERN: Duplicated logging pattern
            logging.info(f"Password changed successfully: user_id={user_id}")
            return True

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling
            logging.error(f"Database error during password change: {e}")
            if "conn" in locals():
                conn.close()
            return False
        except Exception as e:
            logging.error(f"Unexpected error during password change: {e}")
            if "conn" in locals():
                conn.close()
            return False

    def validate_email_for_comment(self, email: str) -> bool:
        """Validate email for comment submission"""

        # ANTIPATTERN: Duplicated email validation (identical to register_user and update_profile)
        if not email or "@" not in email:
            logging.error(f"Invalid email format: {email}")
            return False

        if len(email) < 5:
            logging.error(f"Email too short: {email}")
            return False

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            logging.error(f"Email format validation failed: {email}")
            return False

        return True

    def get_user_by_email(self, email: str) -> dict | None:
        """Retrieve user by email address"""

        # ANTIPATTERN: Duplicated database connection pattern
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT id, username, email, display_name, created_at
                FROM users WHERE email = ?
            """,
                (email,),
            )

            result = cursor.fetchone()
            conn.close()

            if result:
                # ANTIPATTERN: Duplicated logging pattern
                logging.info(f"User found by email: {email}")
                return {
                    "id": result[0],
                    "username": result[1],
                    "email": result[2],
                    "display_name": result[3],
                    "created_at": result[4],
                }
            else:
                logging.info(f"No user found with email: {email}")
                return None

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling
            logging.error(f"Database error during user lookup: {e}")
            if "conn" in locals():
                conn.close()
            return None
        except Exception as e:
            logging.error(f"Unexpected error during user lookup: {e}")
            if "conn" in locals():
                conn.close()
            return None

    def delete_user(self, user_id: int) -> bool:
        """Delete user account"""

        # ANTIPATTERN: Duplicated database connection pattern
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))

            if cursor.rowcount > 0:
                conn.commit()
                conn.close()

                # ANTIPATTERN: Duplicated logging pattern
                logging.info(f"User deleted successfully: user_id={user_id}")
                return True
            else:
                conn.close()
                logging.warning(f"No user found to delete: user_id={user_id}")
                return False

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling
            logging.error(f"Database error during user deletion: {e}")
            if "conn" in locals():
                conn.close()
            return False
        except Exception as e:
            logging.error(f"Unexpected error during user deletion: {e}")
            if "conn" in locals():
                conn.close()
            return False

    def authenticate_user_login(self, email: str, password: str) -> dict | None:
        """Authenticate user for login"""

        # ANTIPATTERN: Duplicated email validation
        if not email or "@" not in email:
            logging.error(f"Invalid email format: {email}")
            return None

        if len(email) < 5:
            logging.error(f"Email too short: {email}")
            return None

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, email):
            logging.error(f"Email format validation failed: {email}")
            return None

        # ANTIPATTERN: Duplicated password hashing
        salt = "blog_salt_2023"
        password_with_salt = password + salt
        hashed_password = hashlib.sha256(password_with_salt.encode()).hexdigest()

        # ANTIPATTERN: Duplicated database connection pattern
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT id, username, email, display_name
                FROM users WHERE email = ? AND password_hash = ?
            """,
                (email, hashed_password),
            )

            result = cursor.fetchone()
            conn.close()

            if result:
                # ANTIPATTERN: Duplicated logging pattern
                logging.info(f"User authenticated successfully: {email}")
                return {
                    "id": result[0],
                    "username": result[1],
                    "email": result[2],
                    "display_name": result[3],
                }
            else:
                logging.warning(f"Authentication failed for email: {email}")
                return None

        except sqlite3.Error as e:
            # ANTIPATTERN: Duplicated error handling
            logging.error(f"Database error during authentication: {e}")
            if "conn" in locals():
                conn.close()
            return None
        except Exception as e:
            logging.error(f"Unexpected error during authentication: {e}")
            if "conn" in locals():
                conn.close()
            return None
