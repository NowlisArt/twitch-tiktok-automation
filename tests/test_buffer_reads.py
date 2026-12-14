import io
import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import buffer_publish as b


def reply(data):
    return io.BytesIO(json.dumps(data).encode())


def failure(code):
    return reply({'errors': [{'message': 'Failure secret-test-value https://example.org/private',
                               'extensions': {'code': code}}]})


class BufferReadTests(unittest.TestCase):
    def setUp(self):
        for mock in (patch.dict(os.environ, {'BUFFER_API_KEY': 'secret-test-value'}),
                     patch.object(b.time, 'sleep'), patch.object(b.urllib.request, 'urlopen')):
            self.addCleanup(mock.stop)
            mock.start()

    def test_temporary_read_recovers(self):
        b.urllib.request.urlopen.side_effect = [failure('INTERNAL_SERVER_ERROR'), TimeoutError(),
                                               reply({'data': {'channels': []}})]
        self.assertEqual({'channels': []}, b.request('query {channels}'))
        self.assertEqual(2, b.time.sleep.call_count)

    def test_mutation_never_replayed(self):
        b.urllib.request.urlopen.side_effect = [failure('INTERNAL_SERVER_ERROR')]
        with self.assertRaises(b.BufferError) as err:
            b.request('mutation {createPost}')
        self.assertNotIn('Failure', str(err.exception))
        b.urllib.request.urlopen.assert_called_once()
        b.time.sleep.assert_not_called()

    def test_permission_error_is_safe_and_final(self):
        b.urllib.request.urlopen.side_effect = [failure('FORBIDDEN')]
        with self.assertRaisesRegex(b.BufferError, 'channels: FORBIDDEN') as err:
            b.request('query {channels}')
        for value in ('secret-test-value', 'example.org'):
            self.assertNotIn(value, str(err.exception))
        b.time.sleep.assert_not_called()

    def test_read_budget_is_bounded(self):
        b.urllib.request.urlopen.side_effect = TimeoutError()
        with self.assertRaises(TimeoutError):
            b.request('query {channels}')
        self.assertEqual(3, b.urllib.request.urlopen.call_count)

    def test_quota_not_retried(self):
        b.urllib.request.urlopen.side_effect = HTTPError(
            'https://api.buffer.com', 429, 'quota', {}, failure('RATE_LIMIT_EXCEEDED'))
        with self.assertRaisesRegex(b.BufferError, 'HTTP 429.*RATE_LIMIT_EXCEEDED'):
            b.request('query {channels}')
        b.time.sleep.assert_not_called()
