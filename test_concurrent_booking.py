import requests
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8000/api/bookings"

EVENT_ID = "f298b872-1ad0-4af6-b022-1ce19ef32853"
SEAT_ID = "c1505bfe-0cba-42ca-8699-80e7829e9e88"

def book(customer_name, email):
    response = requests.post(
        URL,
        json={
            "event_id": EVENT_ID,
            "seat_id": SEAT_ID,
            "customer_name": customer_name,
            "customer_email": email
        }
    )

    return customer_name, response.status_code, response.json()


name1 = input("Enter first customer name: ")
email1 = input("Enter first customer email: ")

name2 = input("Enter second customer name: ")
email2 = input("Enter second customer email: ")


with ThreadPoolExecutor(max_workers=2) as executor:
    futures = [
        executor.submit(book, name1, email1),
        executor.submit(book, name2, email2)
    ]

    for future in futures:
        print(future.result())