import csv
from datetime import datetime
from celery import shared_task
from django.db import transaction
from .models import Customer

def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except:
        return None

@shared_task
def import_customers_from_csv(file_path):
    batch = []
    batch_size = 5000  # perfect size for PostgreSQL

    with open(file_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for row in reader:

            batch.append(
                Customer(
                    customer_id=row.get("Customer Id"),           # <-- from CSV
                    first_name=row.get("First Name", ""),
                    last_name=row.get("Last Name", ""),
                    company=row.get("Company"),
                    city=row.get("City"),
                    country=row.get("Country"),
                    phone1=row.get("Phone 1"),
                    phone2=row.get("Phone 2"),
                    email=row.get("Email"),
                    subscription_date=parse_date(row.get("Subscription Date")),
                    website=row.get("Website"),
                )
            )

            if len(batch) >= batch_size:
                with transaction.atomic():
                    Customer.objects.bulk_create(
                        batch,
                        batch_size=batch_size,
                        ignore_conflicts=True
                    )
                batch.clear()

        # Final remaining rows
        if batch:
            with transaction.atomic():
                Customer.objects.bulk_create(
                    batch,
                    batch_size=batch_size,
                    ignore_conflicts=True
                )

    return "CSV import completed"
