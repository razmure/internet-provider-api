from flask import Flask, request, jsonify
from ariadne import graphql_sync
from ariadne.explorer import ExplorerGraphiQL
from database import init_db, db_session
from schema import schema

app = Flask(__name__)

@app.route("/graphql", methods=["GET"])
def graphql_playground():
    explorer_html = ExplorerGraphiQL().html(None)
    return explorer_html, 200

@app.route("/graphql", methods=["POST"])
def graphql_server():
    """GraphQL endpoint"""
    data = request.get_json()
    success, result = graphql_sync(
        schema,
        data,
        context_value=request,
        debug=app.debug
    )
    status_code = 200 if success else 400
    return jsonify(result), status_code

@app.teardown_appcontext
def shutdown_session(exception=None):
    db_session.remove()

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
