import requests
import argparse
import logging
import yaml
import time
import jwt
from logging.handlers import RotatingFileHandler
from functools import wraps
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from app.app import app, db, args
# import models AFTER db init app
from app.models import User
import openai

logger = logging.getLogger(__name__)


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization').split()[1] # 获取请求头中的jwt token
        try:
            data = jwt.decode(token, app.config['JWT_SECRET_KEY'], algorithms=['HS256'], verify_exp=True) # 验证jwt token
            openid = data['openid'] # 获取用户openid
            user = User.query.filter_by(openid=openid).first() # 查询用户是否存在于数据库中
            return f(*args, **kwargs)
        except:
            return jsonify({'message': 'invalid token'})
    return decorated

def initialize_log():
    logging.basicConfig(level=logging.INFO)
    formatter = logging.Formatter('[%(asctime)s][%(name)s][%(levelname)s]: %(message)s [%(filename)s:%(lineno)d]')
    file_log_handler = RotatingFileHandler("logs/run.log", maxBytes=1024*1024*100, backupCount=10)
    file_log_handler.setFormatter(formatter)
    logging.getLogger().addHandler(file_log_handler)

openai.proxy = app.config['OPENAI_PROXY'] 
@app.route('/message',methods = ['POST'])
def mess():  # put application's code here
    message = request.json.get('msg')
    #print(message)
    openai.api_key = app.config['OPENAI_API_KEY']
    #messages = [
    #    {"role": "system", "content": "Your name is 小智菌, known everything. speaking chinese"},
    #    {"role": "user", "content": "What can u do?"},
    #    {"role": "assistant", "content": "Answearing"},
    #]
    messages = []
    messages.append({"role": "user", "content": message})
    completion = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=messages
    )

    logger.info(messages)
    #messages.append({"role": "assistant", "content": response["choices"][0]["message"].content})
    res = {
            "resmsg":completion,
            "code":200
            }
    return res

@app.route('/login', methods=['POST'])
def login():
    appid = app.config['WX_APPID'] 
    secret = app.config['WX_SECRET_KEY']
    code = request.json['code'] 
    url = f'https://api.weixin.qq.com/sns/jscode2session'
    params = {
        'appid': appid,
        'secret': secret,
        'js_code': code,
        'grant_type': 'authorization_code'
    }
    result = requests.get(url, params=params).json() 
    print(result)
    openid = result['openid']
    session_key = result['session_key'] 
    user = User.query.filter_by(openid=openid).first()
    if not user:
        user = User(openid=openid)
        db.session.add(user)
        db.session.commit()
    exp_time = int(time.time()) + 86400
    token = jwt.encode({'openid': openid, 'exp': exp_time}, app.config['JWT_SECRET_KEY'], algorithm='HS256') # 生成jwt token
    return jsonify({'token': token, 'openid': openid})

@app.route('/protected', methods=['GET'])
@token_required
def protected():
    return jsonify({'message': 'invalid token'})


if __name__ == '__main__':
    initialize_log()
    app.run(port=args.port, host="0.0.0.0")

