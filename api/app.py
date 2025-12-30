"""
Flask API Application
"""
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime

from shared.database import get_db_session, ProcessingJob, init_db
from shared.queue import RedisQueue
from shared.config import ALLOWED_MODELS, allowed_file, MAX_FILE_SIZE, UPLOAD_DIR

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR

# Initialize queue
queue = RedisQueue()

# Ensure upload directory exists
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        # Check Redis
        queue.ping()
        
        # Check Database
        session = get_db_session()
        session.execute('SELECT 1')
        session.close()
        
        return jsonify({
            'status': 'healthy',
            'queue_length': queue.get_queue_length()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503


@app.route('/api/process', methods=['POST'])
def process_image():
    """
    Submit image processing job
    
    Form data:
    - image: file (required)
    - model_type: string (required) - one of: resnet18, mobilenet_v2, squeezenet, shufflenet, efficientnet_b0
    """
    # Validate model_type
    model_type = request.form.get('model_type')
    if not model_type:
        return jsonify({'error': 'model_type is required'}), 400
    
    if model_type not in ALLOWED_MODELS:
        return jsonify({
            'error': f'Invalid model_type. Allowed values: {", ".join(ALLOWED_MODELS)}'
        }), 400
    
    # Validate image file
    if 'image' not in request.files:
        return jsonify({'error': 'image file is required'}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, bmp, gif, webp'}), 400
    
    try:
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_extension = filename.rsplit('.', 1)[1].lower()
        saved_filename = f"{job_id}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, saved_filename)
        file.save(file_path)
        
        # Create database record
        session = get_db_session()
        job = ProcessingJob(
            job_id=job_id,
            model_type=model_type,
            status='queued',
            image_path=file_path,
            created_at=datetime.utcnow()
        )
        session.add(job)
        session.commit()
        session.close()
        
        # Add to queue
        queue_data = {
            'job_id': job_id,
            'model_type': model_type,
            'image_path': file_path
        }
        queue.enqueue(queue_data)
        
        return jsonify({
            'job_id': job_id,
            'status': 'queued',
            'message': 'Job submitted successfully'
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs', methods=['GET'])
def get_jobs():
    """
    Get list of jobs with optional filtering
    
    Query parameters:
    - status: string (optional) - filter by status: all, queued, processing, completed, failed
    - limit: int (optional) - default 50
    - offset: int (optional) - default 0
    - model_type: string (optional) - filter by model type
    """
    try:
        # Get query parameters
        status_filter = request.args.get('status', 'all')
        limit = int(request.args.get('limit', 50))
        offset = int(request.args.get('offset', 0))
        model_type_filter = request.args.get('model_type', None)
        
        # Query database
        session = get_db_session()
        query = session.query(ProcessingJob)
        
        # Apply filters
        if status_filter != 'all':
            query = query.filter(ProcessingJob.status == status_filter)
        
        if model_type_filter:
            query = query.filter(ProcessingJob.model_type == model_type_filter)
        
        # Get total count
        total = query.count()
        
        # Apply pagination and ordering
        jobs = query.order_by(ProcessingJob.created_at.desc())\
                   .limit(limit)\
                   .offset(offset)\
                   .all()
        
        session.close()
        
        # Convert to dict
        jobs_data = [job.to_dict() for job in jobs]
        
        return jsonify({
            'total': total,
            'limit': limit,
            'offset': offset,
            'jobs': jobs_data
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/jobs/<job_id>', methods=['GET'])
def get_job(job_id):
    """Get single job by ID"""
    try:
        session = get_db_session()
        job = session.query(ProcessingJob).filter(ProcessingJob.job_id == job_id).first()
        session.close()
        
        if not job:
            return jsonify({'error': 'Job not found'}), 404
        
        return jsonify(job.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get processing statistics"""
    try:
        session = get_db_session()
        
        # Count by status
        stats = {
            'total': session.query(ProcessingJob).count(),
            'queued': session.query(ProcessingJob).filter(ProcessingJob.status == 'queued').count(),
            'processing': session.query(ProcessingJob).filter(ProcessingJob.status == 'processing').count(),
            'completed': session.query(ProcessingJob).filter(ProcessingJob.status == 'completed').count(),
            'failed': session.query(ProcessingJob).filter(ProcessingJob.status == 'failed').count(),
            'queue_length': queue.get_queue_length()
        }
        
        # Count by model type
        model_stats = {}
        for model in ALLOWED_MODELS:
            model_stats[model] = session.query(ProcessingJob)\
                .filter(ProcessingJob.model_type == model).count()
        
        stats['by_model'] = model_stats
        
        session.close()
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
