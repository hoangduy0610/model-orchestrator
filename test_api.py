"""
Test script to submit images to the API
"""
import requests
import time
import json
import sys

API_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()
    return response.status_code == 200

def test_submit_job(image_path, model_type):
    """Submit a job to process an image"""
    print(f"Submitting job: {model_type} - {image_path}")
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        data = {'model_type': model_type}
        response = requests.post(f"{API_URL}/api/process", files=files, data=data)
    
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    print()
    
    if response.status_code == 201:
        return result['job_id']
    return None

def test_get_job(job_id):
    """Get job status and result"""
    print(f"Getting job status: {job_id}")
    response = requests.get(f"{API_URL}/api/jobs/{job_id}")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Response: {json.dumps(result, indent=2)}")
    print()
    return result

def test_get_jobs():
    """Get all jobs"""
    print("Getting all jobs...")
    response = requests.get(f"{API_URL}/api/jobs")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Total jobs: {result['total']}")
    print(f"Jobs: {json.dumps(result, indent=2)}")
    print()
    return result

def test_get_stats():
    """Get statistics"""
    print("Getting statistics...")
    response = requests.get(f"{API_URL}/api/stats")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Stats: {json.dumps(result, indent=2)}")
    print()
    return result

def wait_for_job_completion(job_id, max_wait=60):
    """Wait for job to complete"""
    print(f"Waiting for job {job_id} to complete...")
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        result = test_get_job(job_id)
        
        if result['status'] in ['completed', 'failed']:
            print(f"Job {job_id} finished with status: {result['status']}")
            return result
        
        print(f"Job status: {result['status']}. Waiting...")
        time.sleep(2)
    
    print(f"Timeout waiting for job {job_id}")
    return None

if __name__ == '__main__':
    # Test health
    if not test_health():
        print("ERROR: API is not healthy!")
        sys.exit(1)
    
    # Check if image path provided
    if len(sys.argv) < 2:
        print("Usage: python test_api.py <image_path>")
        print("Example: python test_api.py test_image.jpg")
        sys.exit(1)
    
    image_path = sys.argv[1]
    
    # Test submitting jobs for all models
    models = ['resnet18', 'mobilenet_v2', 'squeezenet', 'shufflenet', 'efficientnet_b0']
    
    job_ids = []
    for model in models:
        job_id = test_submit_job(image_path, model)
        if job_id:
            job_ids.append(job_id)
        time.sleep(1)
    
    # Wait for first job to complete
    if job_ids:
        wait_for_job_completion(job_ids[0])
    
    # Get all jobs
    test_get_jobs()
    
    # Get statistics
    test_get_stats()
