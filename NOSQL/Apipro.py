from flask import Flask, render_template, request, redirect, jsonify
from pymongo import MongoClient
from bson.objectid import ObjectId

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client['MRECWAI']
collection = db['Students']

app = Flask(__name__)

@app.route('/')
def home():
    return "Welcome to MRECWAI"

@app.route('/getStudents', methods=['GET'])
def get_all_students():
    students = []
    for s in collection.find():
        s['_id'] = str(s['_id'])  
        students.append(s)
    return jsonify(students)

@app.route('/addStudents', methods=['POST'])
def add_student():
    data = request.get_json()
    result = collection.insert_one(data)
    return jsonify({
        "message": "Student added successfully",
        "id": str(result.inserted_id)
    }), 201
@app.route('/students/<id>',methods=['PUT'])
def update_student(id):
     data = request.get_json()
     result = collection.update_one({'_id': ObjectId(id)},
        {'$set': data}
        )
     if result.modified_count == 0:
         return jsonify({"message": "Student updated"}), 
     return jsonify({"error": "Student updated failed"}), 400
@app.route('/students/<id>', methods=['DELETE'])
def delete_student(id):
    result = collection.delete_one({'_id': ObjectId(id)})
    if result.deleted_count == 1:
            return jsonify({"message": "Student deleted successfully"}), 
    return jsonify({"error": "Student not found"}), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0',debug=True)
