
from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from pymongo.errors import PyMongoError
import os

app = Flask(__name__)

# MongoDB configuration
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017"
)

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

db = client["todo_db"]
todos_collection = db["todo"]


# Convert MongoDB document into JSON format
def serialize_todo(todo):
    return {
        "id": str(todo["_id"]),
        "todo": todo["todo"],
        "completed": todo["completed"]
    }


# Health check API
@app.route("/health", methods=["GET"])
def health():

    try:
        client.admin.command("ping")

        return jsonify({
            "status": "healthy",
            "database": "connected"
        }), 200

    except PyMongoError:
        return jsonify({
            "status": "unhealthy",
            "database": "disconnected"
        }), 503


# Get all Todos
@app.route("/todos", methods=["GET"])
def get_todos():

    try:
        todos = todos_collection.find().sort("_id", -1)

        result = [
            serialize_todo(todo)
            for todo in todos
        ]

        return jsonify(result), 200

    except PyMongoError:
        return jsonify({
            "error": "Unable to fetch todos"
        }), 500


# Add a new Todo
@app.route("/todos", methods=["POST"])
def add_todo():

    data = request.get_json(silent=True) or {}

    todo_text = data.get("todo", "").strip()

    if not todo_text:
        return jsonify({
            "error": "Todo cannot be empty"
        }), 400

    try:
        todo = {
            "todo": todo_text,
            "completed": False
        }

        result = todos_collection.insert_one(todo)

        todo["_id"] = result.inserted_id

        return jsonify({
            "message": "Todo added successfully",
            "todo": serialize_todo(todo)
        }), 201

    except PyMongoError:
        return jsonify({
            "error": "Unable to add todo"
        }), 500


# Mark Todo as completed
@app.route("/todos/<todo_id>/complete", methods=["PATCH"])
def complete_todo(todo_id):

    if not ObjectId.is_valid(todo_id):
        return jsonify({
            "error": "Invalid Todo ID"
        }), 400

    try:
        result = todos_collection.update_one(
            {
                "_id": ObjectId(todo_id),
                "completed": False
            },
            {
                "$set": {
                    "completed": True
                }
            }
        )

        if result.matched_count == 0:
            return jsonify({
                "error": "Todo not found or already completed"
            }), 404

        return jsonify({
            "message": "Todo completed successfully"
        }), 200

    except PyMongoError:
        return jsonify({
            "error": "Unable to complete todo"
        }), 500


# Delete Todo
@app.route("/todos/<todo_id>", methods=["DELETE"])
def delete_todo(todo_id):

    if not ObjectId.is_valid(todo_id):
        return jsonify({
            "error": "Invalid Todo ID"
        }), 400

    try:
        result = todos_collection.delete_one({
            "_id": ObjectId(todo_id)
        })

        if result.deleted_count == 0:
            return jsonify({
                "error": "Todo not found"
            }), 404

        return jsonify({
            "message": "Todo deleted successfully"
        }), 200

    except PyMongoError:
        return jsonify({
            "error": "Unable to delete todo"
        }), 500


# Run Flask application
if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
