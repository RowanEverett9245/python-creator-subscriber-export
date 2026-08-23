"""Generate an export, store it, and print the short-lived download URL."""
from datetime import datetime, timezone
import sys

from infrai_storage import StorageClient, put_signed
from subscriber_export import export_active_subscribers


BUCKET = "creator-exports"


def main():
    subscribers = [
        {"subscriber_id": "sub_101", "email": "ana@example.com", "status": "active"},
        {"subscriber_id": "sub_102", "email": "bo@example.com", "status": "paused"},
    ]
    client = StorageClient()
    key = "exports/active-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ".csv"
    content = export_active_subscribers(subscribers)
    bucket_created = False
    object_uploaded = False
    try:
        client.create_bucket(BUCKET)
        bucket_created = True
        signed_put = client.presign(BUCKET, key, "put")
        put_signed(signed_put["url"], content)
        object_uploaded = True
        signed_get = client.presign(BUCKET, key, "get")
        print(signed_get["url"])
    finally:
        if object_uploaded:
            client.delete_object(BUCKET, key)
        if bucket_created:
            client.delete_bucket(BUCKET)


if __name__ == "__main__":
    sys.exit(main())
