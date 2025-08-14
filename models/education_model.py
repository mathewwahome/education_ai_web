import json
import sqlite3
from typing import List, Dict, Optional, Any
from datetime import datetime
import re
from dataclasses import dataclass, asdict
from enum import Enum

# Data Models
@dataclass
class Topic:
    id: int
    title: str
    description: str
    content: str
    difficulty_level: str  # beginner, intermediate, advanced
    estimated_duration: int  # in minutes
    prerequisites: List[int]  # topic IDs
    unit_id: int
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()

@dataclass
class Unit:
    id: int
    name: str
    description: str
    course_id: int
    order_index: int
    topics: List[Topic] = None
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.topics is None:
            self.topics = []

@dataclass
class Course:
    id: int
    name: str
    description: str
    department: str
    credit_hours: int
    semester: str
    units: List[Unit] = None
    created_at: str = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now().isoformat()
        if self.units is None:
            self.units = []

class DifficultyLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class EducationAIModel:
    """
    AI Model for Educational Content Management
    Handles courses, units, and topics with intelligent querying capabilities
    """
    
    def __init__(self, db_path: str = "education.db"):
        self.db_path = db_path
        self.init_database()
        self.load_sample_data()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create courses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                department TEXT,
                credit_hours INTEGER,
                semester TEXT,
                created_at TEXT
            )
        ''')
        
        # Create units table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS units (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                course_id INTEGER,
                order_index INTEGER,
                created_at TEXT,
                FOREIGN KEY (course_id) REFERENCES courses (id)
            )
        ''')
        
        # Create topics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                content TEXT,
                difficulty_level TEXT,
                estimated_duration INTEGER,
                prerequisites TEXT,  -- JSON array of topic IDs
                unit_id INTEGER,
                created_at TEXT,
                FOREIGN KEY (unit_id) REFERENCES units (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_course(self, name: str, description: str, department: str, 
                   credit_hours: int, semester: str) -> int:
        """Add a new course"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO courses (name, description, department, credit_hours, semester, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, description, department, credit_hours, semester, datetime.now().isoformat()))
        
        course_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return course_id
    
    def add_unit(self, name: str, description: str, course_id: int, order_index: int) -> int:
        """Add a new unit to a course"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO units (name, description, course_id, order_index, created_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, description, course_id, order_index, datetime.now().isoformat()))
        
        unit_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return unit_id
    
    def add_topic(self, title: str, description: str, content: str, 
                  difficulty_level: str, estimated_duration: int, 
                  prerequisites: List[int], unit_id: int) -> int:
        """Add a new topic to a unit"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO topics (title, description, content, difficulty_level, 
                               estimated_duration, prerequisites, unit_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, description, content, difficulty_level, estimated_duration, 
              json.dumps(prerequisites), unit_id, datetime.now().isoformat()))
        
        topic_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return topic_id
    
    def get_all_courses(self) -> List[Course]:
        """Get all courses"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM courses ORDER BY name')
        courses_data = cursor.fetchall()
        
        courses = []
        for course_data in courses_data:
            course = Course(
                id=course_data[0],
                name=course_data[1],
                description=course_data[2],
                department=course_data[3],
                credit_hours=course_data[4],
                semester=course_data[5],
                created_at=course_data[6]
            )
            courses.append(course)
        
        conn.close()
        return courses
    
    def get_units_by_course(self, course_id: int) -> List[Unit]:
        """Get all units under a specific course"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM units WHERE course_id = ? ORDER BY order_index
        ''', (course_id,))
        units_data = cursor.fetchall()
        
        units = []
        for unit_data in units_data:
            unit = Unit(
                id=unit_data[0],
                name=unit_data[1],
                description=unit_data[2],
                course_id=unit_data[3],
                order_index=unit_data[4],
                created_at=unit_data[5]
            )
            units.append(unit)
        
        conn.close()
        return units
    
    def get_topics_by_unit(self, unit_id: int) -> List[Topic]:
        """Get all topics under a specific unit"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM topics WHERE unit_id = ? ORDER BY id
        ''', (unit_id,))
        topics_data = cursor.fetchall()
        
        topics = []
        for topic_data in topics_data:
            prerequisites = json.loads(topic_data[6]) if topic_data[6] else []
            topic = Topic(
                id=topic_data[0],
                title=topic_data[1],
                description=topic_data[2],
                content=topic_data[3],
                difficulty_level=topic_data[4],
                estimated_duration=topic_data[5],
                prerequisites=prerequisites,
                unit_id=topic_data[7],
                created_at=topic_data[8]
            )
            topics.append(topic)
        
        conn.close()
        return topics
    
    def get_course_by_name(self, course_name: str) -> Optional[Course]:
        """Find a course by name (case-insensitive)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM courses WHERE LOWER(name) LIKE LOWER(?)
        ''', (f"%{course_name}%",))
        course_data = cursor.fetchone()
        
        if course_data:
            course = Course(
                id=course_data[0],
                name=course_data[1],
                description=course_data[2],
                department=course_data[3],
                credit_hours=course_data[4],
                semester=course_data[5],
                created_at=course_data[6]
            )
            conn.close()
            return course
        
        conn.close()
        return None
    
    def get_full_course_structure(self, course_id: int) -> Optional[Course]:
        """Get complete course structure with units and topics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get course
        cursor.execute('SELECT * FROM courses WHERE id = ?', (course_id,))
        course_data = cursor.fetchone()
        
        if not course_data:
            conn.close()
            return None
        
        course = Course(
            id=course_data[0],
            name=course_data[1],
            description=course_data[2],
            department=course_data[3],
            credit_hours=course_data[4],
            semester=course_data[5],
            created_at=course_data[6]
        )
        
        # Get units
        course.units = self.get_units_by_course(course_id)
        
        # Get topics for each unit
        for unit in course.units:
            unit.topics = self.get_topics_by_unit(unit.id)
        
        conn.close()
        return course
    
    def search_topics(self, query: str, course_id: Optional[int] = None) -> List[Topic]:
        """Search for topics by content or title"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if course_id:
            cursor.execute('''
                SELECT t.* FROM topics t
                JOIN units u ON t.unit_id = u.id
                WHERE u.course_id = ? AND (
                    LOWER(t.title) LIKE LOWER(?) OR 
                    LOWER(t.description) LIKE LOWER(?) OR 
                    LOWER(t.content) LIKE LOWER(?)
                )
            ''', (course_id, f"%{query}%", f"%{query}%", f"%{query}%"))
        else:
            cursor.execute('''
                SELECT * FROM topics WHERE 
                LOWER(title) LIKE LOWER(?) OR 
                LOWER(description) LIKE LOWER(?) OR 
                LOWER(content) LIKE LOWER(?)
            ''', (f"%{query}%", f"%{query}%", f"%{query}%"))
        
        topics_data = cursor.fetchall()
        
        topics = []
        for topic_data in topics_data:
            prerequisites = json.loads(topic_data[6]) if topic_data[6] else []
            topic = Topic(
                id=topic_data[0],
                title=topic_data[1],
                description=topic_data[2],
                content=topic_data[3],
                difficulty_level=topic_data[4],
                estimated_duration=topic_data[5],
                prerequisites=prerequisites,
                unit_id=topic_data[7],
                created_at=topic_data[8]
            )
            topics.append(topic)
        
        conn.close()
        return topics
    
    def get_learning_path(self, unit_id: int) -> List[Topic]:
        """Get topics in recommended learning order considering prerequisites"""
        topics = self.get_topics_by_unit(unit_id)
        
        # Simple topological sort for prerequisites
        ordered_topics = []
        remaining_topics = topics.copy()
        
        while remaining_topics:
            # Find topics with no unresolved prerequisites
            ready_topics = []
            for topic in remaining_topics:
                if not topic.prerequisites or all(
                    any(completed.id == prereq_id for completed in ordered_topics)
                    for prereq_id in topic.prerequisites
                ):
                    ready_topics.append(topic)
            
            if not ready_topics:
                # If no topics are ready, add remaining topics (circular dependencies)
                ordered_topics.extend(remaining_topics)
                break
            
            # Sort by difficulty level
            difficulty_order = {
                'beginner': 1,
                'intermediate': 2,
                'advanced': 3
            }
            ready_topics.sort(key=lambda t: difficulty_order.get(t.difficulty_level, 2))
            
            ordered_topics.extend(ready_topics)
            for topic in ready_topics:
                remaining_topics.remove(topic)
        
        return ordered_topics
    
    def query_ai(self, question: str) -> Dict[str, Any]:
        """
        AI-powered query system for educational content
        Supports natural language questions about courses, units, and topics
        """
        question_lower = question.lower()
        
        # Course-related queries
        if any(word in question_lower for word in ['course', 'courses', 'program', 'degree']):
            if 'computer science' in question_lower:
                course = self.get_course_by_name('computer science')
                if course:
                    return {
                        'type': 'course_info',
                        'data': asdict(course),
                        'message': f"Found course: {course.name}"
                    }
            
            courses = self.get_all_courses()
            return {
                'type': 'courses_list',
                'data': [asdict(course) for course in courses],
                'message': f"Found {len(courses)} courses"
            }
        
        # Unit-related queries
        elif any(word in question_lower for word in ['unit', 'units', 'module', 'modules']):
            # Extract course name if mentioned
            for course in self.get_all_courses():
                if course.name.lower() in question_lower:
                    units = self.get_units_by_course(course.id)
                    return {
                        'type': 'units_list',
                        'data': [asdict(unit) for unit in units],
                        'course': course.name,
                        'message': f"Found {len(units)} units in {course.name}"
                    }
        
        # Topic-related queries
        elif any(word in question_lower for word in ['topic', 'topics', 'subject', 'subjects']):
            # Search for topics
            topics = self.search_topics(question)
            return {
                'type': 'topics_search',
                'data': [asdict(topic) for topic in topics[:10]],  # Limit to 10 results
                'message': f"Found {len(topics)} topics matching your query"
            }
        
        # Learning path queries
        elif any(word in question_lower for word in ['path', 'order', 'sequence', 'learn']):
            return {
                'type': 'suggestion',
                'message': "Please specify a unit to get the learning path. Example: 'learning path for programming fundamentals unit'"
            }
        
        else:
            # General search
            topics = self.search_topics(question)
            courses = [c for c in self.get_all_courses() if question_lower in c.name.lower()]
            
            return {
                'type': 'general_search',
                'topics': [asdict(topic) for topic in topics[:5]],
                'courses': [asdict(course) for course in courses],
                'message': f"Search results for '{question}'"
            }
    
    def load_sample_data(self):
        """Load sample Computer Science course data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if data already exists
        cursor.execute('SELECT COUNT(*) FROM courses')
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        # Add Computer Science course
        cs_course_id = self.add_course(
            "Computer Science",
            "Comprehensive computer science program covering programming, algorithms, and software engineering",
            "Engineering",
            120,
            "8 Semesters"
        )
        
        # Add units
        unit1_id = self.add_unit("Programming Fundamentals", "Introduction to programming concepts", cs_course_id, 1)
        unit2_id = self.add_unit("Data Structures", "Arrays, lists, trees, and graphs", cs_course_id, 2)
        unit3_id = self.add_unit("Algorithms", "Sorting, searching, and algorithmic complexity", cs_course_id, 3)
        unit4_id = self.add_unit("Database Systems", "SQL, database design, and management", cs_course_id, 4)
        unit5_id = self.add_unit("Web Development", "Frontend and backend web technologies", cs_course_id, 5)
        
        # Add topics for Programming Fundamentals
        self.add_topic("Variables and Data Types", "Basic programming concepts", 
                      "Learn about integers, strings, booleans, and variable declaration", 
                      "beginner", 60, [], unit1_id)
        
        self.add_topic("Control Structures", "Conditional statements and loops", 
                      "If-else statements, for loops, while loops, and switch cases", 
                      "beginner", 90, [1], unit1_id)
        
        self.add_topic("Functions", "Creating reusable code blocks", 
                      "Function definition, parameters, return values, and scope", 
                      "intermediate", 120, [1, 2], unit1_id)
        
        # Add topics for Data Structures
        self.add_topic("Arrays", "Sequential data storage", 
                      "Array declaration, indexing, and manipulation", 
                      "beginner", 75, [3], unit2_id)
        
        self.add_topic("Linked Lists", "Dynamic data structures", 
                      "Singly and doubly linked lists, insertion and deletion", 
                      "intermediate", 100, [4], unit2_id)
        
        self.add_topic("Trees", "Hierarchical data structures", 
                      "Binary trees, BST, tree traversal algorithms", 
                      "advanced", 150, [5], unit2_id)
        
        # Add more units and topics...
        
        conn.close()

# Usage Example and Testing
def main():
    # Initialize the AI model
    ai_model = EducationAIModel()
    
    print("=== Education AI Model Demo ===\n")
    
    # Test queries
    test_queries = [
        "What courses are available?",
        "Show me units for computer science",
        "Find topics about programming",
        "What are the units in computer science course?",
        "Search for topics on data structures"
    ]
    
    for query in test_queries:
        print(f"Query: {query}")
        response = ai_model.query_ai(query)
        print(f"Response: {response['message']}")
        print(f"Type: {response['type']}")
        print("-" * 50)
    
    # Demonstrate getting full course structure
    print("\n=== Full Course Structure ===")
    cs_course = ai_model.get_course_by_name("Computer Science")
    if cs_course:
        full_structure = ai_model.get_full_course_structure(cs_course.id)
        print(f"Course: {full_structure.name}")
        for unit in full_structure.units:
            print(f"  Unit: {unit.name}")
            for topic in unit.topics:
                print(f"    Topic: {topic.title} ({topic.difficulty_level})")

if __name__ == "__main__":
    main()