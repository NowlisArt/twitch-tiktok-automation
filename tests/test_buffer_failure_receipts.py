import unittest
from unittest.mock import patch
from test_pipeline import NOW
from test_two_accounts import SUN
import buffer_publish as b


class FailureReceiptTests(unittest.TestCase):
    def test_failed_post_retains_provider_reason_and_reservation(self):
        clip = {'clip_id': 'example', 'buffer_post_id': 'post',
                'buffer_channel_id': SUN['channel_id'], 'reservation_id': 'reserved'}
        post = {'id': 'post', 'channelId': SUN['channel_id'], 'status': 'error',
                'error': {'message': 'Video processing timed out.', 'rawError': 'private payload'}}
        b.reconcile({'created': [clip]}, [post], NOW, SUN)
        self.assertEqual('Video processing timed out.', clip['buffer_error'])
        self.assertEqual('buffer_reported_failed', clip['status'])
        self.assertEqual('reserved', clip['reservation_id'])
        self.assertNotIn('private payload', str(clip))
        post.update(status='sent', sentAt=NOW.isoformat(), externalLink='https://www.tiktok.com/example')
        b.reconcile({'created': [clip]}, [post], NOW, SUN)
        self.assertNotIn('buffer_error', clip)
        self.assertEqual('buffer_reported_published', clip['status'])

    def test_display_message_redacts_credentials_and_urls(self):
        with patch.dict(b.os.environ, {'BUFFER_API_KEY_NOVEL': 'example-secret'}):
            message = b.publishing_error({'error': {'message':
                'Failed example-secret https://private.test/media?secret=1 user@example.test'}})
        self.assertNotIn('example-secret', message)
        self.assertNotIn('https://', message)
        self.assertNotIn('@', message)
        self.assertEqual('', b.publishing_error({'error': None}))

    def test_post_query_requests_display_error_only(self):
        self.assertIn('error { message }', b.POST_FIELDS)
        self.assertNotIn('rawError', b.POST_FIELDS)


if __name__ == '__main__':
    unittest.main()
