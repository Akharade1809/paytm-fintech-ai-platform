import hashlib


def create_hash(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def create_record(disclosure_type, source):
    return {
        "disclosure_type": disclosure_type,
        "source": source,
        "sha256": create_hash(source),
    }


def verify_record(record):
    expected_hash = create_hash(record["source"])

    return expected_hash == record["sha256"]