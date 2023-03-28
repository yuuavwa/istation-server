import requests
import argparse
import yaml
import time
import jwt
from functools import wraps
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from app.app import app, db, args
# import models AFTER db init app
from app.models import User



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
    app.run(port=args.port, host="0.0.0.0")

