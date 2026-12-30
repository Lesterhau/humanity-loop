"""Generate the complete ADL #320 candidate against a pinned local checkout.
Usage: python 2026-12-30-adl-320-full-patch.py /path/to/pinned/adl > candidate.patch
Read only; no network, environment credentials, real observation data or writes.
Review the patch and run the upstream Django dispatcher tests before submission.
"""
import difflib
import hashlib
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
dispatcher = "adl/src/adl/core/dispatchers/wis2box.py"
tests = "adl/src/adl/core/tests/test_wis2box_csv.py"

def read_pinned(path, expect):
    raw = (root / path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expect:
        raise SystemExit("Wrong source pin: " + path)
    return raw.decode("utf-8")

def require_hash(value, expect):
    if hashlib.sha256(value.encode("utf-8")).hexdigest() != expect:
        raise SystemExit("Unexpected candidate hash")

s = read_pinned(dispatcher, "7bf817bbbc4093bfc138df7b5f905988ff6b7f776f25faf90df9def2d568dc6e")
t = read_pinned(tests, "6eb6f60c0c08c7731fa4a29c8d591db06b22ed597e52dd3f1677fe548188aca1")
s2 = s.replace("from django.utils import timezone as dj_timezone\n", "")
s2 = re.sub(r"def hourly_aggregate_data_records\(channel, data_records\):[\s\S]*?(?=def get_station_column_value)", "", s2)
s2 = s2.replace('logger.error("Error converting record to CSV. Skipping...")', 'logger.error("Error converting record to CSV. Skipping...")\n            continue')

edit = '''

class Wis2BoxUploadTests(Wis2BoxCsvTestCase):
    @patch("adl.core.dispatchers.wis2box.get_minio_client")
    def test_bad_conversion_does_not_abort_remaining_uploads(self, get_minio):
        self.map_and_observe("air_temperature", 20.0)
        [first] = get_station_dispatch_records(self.channel, self.link)
        second = dict(first, timestamp=OBS_TIME + timedelta(hours=1))
        missing_station = dict(first, station_id=None)
        missing_time = dict(second, timestamp=None)

        count, last_sent = upload_to_wis2box(
            self.channel, [first, missing_station, second, missing_time]
        )

        self.assertEqual((count, last_sent), (2, second["timestamp"]))
        uploads = get_minio.return_value.put_object.call_args_list
        expected = [
            f"{self.channel.dataset_id}/WIGOS_{self.station.wigos_id}_{record['timestamp'].strftime('%Y%m%dT%H%M%S')}.csv"
            for record in (first, second)
        ]
        self.assertEqual([call.args[1] for call in uploads], expected)

    @patch("adl.core.dispatchers.wis2box.get_minio_client")
    def test_bad_conversions_only_do_not_upload_or_advance(self, get_minio):
        count, last_sent = upload_to_wis2box(
            self.channel, [{"station_id": self.station.id}, {"timestamp": OBS_TIME}]
        )
        self.assertEqual((count, last_sent), (0, None))
        get_minio.return_value.put_object.assert_not_called()
'''
t2 = t.replace("from datetime import datetime, timezone as py_tz", "from datetime import datetime, timedelta, timezone as py_tz")
t2 = t2.replace("from io import StringIO", "from io import StringIO\nfrom unittest.mock import patch")
t2 = t2.replace("from adl.core.dispatchers.wis2box import channel_record_to_wis2box_csv", "from adl.core.dispatchers.wis2box import channel_record_to_wis2box_csv, upload_to_wis2box") + edit
require_hash(s2, "f87b0fb379ac8fe0a0d43c6c65530088b88aad52af74003c9ac04e335b700ae7")
require_hash(t2, "1509130b7ac8b30efafee44dfb1df38bd8adf19a1ea410dad2f60367eef2b760")

def udiff(before, after, name):
    return "".join(difflib.unified_diff(before.splitlines(True), after.splitlines(True), fromfile="a/"+name, tofile="b/"+name))

diff = udiff(s,s2,dispatcher) + udiff(t,t2,tests)
require_hash(diff, "4f4dace56396d21f07f009060d79bb3787a53357e7210b9774390cc9dd06a4a0")
sys.stdout.write(diff)
