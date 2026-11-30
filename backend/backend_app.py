from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET'])
def get_posts():
    return jsonify(POSTS)


@app.route('/api/posts', methods=['POST'])
def add_post():
    data = request.get_json()

    # Check for missing fields
    if data is None:
        return jsonify({"error": "Invalid JSON data"}), 400

    missing_fields = []

    if 'title' not in data:
        missing_fields.append('title')

    if 'content' not in data:
        missing_fields.append('content')

    if missing_fields:
        return jsonify({
            "error": "Missing required fields",
            "missing_fields": missing_fields
        }), 400

    # Generate a unique ID
    new_id = max(post['id'] for post in POSTS) + 1

    # Create new post
    new_post = {
        "id": new_id,
        "title": data['title'],
        "content": data['content']
    }

    # Add post to the list
    POSTS.append(new_post)

    return jsonify(new_post), 201


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
