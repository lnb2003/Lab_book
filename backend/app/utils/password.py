import bcrypt


def hash_password(password: str) -> str:
    """对密码进行加密"""
    # password.encode("utf-8"): 把密码从str转换成bcrypt接收的字符串bytes
    #  bcrypt.gensalt()生成随机盐
    # bcrypt.hashpw()根据密码和盐计算密码哈希，返回bytes
    # .decode()将结果转换成字符串，存入数据库
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode()


def vertify_password(password, hashed_password) -> bool:
    """验证密码的有效性"""
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))
