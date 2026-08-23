"""Small REST client for the storage calls used by this example."""
import json
import os
import time
import urllib.error
import urllib.request


class InfraiError(RuntimeError):
    pass


class StorageClient:
    def __init__(self, api_key=None, base_url="https://api.infrai.cc"):
        self.api_key = api_key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def _call(self, method, path, body=None):
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(4):
            request = urllib.request.Request(
                self.base_url + path,
                data=payload,
                method=method,
                headers={"Authorization": "Bearer " + self.api_key,
                         "Content-Type": "application/json"},
            )
            try:
                with urllib.request.urlopen(request, timeout=30) as response:
                    envelope = json.loads(response.read().decode())
                if not envelope.get("ok"):
                    raise InfraiError(str(envelope.get("error")))
                return envelope.get("data")
            except urllib.error.HTTPError as error:
                if error.code != 429 or attempt == 3:
                    raise
                retry_after = error.headers.get("Retry-After")
                delay = float(retry_after) if retry_after else 2 ** attempt
                time.sleep(delay)
        raise InfraiError("request retries exhausted")

    def create_bucket(self, name):
        return self._call("POST", "/v1/storage/bucket/create", {"name": name})

    def delete_bucket(self, name):
        return self._call("DELETE", "/v1/storage/bucket/delete/" + name)

    def delete_object(self, bucket, key):
        return self._call(
            "DELETE",
            "/v1/storage/object/delete/" + bucket + "/" + key,
        )

    def presign(self, bucket, key, operation, expires_seconds=600):
        # Canonical storage.object.presign call for the export boundary.
        return self._call(
            "POST",
            "/v1/storage/object/presign/" + bucket + "/" + key,
            {"op": operation, "expires_seconds": expires_seconds},
        )


def put_signed(url, data):
    request = urllib.request.Request(url, data=data, method="PUT")
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status
