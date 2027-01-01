import unittest
from test_two_accounts import SUN, DREAM
import buffer_publish as b


class ProviderBanGateTests(unittest.TestCase):
    def test_ban_blocks_only_affected_account_despite_future_scheduled_post(self):
        posts = [{'channelId': SUN['channel_id'], 'status': 'error',
                  'dueAt': '2026-12-31T10:00:00Z',
                  'error': {'message': 'TikTok is not allowing this post to publish due to the TikTok account being banned.'}},
                 {'channelId': SUN['channel_id'], 'status': 'scheduled',
                  'dueAt': '2027-01-01T10:00:00Z'}]
        self.assertTrue(b.provider_ban_block(SUN, posts))
        self.assertFalse(b.provider_ban_block(DREAM, posts))
        posts.append({'channelId': SUN['channel_id'], 'status': 'error',
                      'dueAt': '2027-01-01T10:00:00Z', 'error': {'message': 'Media failure.'}})
        self.assertTrue(b.provider_ban_block(SUN, posts))
        posts.append({'channelId': SUN['channel_id'], 'status': 'sent',
                      'sentAt': '2027-01-01T10:02:00Z'})
        self.assertFalse(b.provider_ban_block(SUN, posts))

    def test_media_failure_is_not_an_account_ban(self):
        self.assertFalse(b.provider_ban_block(SUN, [
            {'channelId': SUN['channel_id'], 'status': 'error',
             'dueAt': '2027-01-01T10:00:00Z', 'error': {'message': 'Media processing delayed.'}}]))
        self.assertFalse(b.provider_ban_block(SUN, []))
