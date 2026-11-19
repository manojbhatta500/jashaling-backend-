from passlib.hash import bcrypt


def make_hash(password):
    hashed_pd = bcrypt.hash(password)
    return hashed_pd

def check_hash_value(hash_value,password)->bool:
    return bcrypt.verify(password,hash_value)
