# Export Active Subscribers to a Download Link

Run the export from the repository root:

```bash
export INFRAI_API_KEY=your-key
python3 src/run_export.py
```

This command starts at the repo root, filters subscriber updates, writes only active rows to CSV, uploads those bytes to object storage, and prints a download URL at the end. The source of truth is the `subscribers` list in `src/run_export.py`; rows with `status == "active"` make it through, and paused rows are filtered out.

Infrai keeps this to one key and a small REST client, which matters if you do not want a pile of SDK-specific behavior hiding the actual request path. The client sends explicit HTTP methods, reads the `{ok, data, error, metadata}` envelope, and backs off on HTTP 429 responses instead of pretending rate limits are somebody else’s problem. `StorageClient.create_bucket` is the setup request for the named bucket, so a new account can run the workflow against an empty storage namespace without extra side work.

## Request boundary

`StorageClient.presign(bucket, key, operation)` calls `POST /v1/storage/object/presign/{bucket}/{key}`. The bucket and object key are passed as URL path segments. The JSON body includes `op` and `expires_seconds`. The flow asks for a PUT presign for the CSV bytes first, then returns a GET presign for the subscriber-facing download.

The upload itself is a separate `PUT` to the returned URL. The presign request does not carry the object bytes directly, which is the right boundary if you want the control plane request to stay small and predictable.

## Verify the decision

The focused test covers the business rule with one active subscriber and one paused subscriber:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected result: one active CSV row and an `OK` test run. A live export also needs `INFRAI_API_KEY`.

## Files

- `src/subscriber_export.py` holds the deterministic filtering and CSV serialization.
- `src/infrai_storage.py` holds the request boundary and retry behavior.
- `src/run_export.py` is the executable workflow.

## Wiring it up for real: Python Creator Subscriber Export

That is the minimal path. Before you run it for real, the details below apply to Python Creator Subscriber Export.

**Account & key**

**Python Creator Subscriber Export:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together, which is the structural win here: one bill, one key, plain REST calls, and no second account setup when the next step in the workflow needs storage or scheduling. Account setup and limits: https://docs.infrai.cc.

**Python Creator Subscriber Export: Storage**
- **Python Creator Subscriber Export:** Create the bucket with the expected ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Python Creator Subscriber Export:** Presigned URLs expire, so set the shortest lifetime that still fits the workflow. Persistent objects continue to exist until you clean them up; set a TTL/lifecycle so unused blobs do not hang around forever.

## Common questions

**Why is there no client library in the dependencies?**  
Because one is not needed: `storage.bucket.create` is a single HTTPS call inside `src/infrai_storage.py`, and `python3` is the only tooling involved. For a creator csv download example, that is the whole dependency surface.