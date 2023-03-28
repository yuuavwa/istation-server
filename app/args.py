import argparse


parser = argparse.ArgumentParser(description="Flask app exposing port")
parser.add_argument("--port", default=5000, type=int, help="port number")
parser.add_argument("--config", default="iss.conf", type=str, help="config file path")
args = parser.parse_args()
