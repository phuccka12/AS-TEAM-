import os
import time
import uuid
import requests
import logging

logger = logging.getLogger("BandClient")

class BandClient:
    def __init__(self):
        self.mode = os.getenv("BAND_MODE", "mock").lower()
        self.access_token = os.getenv("BAND_ACCESS_TOKEN", "")
        self.band_key = os.getenv("BAND_KEY", "") # Target Band Key (ID)
        
        # Local mock storage for simulation
        self.mock_posts = {}
        self.mock_comments = {}
        self.mock_polls = {}

        if self.mode == "live" and not self.access_token:
            logger.warning("BAND_ACCESS_TOKEN is missing but BAND_MODE is set to 'live'. Falling back to 'mock'.")
            self.mode = "mock"

    def create_post(self, title: str, content: str) -> dict:
        """Creates a post on the BAND Board."""
        full_content = f"**{title}**\n\n{content}"
        
        if self.mode == "live":
            url = "https://openapi.band.us/v2/band/post"
            headers = {"Authorization": f"Bearer {self.access_token}"}
            payload = {
                "band_key": self.band_key,
                "content": full_content,
                "do_push": True
            }
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=10)
                res_data = response.json()
                if response.status_code == 200 and res_data.get("result_code") == 1:
                    post_id = res_data["result_data"]["post_key"]
                    return {
                        "post_id": post_id,
                        "url": f"https://band.us/band/{self.band_key}/post/{post_id}"
                    }
                else:
                    logger.error(f"Failed to post live on BAND: {res_data}")
            except Exception as e:
                logger.error(f"Error calling live BAND API: {e}")
            
            logger.info("Falling back to Mock post creation due to live API failure.")

        # Mock Mode
        time.sleep(0.3)  # Simulate API delay
        post_id = f"mock_post_{uuid.uuid4().hex[:8]}"
        post_url = f"https://band.us/band/mock_community/post/{post_id}"
        
        self.mock_posts[post_id] = {
            "title": title,
            "content": full_content,
            "url": post_url
        }
        self.mock_comments[post_id] = []
        return {"post_id": post_id, "url": post_url}

    def create_comment(self, post_id: str, author_name: str, content: str) -> dict:
        """Submits an Agent or Founder comment to a specific post."""
        comment_text = f"[{author_name}]: {content}"
        
        if self.mode == "live" and not post_id.startswith("mock_"):
            url = "https://openapi.band.us/v2/band/post/comment"
            headers = {"Authorization": f"Bearer {self.access_token}"}
            payload = {
                "band_key": self.band_key,
                "post_key": post_id,
                "body": comment_text
            }
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=10)
                res_data = response.json()
                if response.status_code == 200 and res_data.get("result_code") == 1:
                    comment_id = res_data["result_data"]["comment_key"]
                    return {"comment_id": comment_id, "content": comment_text}
                else:
                    logger.error(f"Failed to comment live on BAND: {res_data}")
            except Exception as e:
                logger.error(f"Error commenting live on BAND: {e}")

        # Mock Mode
        time.sleep(0.2)  # Simulate network latency
        comment_id = f"mock_comment_{uuid.uuid4().hex[:8]}"
        comment_obj = {
            "comment_id": comment_id,
            "author_name": author_name,
            "content": content,
            "created_at": time.time()
        }
        if post_id not in self.mock_comments:
            self.mock_comments[post_id] = []
        self.mock_comments[post_id].append(comment_obj)
        return comment_obj

    def get_comments(self, post_id: str) -> list:
        """Pulls the entire discussion history for a post."""
        if self.mode == "live" and not post_id.startswith("mock_"):
            url = "https://openapi.band.us/v2/band/post/comments"
            headers = {"Authorization": f"Bearer {self.access_token}"}
            params = {
                "band_key": self.band_key,
                "post_key": post_id,
                "limit": 100
            }
            try:
                response = requests.get(url, headers=headers, params=params, timeout=10)
                res_data = response.json()
                if response.status_code == 200 and res_data.get("result_code") == 1:
                    raw_comments = res_data["result_data"]["items"]
                    parsed = []
                    for rc in raw_comments:
                        body = rc.get("body", "")
                        # Parse custom author prefix like '[PriceAgent]: ...' or '[Founder]: ...'
                        author_name = "Founder"
                        content = body
                        if body.startswith("[") and "]:" in body:
                            parts = body.split("]:", 1)
                            author_name = parts[0][1:]
                            content = parts[1].strip()
                        parsed.append({
                            "comment_id": rc.get("comment_key"),
                            "author_name": author_name,
                            "content": content,
                            "created_at": rc.get("created_at", time.time())
                        })
                    return parsed
                else:
                    logger.error(f"Failed to pull live comments: {res_data}")
            except Exception as e:
                logger.error(f"Error pulling live comments from BAND: {e}")

        # Mock Mode / Fallback
        return self.mock_comments.get(post_id, [])

    def create_poll(self, post_id: str, title: str) -> str:
        """Mock/Real creator for an associated Group Poll to decide launch readiness."""
        poll_id = f"mock_poll_{uuid.uuid4().hex[:8]}"
        self.mock_polls[poll_id] = {
            "post_id": post_id,
            "title": title,
            "votes": {
                "READY": 0,
                "CAUTION": 0,
                "NOT_READY": 0
            }
        }
        return poll_id

    def vote_poll(self, poll_id: str, ready: int, caution: int, not_ready: int):
        """Simulates Agents submitting their votes into the poll."""
        if poll_id in self.mock_polls:
            self.mock_polls[poll_id]["votes"] = {
                "READY": ready,
                "CAUTION": caution,
                "NOT_READY": not_ready
            }
            return True
        return False

    def get_poll_results(self, poll_id: str) -> dict:
        """Retrieves poll votes."""
        if poll_id in self.mock_polls:
            return self.mock_polls[poll_id]["votes"]
        return {"READY": 0, "CAUTION": 0, "NOT_READY": 0}
