"""
File Handler System

This module demonstrates dangerous while loops and hardcoded values:
- Infinite loop risks in file operations
- Hardcoded paths, URLs, and configuration values
- Unsafe waiting patterns without proper timeouts
- Network operations with potential deadlocks
"""

import os
import shutil
import time

import requests


class FileHandler:
    def __init__(self):
        # ANTIPATTERN: Hardcoded paths and configuration
        self.upload_dir = "/var/www/uploads"  # Hardcoded path
        self.temp_dir = "/tmp/blog_temp"  # Hardcoded temp directory
        self.backup_dir = "/backup/blog_files"  # Hardcoded backup path
        self.log_file = "/var/log/file_handler.log"  # Hardcoded log path
        self.cdn_base_url = "https://cdn.example.com"  # Hardcoded CDN URL
        self.api_endpoint = "http://localhost:8080"  # Hardcoded API endpoint

    def wait_for_file_upload(self, expected_filename: str) -> bool:
        """Wait for file upload to complete"""
        upload_path = os.path.join(self.upload_dir, expected_filename)

        # ANTIPATTERN: Infinite while loop without timeout
        # If the file is never created, this will loop forever
        while not os.path.exists(upload_path):
            time.sleep(0.1)  # Hardcoded sleep interval
            print(f"Waiting for {expected_filename}...")

        return True

    def wait_for_disk_space(self, required_bytes: int) -> bool:
        """Wait for sufficient disk space"""

        # ANTIPATTERN: Infinite loop waiting for disk space
        # If disk space never becomes available, this loops forever
        while True:
            # ANTIPATTERN: Hardcoded path for disk check
            stat = shutil.disk_usage("/var/www")
            available_bytes = stat.free

            if available_bytes >= required_bytes:
                break

            print(
                f"Waiting for disk space: need {required_bytes}, have {available_bytes}"
            )
            time.sleep(5)  # Hardcoded sleep interval

        return True

    def wait_for_api_response(self, file_id: str) -> dict | None:
        """Wait for API to process file"""

        # ANTIPATTERN: Hardcoded API URL
        processing_url = f"http://localhost:8080/api/files/{file_id}/status"

        response_data = None

        # ANTIPATTERN: Infinite loop waiting for API response
        # If API never responds or always returns "processing", this loops forever
        while response_data is None:
            try:
                # ANTIPATTERN: Hardcoded timeout
                response = requests.get(processing_url, timeout=10)

                if response.status_code == 200:
                    data = response.json()
                    if data.get("status") == "completed":
                        response_data = data
                    elif data.get("status") == "failed":
                        return None
                    # If status is "processing", continue waiting indefinitely

            except requests.RequestException:
                # Continue waiting even on network errors
                pass

            time.sleep(2)  # Hardcoded polling interval

        return response_data

    def monitor_file_changes(self, watch_path: str) -> None:
        """Monitor file changes indefinitely"""

        # ANTIPATTERN: Hardcoded monitoring directory
        if not watch_path:
            watch_path = "/var/www/uploads"

        last_modified = {}

        # ANTIPATTERN: Infinite monitoring loop without exit condition
        while True:
            try:
                for filename in os.listdir(watch_path):
                    file_path = os.path.join(watch_path, filename)
                    if os.path.isfile(file_path):
                        current_mtime = os.path.getmtime(file_path)

                        if filename not in last_modified:
                            last_modified[filename] = current_mtime
                        elif last_modified[filename] != current_mtime:
                            print(f"File changed: {filename}")
                            last_modified[filename] = current_mtime

            except OSError:
                # Continue monitoring even if directory doesn't exist
                pass

            time.sleep(1)  # Hardcoded monitoring interval

    def upload_to_cdn(self, local_path: str, remote_name: str) -> bool:
        """Upload file to CDN with retry logic"""

        # ANTIPATTERN: Hardcoded CDN configuration
        upload_url = "https://cdn.example.com/upload"
        max_retries = 5  # Hardcoded retry count
        retry_delay = 2  # Hardcoded delay

        attempt = 0

        # ANTIPATTERN: While loop that could become infinite
        # If CDN always returns a retriable error, this could loop forever
        while attempt < max_retries:
            try:
                with open(local_path, "rb") as f:
                    files = {"file": (remote_name, f)}

                    # ANTIPATTERN: Hardcoded headers and timeout
                    headers = {"Authorization": "Bearer hardcoded_token_123"}
                    response = requests.post(
                        upload_url, files=files, headers=headers, timeout=30
                    )

                if response.status_code == 200:
                    return True
                elif response.status_code == 429:  # Rate limited
                    # ANTIPATTERN: Exponential backoff but with potential infinite waiting
                    delay = retry_delay * (2**attempt)
                    print(f"Rate limited, waiting {delay} seconds...")
                    time.sleep(delay)

            except requests.RequestException:
                pass  # Continue retrying

            attempt += 1
            time.sleep(retry_delay)

        return False

    def wait_for_network_connection(self) -> bool:
        """Wait for network connectivity"""

        # ANTIPATTERN: Hardcoded test endpoints
        test_urls = [
            "http://google.com",
            "http://example.com",
            "http://httpbin.org/status/200",
        ]

        # ANTIPATTERN: Infinite loop waiting for network
        # If network never becomes available, this loops forever
        while True:
            for url in test_urls:
                try:
                    # ANTIPATTERN: Hardcoded timeout
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        return True
                except requests.RequestException:
                    continue

            print("Waiting for network connection...")
            time.sleep(10)  # Hardcoded retry interval

    def process_file_queue(self) -> None:
        """Process file queue indefinitely"""

        # ANTIPATTERN: Hardcoded queue directory
        queue_dir = "/var/spool/blog_files"

        # ANTIPATTERN: Infinite processing loop
        while True:
            try:
                if not os.path.exists(queue_dir):
                    # ANTIPATTERN: Create directory with hardcoded permissions
                    os.makedirs(queue_dir, mode=0o755)

                files = os.listdir(queue_dir)

                if not files:
                    time.sleep(5)  # Hardcoded wait time
                    continue

                for filename in files:
                    file_path = os.path.join(queue_dir, filename)

                    # ANTIPATTERN: Hardcoded processing logic
                    try:
                        # Simulate file processing
                        time.sleep(1)  # Hardcoded processing time

                        # ANTIPATTERN: Hardcoded destination
                        dest_path = os.path.join("/var/www/processed", filename)
                        shutil.move(file_path, dest_path)

                        print(f"Processed: {filename}")

                    except Exception as e:
                        # ANTIPATTERN: Hardcoded error directory
                        error_dir = "/var/spool/blog_errors"
                        if not os.path.exists(error_dir):
                            os.makedirs(error_dir, mode=0o755)

                        error_path = os.path.join(error_dir, filename)
                        shutil.move(file_path, error_path)

                        print(f"Error processing {filename}: {e}")

            except Exception:
                # Continue processing despite errors
                time.sleep(1)  # Hardcoded error recovery delay

    def backup_files(self) -> bool:
        """Backup files with hardcoded configuration"""

        # ANTIPATTERN: Hardcoded source and destination paths
        source_dir = "/var/www/uploads"
        backup_base = "/backup/blog_files"

        # ANTIPATTERN: Hardcoded timestamp format
        timestamp = str(int(time.time()))
        backup_dir = os.path.join(backup_base, f"backup_{timestamp}")

        try:
            # ANTIPATTERN: Hardcoded directory creation
            os.makedirs(backup_dir, mode=0o750, exist_ok=True)

            # Copy files
            for filename in os.listdir(source_dir):
                src_path = os.path.join(source_dir, filename)
                dst_path = os.path.join(backup_dir, filename)

                if os.path.isfile(src_path):
                    shutil.copy2(src_path, dst_path)

            # ANTIPATTERN: Hardcoded log entry
            with open("/var/log/backup.log", "a") as log:
                log.write(f"{timestamp}: Backup completed to {backup_dir}\n")

            return True

        except Exception as e:
            # ANTIPATTERN: Hardcoded error logging
            with open("/var/log/backup_errors.log", "a") as log:
                log.write(f"{timestamp}: Backup failed: {e}\n")
            return False

    def cleanup_temp_files(self) -> None:
        """Clean up temporary files with age-based deletion"""

        # ANTIPATTERN: Hardcoded temporary directory
        temp_dir = "/tmp/blog_temp"

        # ANTIPATTERN: Hardcoded age threshold (7 days in seconds)
        max_age = 7 * 24 * 60 * 60
        current_time = time.time()

        try:
            for filename in os.listdir(temp_dir):
                file_path = os.path.join(temp_dir, filename)

                if os.path.isfile(file_path):
                    file_age = current_time - os.path.getmtime(file_path)

                    # ANTIPATTERN: Hardcoded size threshold (100MB)
                    file_size = os.path.getsize(file_path)
                    size_threshold = 100 * 1024 * 1024

                    if file_age > max_age or file_size > size_threshold:
                        os.remove(file_path)
                        print(f"Deleted old temp file: {filename}")

        except Exception as e:
            print(f"Cleanup error: {e}")


# ANTIPATTERN: Global file handler instance
global_file_handler = FileHandler()


def get_file_handler() -> FileHandler:
    """Get global file handler instance"""
    return global_file_handler
