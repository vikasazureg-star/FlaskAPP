from flask import Flask, render_template, request
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

load_dotenv()

mongo_uri = os.getenv("MONGO_URI")
client = MongoClient(mongo_uri, serverSelectionTimeoutMS=8000) if mongo_uri else None
collection = client.CollegeDB.College if client else None
todo_collection = client.CollegeDB.ToDoItems if client else None
app = Flask(__name__, template_folder="Templates")


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/to-do", methods=["GET"])
def todo():
    return render_template("to-do.html")

@app.route("/api/<name>&<age>&<class>")
def student_api(name, age,stand):
    return {"name": name, "age": age,"class":stand}


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    item = {
        "itemId": request.form.get("itemId", "").strip(),
        "itemUuid": request.form.get("itemUuid", "").strip(),
        "itemHash": request.form.get("itemHash", "").strip(),
        "itemName": request.form.get("itemName", "").strip(),
        "itemDescription": request.form.get("itemDescription", "").strip(),
    }

    if not all(item.values()):
        return {
            "error": "Item ID, UUID, hash, name, and description are required."
        }, 400

    if todo_collection is None:
        return {"error": "MongoDB is not configured. Set MONGO_URI."}, 500

    try:
        result = todo_collection.insert_one(item)
    except ServerSelectionTimeoutError:
        app.logger.exception("Could not connect to MongoDB while saving a to-do item.")
        return {"error": "Could not connect to MongoDB."}, 503

    return {
        "message": "To-do item saved successfully.",
        "item_id": str(result.inserted_id),
    }, 201


@app.route("/submit", methods=["POST"])
def submit():
    student = {
        "name": request.form.get("name", "").strip(),
        "age": request.form.get("age", "").strip(),
        "class": request.form.get("class", "").strip(),
        "gender": request.form.get("gender", "").strip(),
    }

    if not all(student.values()):
        return render_template("index.html", error="Please fill in all fields."), 400

    try:
        student["age"] = int(student["age"])
    except ValueError:
        return render_template("index.html", error="Age must be a whole number."), 400

    if collection is None:
        return render_template("index.html", error="MongoDB is not configured. Set MONGO_URI."), 500

    try:
        collection.insert_one(student)
    except ServerSelectionTimeoutError:
        app.logger.exception("Could not connect to MongoDB while saving a student.")
        return render_template(
            "index.html",
            error="Could not connect to MongoDB. Check Atlas network access and your network firewall.",
        ), 503

    return render_template("index.html", success="Student saved successfully.")


if __name__ == "__main__":
    app.run(debug=True)
