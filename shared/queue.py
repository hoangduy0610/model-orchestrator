"""
Shared Redis queue utilities
"""
import redis
import json
import os


class RedisQueue:
    """Redis-based message queue"""
    
    def __init__(self, queue_name='image_processing_queue'):
        self.redis_host = os.getenv('REDIS_HOST', 'localhost')
        self.redis_port = int(os.getenv('REDIS_PORT', 6379))
        self.redis_db = int(os.getenv('REDIS_DB', 0))
        self.queue_name = queue_name
        
        self.client = redis.Redis(
            host=self.redis_host,
            port=self.redis_port,
            db=self.redis_db,
            decode_responses=True
        )
    
    def enqueue(self, job_data):
        """Add job to queue"""
        job_json = json.dumps(job_data)
        self.client.rpush(self.queue_name, job_json)
        return True
    
    def dequeue(self, timeout=0):
        """Get job from queue (blocking)"""
        result = self.client.blpop(self.queue_name, timeout=timeout)
        if result:
            _, job_json = result
            return json.loads(job_json)
        return None
    
    def get_queue_length(self):
        """Get number of jobs in queue"""
        return self.client.llen(self.queue_name)
    
    def clear_queue(self):
        """Clear all jobs from queue"""
        self.client.delete(self.queue_name)
    
    def ping(self):
        """Check Redis connection"""
        return self.client.ping()
