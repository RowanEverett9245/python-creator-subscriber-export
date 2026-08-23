"""Business decision: only active subscribers enter the creator export."""
import csv
import io


def export_active_subscribers(rows):
    selected = [row for row in rows if row["status"] == "active"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=["subscriber_id", "email"])
    writer.writeheader()
    writer.writerows({"subscriber_id": row["subscriber_id"], "email": row["email"]}
                     for row in selected)
    return output.getvalue().encode("utf-8")
