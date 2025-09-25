"""
Post Validation System

This module demonstrates DRY violations in content validation:
- Duplicated title validation logic across different operations
- Repeated HTML sanitization and content cleaning
- Redundant tag processing and formatting
- Duplicated spam detection logic
- Repeated URL and link validation
"""

import html
import re


class PostValidator:
    def __init__(self):
        # Some basic configuration
        self.max_title_length = 200
        self.max_content_length = 50000
        self.max_tags = 10

    def validate_new_post(
        self, title: str, content: str, tags: list[str]
    ) -> tuple[bool, list[str]]:
        """Validate a new blog post"""
        errors = []

        # ANTIPATTERN: Duplicated title validation (also in validate_post_update)
        if not title or len(title.strip()) == 0:
            errors.append("Title is required")

        if len(title) > 200:  # Hardcoded limit
            errors.append("Title too long")

        # Clean title
        title = title.strip()
        title = re.sub(r"\s+", " ", title)  # Normalize whitespace
        title = html.escape(title)  # Escape HTML

        # ANTIPATTERN: Duplicated content validation (also in validate_post_update)
        if not content or len(content.strip()) == 0:
            errors.append("Content is required")

        if len(content) > 50000:  # Hardcoded limit
            errors.append("Content too long")

        # ANTIPATTERN: Duplicated HTML sanitization (also in validate_post_update and validate_comment)
        # Remove dangerous HTML tags
        content = re.sub(
            r"<script[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<iframe[^>]*>.*?</iframe>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<object[^>]*>.*?</object>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<embed[^>]*>.*?</embed>", "", content, flags=re.IGNORECASE | re.DOTALL
        )

        # ANTIPATTERN: Duplicated tag validation (also in validate_post_update and validate_tag_list)
        if len(tags) > 10:  # Hardcoded limit
            errors.append("Too many tags")

        # Clean and validate each tag
        cleaned_tags = []
        for tag in tags:
            tag = tag.strip().lower()
            tag = re.sub(r"[^a-z0-9\-]", "", tag)  # Remove invalid characters
            if len(tag) < 2:
                errors.append(f"Tag '{tag}' too short")
            elif len(tag) > 30:  # Hardcoded limit
                errors.append(f"Tag '{tag}' too long")
            else:
                cleaned_tags.append(tag)

        # ANTIPATTERN: Duplicated spam detection (also in validate_comment and validate_post_update)
        spam_patterns = [
            r"viagra",
            r"casino",
            r"poker",
            r"lottery",
            r"get\s+rich\s+quick",
            r"make\s+money\s+fast",
            r"click\s+here",
            r"buy\s+now",
        ]

        content_lower = content.lower()
        for pattern in spam_patterns:
            if re.search(pattern, content_lower):
                errors.append("Content appears to be spam")
                break

        return len(errors) == 0, errors

    def validate_post_update(
        self, post_id: int, title: str, content: str, tags: list[str]
    ) -> tuple[bool, list[str]]:
        """Validate post update"""
        errors = []

        # ANTIPATTERN: Duplicated title validation (identical to validate_new_post)
        if not title or len(title.strip()) == 0:
            errors.append("Title is required")

        if len(title) > 200:  # Hardcoded limit
            errors.append("Title too long")

        # Clean title (duplicated logic)
        title = title.strip()
        title = re.sub(r"\s+", " ", title)  # Normalize whitespace
        title = html.escape(title)  # Escape HTML

        # ANTIPATTERN: Duplicated content validation (identical to validate_new_post)
        if not content or len(content.strip()) == 0:
            errors.append("Content is required")

        if len(content) > 50000:  # Hardcoded limit
            errors.append("Content too long")

        # ANTIPATTERN: Duplicated HTML sanitization (identical to validate_new_post)
        content = re.sub(
            r"<script[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<iframe[^>]*>.*?</iframe>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<object[^>]*>.*?</object>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<embed[^>]*>.*?</embed>", "", content, flags=re.IGNORECASE | re.DOTALL
        )

        # ANTIPATTERN: Duplicated tag validation (identical to validate_new_post)
        if len(tags) > 10:  # Hardcoded limit
            errors.append("Too many tags")

        cleaned_tags = []
        for tag in tags:
            tag = tag.strip().lower()
            tag = re.sub(r"[^a-z0-9\-]", "", tag)  # Remove invalid characters
            if len(tag) < 2:
                errors.append(f"Tag '{tag}' too short")
            elif len(tag) > 30:  # Hardcoded limit
                errors.append(f"Tag '{tag}' too long")
            else:
                cleaned_tags.append(tag)

        # ANTIPATTERN: Duplicated spam detection (identical to validate_new_post)
        spam_patterns = [
            r"viagra",
            r"casino",
            r"poker",
            r"lottery",
            r"get\s+rich\s+quick",
            r"make\s+money\s+fast",
            r"click\s+here",
            r"buy\s+now",
        ]

        content_lower = content.lower()
        for pattern in spam_patterns:
            if re.search(pattern, content_lower):
                errors.append("Content appears to be spam")
                break

        return len(errors) == 0, errors

    def validate_comment(
        self, comment_text: str, author_email: str
    ) -> tuple[bool, list[str]]:
        """Validate blog comment"""
        errors = []

        if not comment_text or len(comment_text.strip()) == 0:
            errors.append("Comment text is required")

        if len(comment_text) > 5000:  # Hardcoded limit
            errors.append("Comment too long")

        # ANTIPATTERN: Duplicated HTML sanitization (identical to post validation)
        comment_text = re.sub(
            r"<script[^>]*>.*?</script>",
            "",
            comment_text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        comment_text = re.sub(
            r"<iframe[^>]*>.*?</iframe>",
            "",
            comment_text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        comment_text = re.sub(
            r"<object[^>]*>.*?</object>",
            "",
            comment_text,
            flags=re.IGNORECASE | re.DOTALL,
        )
        comment_text = re.sub(
            r"<embed[^>]*>.*?</embed>",
            "",
            comment_text,
            flags=re.IGNORECASE | re.DOTALL,
        )

        # ANTIPATTERN: Duplicated spam detection (identical to post validation)
        spam_patterns = [
            r"viagra",
            r"casino",
            r"poker",
            r"lottery",
            r"get\s+rich\s+quick",
            r"make\s+money\s+fast",
            r"click\s+here",
            r"buy\s+now",
        ]

        content_lower = comment_text.lower()
        for pattern in spam_patterns:
            if re.search(pattern, content_lower):
                errors.append("Comment appears to be spam")
                break

        # ANTIPATTERN: Duplicated email validation (also exists in user_manager.py)
        if not author_email or "@" not in author_email:
            errors.append("Valid email is required")

        if len(author_email) < 5:
            errors.append("Email too short")

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, author_email):
            errors.append("Invalid email format")

        return len(errors) == 0, errors

    def validate_tag_list(self, tags: list[str]) -> tuple[bool, list[str], list[str]]:
        """Validate a list of tags"""
        errors = []

        # ANTIPATTERN: Duplicated tag validation (identical to other methods)
        if len(tags) > 10:  # Hardcoded limit
            errors.append("Too many tags")

        cleaned_tags = []
        for tag in tags:
            tag = tag.strip().lower()
            tag = re.sub(r"[^a-z0-9\-]", "", tag)  # Remove invalid characters
            if len(tag) < 2:
                errors.append(f"Tag '{tag}' too short")
            elif len(tag) > 30:  # Hardcoded limit
                errors.append(f"Tag '{tag}' too long")
            else:
                cleaned_tags.append(tag)

        return len(errors) == 0, errors, cleaned_tags

    def validate_post_preview(self, title: str, content: str) -> tuple[bool, list[str]]:
        """Validate post for preview generation"""
        errors = []

        # ANTIPATTERN: Duplicated title validation (identical to other methods)
        if not title or len(title.strip()) == 0:
            errors.append("Title is required")

        if len(title) > 200:  # Hardcoded limit
            errors.append("Title too long")

        # Clean title (duplicated logic)
        title = title.strip()
        title = re.sub(r"\s+", " ", title)  # Normalize whitespace
        title = html.escape(title)  # Escape HTML

        # ANTIPATTERN: Duplicated content validation (identical to other methods)
        if not content or len(content.strip()) == 0:
            errors.append("Content is required")

        # ANTIPATTERN: Duplicated HTML sanitization (identical to other methods)
        content = re.sub(
            r"<script[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<iframe[^>]*>.*?</iframe>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<object[^>]*>.*?</object>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<embed[^>]*>.*?</embed>", "", content, flags=re.IGNORECASE | re.DOTALL
        )

        return len(errors) == 0, errors

    def validate_url_in_content(self, content: str) -> tuple[bool, list[str]]:
        """Validate URLs in content"""
        errors = []

        # ANTIPATTERN: Duplicated URL validation pattern (used in multiple places)
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+[^\s<>"{}|\\^`\[\].,;!?]'
        urls = re.findall(url_pattern, content)

        for url in urls:
            # ANTIPATTERN: Duplicated URL format validation
            if len(url) > 500:  # Hardcoded limit
                errors.append(f"URL too long: {url[:50]}...")

            # Check for suspicious domains
            suspicious_domains = [
                "bit.ly",
                "tinyurl.com",
                "goo.gl",
                "t.co",
                "ow.ly",
            ]

            url_lower = url.lower()
            for domain in suspicious_domains:
                if domain in url_lower:
                    errors.append(f"Suspicious short URL detected: {url}")
                    break

        return len(errors) == 0, errors

    def sanitize_content_for_display(self, content: str) -> str:
        """Sanitize content for safe display"""

        # ANTIPATTERN: Duplicated HTML sanitization (identical to validation methods)
        content = re.sub(
            r"<script[^>]*>.*?</script>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<iframe[^>]*>.*?</iframe>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<object[^>]*>.*?</object>", "", content, flags=re.IGNORECASE | re.DOTALL
        )
        content = re.sub(
            r"<embed[^>]*>.*?</embed>", "", content, flags=re.IGNORECASE | re.DOTALL
        )

        # Additional sanitization
        content = re.sub(r"<link[^>]*>", "", content, flags=re.IGNORECASE)
        content = re.sub(r"<meta[^>]*>", "", content, flags=re.IGNORECASE)

        return content

    def extract_text_summary(self, content: str, max_length: int = 200) -> str:
        """Extract text summary from content"""

        # ANTIPATTERN: Duplicated HTML stripping (similar to sanitization)
        # Remove all HTML tags
        text = re.sub(r"<[^>]+>", "", content)

        # ANTIPATTERN: Duplicated text normalization
        text = text.strip()
        text = re.sub(r"\s+", " ", text)  # Normalize whitespace
        text = html.unescape(text)  # Unescape HTML entities

        if len(text) > max_length:
            text = text[:max_length].rsplit(" ", 1)[0] + "..."

        return text

    def check_content_quality(self, content: str) -> tuple[bool, list[str]]:
        """Check content quality and readability"""
        warnings = []

        # ANTIPATTERN: Duplicated text extraction (identical to extract_text_summary)
        text = re.sub(r"<[^>]+>", "", content)
        text = text.strip()
        text = re.sub(r"\s+", " ", text)

        # Check word count
        word_count = len(text.split())
        if word_count < 100:  # Hardcoded limit
            warnings.append("Content is quite short")

        if word_count > 5000:  # Hardcoded limit
            warnings.append("Content is very long")

        # Check for common quality issues
        if text.count("!") > 10:  # Hardcoded limit
            warnings.append("Too many exclamation marks")

        if text.upper() == text:
            warnings.append("Content is all uppercase")

        return len(warnings) == 0, warnings
