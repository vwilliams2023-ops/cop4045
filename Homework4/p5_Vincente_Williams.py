import json
import os
import re
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for


DATABASE_PATH = Path(__file__).with_name("comments.db")
HASHTAG_TOKEN_PATTERN = re.compile(r"[A-Za-z0-9_]+")


def create_app(database_path=DATABASE_PATH):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))
    app.config["DATABASE"] = str(database_path)

    def connect_db():
        connection = sqlite3.connect(app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        return connection

    def initialize_database():
        with closing(connect_db()) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    author TEXT NOT NULL,
                    comment TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    hashtags TEXT NOT NULL
                )
                """
            )

    def format_timestamp(value):
        return datetime.fromisoformat(value).strftime("%m/%d/%Y %I:%M%p")

    def find_comments(search_text="", search_author=""):
        conditions = []
        parameters = []

        if search_text:
            search_items = re.findall(r"#?[A-Za-z0-9_]+", search_text)
            if not search_items:
                conditions.append("0 = 1")
            for item in search_items:
                pattern = f"%{item.lstrip('#')}%"
                conditions.append("(comment LIKE ? OR hashtags LIKE ?)")
                parameters.extend((pattern, pattern))

        if search_author:
            conditions.append("author LIKE ?")
            parameters.append(f"%{search_author}%")

        query = "SELECT author, comment, created_at, hashtags FROM comments"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY id DESC"
        with closing(connect_db()) as connection, connection:
            return connection.execute(query, parameters).fetchall()

    @app.route("/", methods=["GET", "POST"])
    def comment_page():
        initialize_database()

        if request.method == "POST":
            action = request.form.get("action")

            if action == "add_comment":
                name = request.form.get("name", "").strip()
                if not name or len(name) > 80:
                    flash("Enter a name between 1 and 80 characters.")
                    return redirect(url_for("comment_page"))
                session["user_name"] = name

                comment = request.form.get("comment", "").strip()
                raw_hashtags = request.form.get("hashtags", "").strip()

                if not comment:
                    flash("A comment cannot be empty.")
                elif len(comment) > 5000:
                    flash("Comments must be 5,000 characters or fewer.")
                elif len(raw_hashtags) > 500:
                    flash("Hashtags must be 500 characters or fewer.")
                else:
                    hashtags = []
                    valid_hashtags = True
                    for token in re.split(r"[\s,]+", raw_hashtags):
                        if not token:
                            continue
                        tag = token[1:] if token.startswith("#") else token
                        if not HASHTAG_TOKEN_PATTERN.fullmatch(tag):
                            valid_hashtags = False
                            break
                        if tag.casefold() not in {item.casefold() for item in hashtags}:
                            hashtags.append(tag)

                    if not valid_hashtags:
                        flash("Enter hashtags as words separated by commas or spaces.")
                    else:
                        created_at = datetime.now().astimezone().isoformat(timespec="seconds")
                        with closing(connect_db()) as connection, connection:
                            connection.execute(
                                """
                                INSERT INTO comments (author, comment, created_at, hashtags)
                                VALUES (?, ?, ?, ?)
                                """,
                                (name, comment, created_at, json.dumps(hashtags)),
                            )
                return redirect(url_for("comment_page"))

            flash("Unrecognized form submission.")
            return redirect(url_for("comment_page"))

        return render_template(
            "comment_page.html",
            comments=find_comments(),
            user_name=session.get("user_name"),
            decode_hashtags=json.loads,
            format_timestamp=format_timestamp,
        )

    @app.route("/search", methods=["GET"])
    def search_comments():
        initialize_database()
        search_text = request.args.get("search_text", "").strip()
        search_author = request.args.get("search_author", "").strip()
        return render_template(
            "search_page.html",
            comments=find_comments(search_text, search_author),
            user_name=session.get("user_name"),
            decode_hashtags=json.loads,
            format_timestamp=format_timestamp,
            search_text=search_text,
            search_author=search_author,
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)