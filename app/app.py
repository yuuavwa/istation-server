from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from app.args import args
import yaml

app = Flask(__name__)
app.config.from_file(args.config, load=yaml.safe_load)
app.app_context().push()
db = SQLAlchemy(app)

