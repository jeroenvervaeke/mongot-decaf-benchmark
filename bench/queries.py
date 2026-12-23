"""The search commands of the benchmark, as mongod sends them to mongot.

Each query class has 200 commands made from a fixed seed, so every round sends the same ones.
The words come from the vocabulary of gen.js, with the same skew."""
import base64
import json
import random
import uuid

CLASSES = ["term", "phrase", "compound", "fuzzy", "wildcard", "facet", "sort", "highlight", "vector-ann", "vector-exact"]
CLIENTS = [1, 8, 32]

TEXT_INDEX = {"mappings": {"dynamic": False, "fields": {
    "title": {"type": "string"}, "body": {"type": "string"}, "category": [{"type": "token"}, {"type": "stringFacet"}],
    "year": {"type": "number"}, "published": {"type": "date"}, "rating": {"type": "number"}}}}
VECTOR_INDEX = {"fields": [{"type": "vector", "path": "v", "numDimensions": 768, "similarity": "cosine"},
                           {"type": "filter", "path": "cat"}, {"type": "filter", "path": "_id"}]}


def binary(collection_uuid):
    """A UUID as extended JSON, the way mongod passes the collection UUID."""
    return {"$binary": {"base64": base64.b64encode(uuid.UUID(collection_uuid).bytes).decode(), "subType": "04"}}


def text_command(text_uuid, query, **extra):
    return {"search": "text", "$db": "fz", "collectionUUID": binary(text_uuid), "query": {"index": "default", **query}, **extra}


def vector_command(vec_uuid, **query):
    return {"vectorSearch": "vec", "$db": "fz", "collectionUUID": binary(vec_uuid), "index": "vec", "path": "v", **query}


def manage(collection, collection_uuid, user_command):
    return {"manageSearchIndex": collection, "$db": "fz", "collectionUUID": binary(collection_uuid), "userCommand": user_command}


def by_class(text_uuid, vec_uuid):
    """200 commands per query class, one extended JSON line each."""
    r = random.Random(1)

    def word():
        n = int((r.random() ** 2.5) * 5000)
        return "w" + base36(n) + ["", "ing", "ed", "s"][n % 4]

    def vector():
        v = [r.uniform(-1, 1) for _ in range(768)]
        norm = sum(x * x for x in v) ** 0.5
        return [x / norm for x in v]

    batch = {"cursorOptions": {"batchSize": 10}}
    text = lambda query: text_command(text_uuid, query, **batch)
    vec = lambda **query: vector_command(vec_uuid, limit=10, **query)
    make = {
        "term": lambda: text({"text": {"query": word(), "path": "body"}}),
        "phrase": lambda: text({"phrase": {"query": f"{word()} {word()}", "path": "body", "slop": 1}}),
        "compound": lambda: text({"compound": {"must": [{"text": {"query": word(), "path": "body"}}],
                                               "filter": [{"range": {"path": "year", "gte": 1980}}],
                                               "should": [{"equals": {"path": "category", "value": "c01"}}]}}),
        "fuzzy": lambda: text({"text": {"query": word(), "path": "body", "fuzzy": {"maxEdits": 1}}}),
        "wildcard": lambda: text({"wildcard": {"query": word()[:3] + "*", "path": "title", "allowAnalyzedField": True}}),
        "facet": lambda: text({"facet": {"operator": {"text": {"query": word(), "path": "body"}},
                                         "facets": {"c": {"type": "string", "path": "category"}}}}),
        "sort": lambda: text({"text": {"query": word(), "path": "body"}, "sort": {"rating": -1}}),
        "highlight": lambda: text({"text": {"query": word(), "path": "body"}, "highlight": {"path": "body"}}),
        "vector-ann": lambda: vec(queryVector=vector(), numCandidates=100),
        "vector-exact": lambda: vec(queryVector=vector(), exact=True),
    }
    return {name: [json.dumps(make[name]()) for _ in range(200)] for name in CLASSES}


def base36(n):
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while True:
        out = digits[n % 36] + out
        n //= 36
        if n == 0:
            return out
