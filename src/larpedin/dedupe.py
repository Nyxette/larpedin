import hashlib


def clean(text):
    return " ".join(text.lower().split())

def content_hash(posting):
    city = posting.location
    city=city.split("(")[0].split(",")[0]
    key="|".join([clean(posting.company),clean(posting.title),clean(city)])
    return hashlib.sha256(key.encode()).hexdigest()
    
    