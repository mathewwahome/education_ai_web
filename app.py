from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from models.education_model import EducationAIModel
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Initialize AI Model
ai_model = EducationAIModel()

@app.route('/')
def index():
    """Home page with search and course overview"""
    courses = ai_model.get_all_courses()
    return render_template('index.html', courses=courses)

@app.route('/courses')
def courses():
    """List all courses"""
    courses = ai_model.get_all_courses()
    return render_template('courses.html', courses=courses)

@app.route('/course/<int:course_id>')
def course_detail(course_id):
    """Show detailed view of a course with units and topics"""
    course = ai_model.get_full_course_structure(course_id)
    if not course:
        flash('Course not found', 'error')
        return redirect(url_for('courses'))
    return render_template('course_detail.html', course=course)

@app.route('/api/query', methods=['POST'])
def ai_query():
    """API endpoint for AI queries"""
    data = request.get_json()
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'Question is required'}), 400
    
    response = ai_model.query_ai(question)
    return jsonify(response)

@app.route('/api/search')
def search():
    """Search for topics"""
    query = request.args.get('q', '')
    course_id = request.args.get('course_id', type=int)
    
    if not query:
        return jsonify({'topics': []})
    
    topics = ai_model.search_topics(query, course_id)
    topics_data = []
    
    for topic in topics[:10]:  # Limit to 10 results
        # Get unit and course info
        unit = None
        course = None
        units = ai_model.get_all_courses()
        for c in units:
            full_course = ai_model.get_full_course_structure(c.id)
            for u in full_course.units:
                if u.id == topic.unit_id:
                    unit = u
                    course = full_course
                    break
            if unit:
                break
        
        topic_data = {
            'id': topic.id,
            'title': topic.title,
            'description': topic.description,
            'difficulty_level': topic.difficulty_level,
            'estimated_duration': topic.estimated_duration,
            'unit_name': unit.name if unit else 'Unknown',
            'course_name': course.name if course else 'Unknown'
        }
        topics_data.append(topic_data)
    
    return jsonify({'topics': topics_data})

@app.route('/admin')
def admin():
    """Admin panel for managing courses"""
    return render_template('admin.html')

@app.route('/admin/add_course', methods=['POST'])
def add_course():
    """Add new course"""
    name = request.form.get('name')
    description = request.form.get('description')
    department = request.form.get('department')
    credit_hours = int(request.form.get('credit_hours', 0))
    semester = request.form.get('semester')
    
    try:
        course_id = ai_model.add_course(name, description, department, credit_hours, semester)
        flash(f'Course "{name}" added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding course: {str(e)}', 'error')
    
    return redirect(url_for('admin'))

@app.route('/admin/add_unit', methods=['POST'])
def add_unit():
    """Add new unit to a course"""
    name = request.form.get('name')
    description = request.form.get('description')
    course_id = int(request.form.get('course_id'))
    order_index = int(request.form.get('order_index', 1))
    
    try:
        unit_id = ai_model.add_unit(name, description, course_id, order_index)
        flash(f'Unit "{name}" added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding unit: {str(e)}', 'error')
    
    return redirect(url_for('admin'))

@app.route('/admin/add_topic', methods=['POST'])
def add_topic():
    """Add new topic to a unit"""
    title = request.form.get('title')
    description = request.form.get('description')
    content = request.form.get('content')
    difficulty_level = request.form.get('difficulty_level')
    estimated_duration = int(request.form.get('estimated_duration', 60))
    unit_id = int(request.form.get('unit_id'))
    prerequisites = request.form.get('prerequisites', '')
    
    # Parse prerequisites
    prereq_list = []
    if prerequisites:
        try:
            prereq_list = [int(x.strip()) for x in prerequisites.split(',') if x.strip()]
        except ValueError:
            flash('Prerequisites must be comma-separated topic IDs', 'error')
            return redirect(url_for('admin'))
    
    try:
        topic_id = ai_model.add_topic(title, description, content, difficulty_level, 
                                    estimated_duration, prereq_list, unit_id)
        flash(f'Topic "{title}" added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding topic: {str(e)}', 'error')
    
    return redirect(url_for('admin'))

@app.route('/api/units/<int:course_id>')
def get_course_units(course_id):
    """API to get units for a specific course"""
    units = ai_model.get_units_by_course(course_id)
    units_data = [{'id': u.id, 'name': u.name, 'description': u.description} for u in units]
    return jsonify({'units': units_data})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
