"""
Worker process that consumes jobs from Redis queue and processes images
"""
import os
import sys
import time
import json
import traceback
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, '/app')

from shared.database import get_db_session, ProcessingJob
from shared.queue import RedisQueue
from shared.config import QUEUE_NAME, MAX_RETRIES
from models.model_factory import ModelFactory


class ImageWorker:
    """Worker class to process images from queue"""
    
    def __init__(self, model_type, worker_name):
        self.model_type = model_type
        self.worker_name = worker_name
        self.queue = RedisQueue(QUEUE_NAME)
        self.processor = None
        
        print(f"[{self.worker_name}] Initializing worker for model: {self.model_type}")
        
        # Pre-load model
        try:
            self.processor = ModelFactory.create_processor(self.model_type)
            self.processor.load_model()
            print(f"[{self.worker_name}] Model loaded and ready!")
        except Exception as e:
            print(f"[{self.worker_name}] Error loading model: {str(e)}")
            raise
    
    def process_job(self, job_data):
        """Process a single job"""
        job_id = job_data['job_id']
        model_type = job_data['model_type']
        image_path = job_data['image_path']
        
        print(f"[{self.worker_name}] Processing job {job_id} with model {model_type}")
        
        session = get_db_session()
        
        try:
            # Update job status to processing
            job = session.query(ProcessingJob).filter(ProcessingJob.job_id == job_id).first()
            if not job:
                print(f"[{self.worker_name}] Job {job_id} not found in database")
                return
            
            job.status = 'processing'
            job.started_at = datetime.utcnow()
            job.worker_name = self.worker_name
            session.commit()
            
            # Check if this worker can handle this model type
            if model_type != self.model_type:
                print(f"[{self.worker_name}] Model type mismatch: expected {self.model_type}, got {model_type}")
                # Re-queue the job
                self.queue.enqueue(job_data)
                job.status = 'queued'
                session.commit()
                return
            
            # Check if image file exists
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found: {image_path}")
            
            # Process image with model
            start_time = time.time()
            result = self.processor.predict(image_path)
            processing_time = time.time() - start_time
            
            result['processing_time_seconds'] = round(processing_time, 3)
            result['worker_name'] = self.worker_name
            
            # Update job with result
            job.status = 'completed'
            job.result = json.dumps(result)
            job.completed_at = datetime.utcnow()
            session.commit()
            
            print(f"[{self.worker_name}] Job {job_id} completed in {processing_time:.3f}s")
        
        except Exception as e:
            # Handle error
            error_msg = f"{str(e)}\n{traceback.format_exc()}"
            print(f"[{self.worker_name}] Error processing job {job_id}: {str(e)}")
            
            job = session.query(ProcessingJob).filter(ProcessingJob.job_id == job_id).first()
            if job:
                job.retry_count += 1
                
                if job.retry_count < MAX_RETRIES:
                    # Retry
                    print(f"[{self.worker_name}] Retrying job {job_id} (attempt {job.retry_count + 1}/{MAX_RETRIES})")
                    job.status = 'queued'
                    self.queue.enqueue(job_data)
                else:
                    # Max retries reached
                    job.status = 'failed'
                    job.error_message = error_msg
                    job.completed_at = datetime.utcnow()
                
                session.commit()
        
        finally:
            session.close()
    
    def run(self):
        """Main worker loop"""
        print(f"[{self.worker_name}] Worker started. Waiting for jobs...")
        
        while True:
            try:
                # Wait for job from queue (blocking with timeout)
                job_data = self.queue.dequeue(timeout=5)
                
                if job_data:
                    self.process_job(job_data)
                
            except KeyboardInterrupt:
                print(f"[{self.worker_name}] Worker stopped by user")
                break
            
            except Exception as e:
                print(f"[{self.worker_name}] Error in worker loop: {str(e)}")
                time.sleep(5)  # Wait before retrying


if __name__ == '__main__':
    # Get model type and worker name from environment
    model_type = os.getenv('MODEL_TYPE')
    worker_name = os.getenv('WORKER_NAME', f'worker_{model_type}')
    
    if not model_type:
        print("ERROR: MODEL_TYPE environment variable not set")
        sys.exit(1)
    
    # Create and run worker
    worker = ImageWorker(model_type, worker_name)
    worker.run()
