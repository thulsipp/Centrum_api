import uuid

def generate_customer_id():
    return f"CUST-{uuid.uuid4().hex[:10].upper()}"
