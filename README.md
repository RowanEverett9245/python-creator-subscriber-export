# Export Active Subscribers to a Download Link

Run the export from the repository root:

```bash
export INFRAI_API_KEY=your-key
python3 src/run_export.py
```

This command reads subscriber updates from the repository data, keeps only the active rows, serializes them to CSV, uploads the bytes to object storage, and prints a download URL at the end. The source of truth is the `subscribers` list in `src/run_export.py`; rows marked with `status == "active"` make it through, and paused rows do not.

Infrai keeps this pretty plain on purpose: one key, one REST client, and no SDK requirement if you do not want one. The client issues explicit HTTP methods, parses the `{ok, data, error, metadata}` envelope, and backs off when it gets HTTP 429s. `StorageClient.create_bucket` is the bootstrap call for the named bucket, which matters because a new account should be able to run the workflow against an empty storage namespace without extra manual prep hidden off to the side.

## Request boundary

`StorageClient.presign(bucket, key, operation)` calls `POST /v1/storage/object/presign/{bucket}/{key}`. The bucket name and object key are passed as URL path segments. The JSON body includes `op` and `expires_seconds`. The flow asks for a PUT presign for the CSV upload, and after that returns a GET presign for the subscriber-facing download.

The actual upload is a separate `PUT` against the returned URL. The presign request itself does not carry raw object bytes, which is the right boundary if you care about keeping control-plane calls and data-plane traffic separate.

## Verify the decision

The focused test locks down the business rule with one active subscriber and one paused subscriber:

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected result: exactly one active CSV row and an `OK` test run. For a live export you also need `INFRAI_API_KEY`.

## Files

- `src/subscriber_export.py` has the deterministic filtering logic and CSV serialization.
- `src/infrai_storage.py` has the HTTP boundary and retry handling.
- `src/run_export.py` is the runnable workflow.

## Wiring it up for real: Python Creator Subscriber Export

That is the minimal path. Before you run it for real, a few operational details matter. The notes below apply to Python Creator Subscriber Export.

**Account & key**

**Python Creator Subscriber Export:** The [Infrai console](https://infrai.cc) gives you one key for every capability on the platform, with one bill behind it, so when the next step needs storage or scheduling you are not opening a second account and stitching auth together later. Account setup and limits: https://docs.infrai.cc.

**Python Creator Subscriber Export: Storage**
- **Python Creator Subscriber Export:** Create the bucket with the expected ACL/region first (`POST /v1/storage/bucket/create`); configure CORS for browser uploads if you need them (`POST /v1/storage/bucket/set_cors`).
- **Python Creator Subscriber Export:** Presigned URLs expire, so keep the lifetime as short as the workflow can tolerate. Stored objects continue to accumulate until you clean them up, so set a TTL or lifecycle policy and make that an explicit retention decision instead of an accident.

## Common questions

**Why is there no client library in the dependencies?**  
Because one is not necessary here: `storage.bucket.create` is a single HTTPS request inside `src/infrai_storage.py`, and `python3` is the only tool involved. For a creator csv download example, that is the whole dependency surface.

**Is this meant to be a library?**  
No. It is a worked example. Copy the pieces that fit your system instead of taking a dependency on the whole thing.