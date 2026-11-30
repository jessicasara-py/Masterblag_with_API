from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_swagger_ui import get_swaggerui_blueprint


app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes


# Configure Swagger UI
SWAGGER_URL = "/api/docs"
API_URL = "/static/masterblog.json"

swagger_ui_blueprint = get_swaggerui_blueprint(
    SWAGGER_URL,
    API_URL,
    config={
        'app_name': 'Masterblog API'
    }
)


app.register_blueprint(swagger_ui_blueprint, url_prefix=SWAGGER_URL)

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET'])
def get_posts():
    sort = request.args.get('sort')
    direction = request.args.get('direction', 'asc')

    # Check if the sort field is valid
    if sort and sort not in ['title', 'content']:
        return jsonify({
            "error": "Invalid sort field. Use 'title' or 'content'."
        }), 400

    # Check if the sort direction is valid
    if direction not in ['asc', 'desc']:
        return jsonify({
            "error": "Invalid sort direction. Use 'asc' or 'desc'."
        }), 400

    # Keep the original order if no sort field is provided
    if not sort:
        return jsonify(POSTS), 200

    # Sort posts by the selected field
    sorted_posts = sorted(
        POSTS,
        key=lambda post: post[sort].lower(),
        reverse=(direction == 'desc')
    )

    return jsonify(sorted_posts), 200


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



@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    # Find the post with the given ID
    post = next((post for post in POSTS if post['id'] == post_id), None)

    # Check if the post exists
    if post is None:
        return jsonify({
            "error": f"Post with id {post_id} not found."
        }), 404

    # Delete the post
    POSTS.remove(post)

    # Return success message
    return jsonify({
        "message": f"Post with id {post_id} has been deleted successfully."
    }), 200


@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    data = request.get_json()

    # Find the post by ID
    post = None
    for p in POSTS:
        if p['id'] == post_id:
            post = p
            break

    # Check if the post exists
    if post is None:
        return jsonify({
            "error": f"Post with id {post_id} not found."
        }), 404

    # Update only the fields provided in the request
    if 'title' in data:
        post['title'] = data['title']

    if 'content' in data:
        post['content'] = data['content']

    return jsonify(post), 200


@app.route('/api/posts/search', methods=['GET'])
def search_posts():
    title = request.args.get('title')
    content = request.args.get('content')

    # Filter posts based on the provided search parameters
    results = []

    for post in POSTS:
        title_match = title and title.lower() in post['title'].lower()
        content_match = content and content.lower() in post['content'].lower()

        if title_match or content_match:
            results.append(post)

    return jsonify(results), 200


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
