from flask import request, jsonify
from app.app import app, db
from app.models import User
import requests
import argparse
import jwt


@app.route('/login', methods=['POST'])
def login():
    appid = app.config['WX_APPID'] 
    secret = app.config['WX_SECRET_KEY']
    code = request.json['code'] 
    url = f'https://api.weixin.qq.com/sns/jscode2session?appid={appid}&secret={secret}&js_code={code}&grant_type=authorization_code'
    result = requests.get(url).json() 
    openid = result['openid']
    session_key = result['session_key'] 
    user = User.query.filter_by(openid=openid).first()
    if not user:
        user = User(openid=openid)
        db.session.add(user)
        db.session.commit()
    token = jwt.encode({'openid': openid}, app.config['SECRET_KEY'], algorithm='HS256') # 生成jwt token
    return jsonify({'token': token.decode('utf-8'), 'openid': openid})

@app.route('/protected', methods=['GET'])
def protected():
    token = request.headers.get('Authorization').split()[1] # 获取请求头中的jwt token
    try:
        data = jwt.decode(token, app.config['WX_SECRET_KEY'], algorithms=['HS256']) # 验证jwt token
        openid = data['openid'] # 获取用户openid
        user = User.query.filter_by(openid=openid).first() # 查询用户是否存在于数据库中
        # TODO: 在此处完成需要保护的API逻辑
        return jsonify({'message': 'success'})
    except:
        return jsonify({'message': 'invalid token'})

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Flask app exposing port")
    parser.add_argument("--port", default=5000, type=int, help="port number")
    args = parser.parse_args()
    app.run(port=args.port, host="0.0.0.0")

