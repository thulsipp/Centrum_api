import csv
from datetime import datetime
from celery import shared_task
from .models import Customer

@shared_task
def import_customers_from_csv(file_path):
    with open(file_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            Customer.objects.update_or_create(
                customer_id=row.get("Customer Id"),
                defaults={
                    "first_name": row.get("First Name"),
                    "last_name": row.get("Last Name"),
                    "company": row.get("Company"),
                    "city": row.get("City"),
                    "country": row.get("Country"),
                    "phone1": row.get("Phone 1"),
                    "phone2": row.get("Phone 2"),
                    "email": row.get("Email"),
                    "subscription_date": (
                        datetime.strptime(row.get("Subscription Date"), "%Y-%m-%d").date()
                        if row.get("Subscription Date") else None
                    ),
                    "website": row.get("Website"),
                }
            )
    return f"Imported customers from {file_path}"
