from flask import Flask, request, jsonify
from pymongo import MongoClient
import os

app = Flask(__name__)

mongo_uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(mongo_uri)
db = client.notesdb
notes_collection = db.notes

@app.route("/")
def home():
    return jsonify({"message": "Notes App is running"})

@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json()
    note = {"text": data.get("text")}
    notes_collection.insert_one(note)
    return jsonify({"status": "note added"}), 201

@app.route("/notes", methods=["GET"])
def get_notes():
    notes = list(notes_collection.find({}, {"_id": 0}))
    return jsonify(notes)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)