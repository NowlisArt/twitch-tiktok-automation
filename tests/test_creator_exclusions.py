import unittest
from test_pipeline import candidate, NOW
import pipeline as p
import quality as q
import distribute as d


class CreatorExclusionTests(unittest.TestCase):
    def test_mert_source_is_excluded_before_discovery(self):
        self.assertNotIn('mertabimula', p.authorized_channels())
        self.assertIsNone(q.rights_for('mertabimula', NOW))

    def test_other_sources_with_mert_mentions_are_also_blocked(self):
        clip = candidate('owner-exclusion')
        clip.update(streamer='xrohat', original_title='Mert Clip')
        self.assertIn('creator excluded by owner', q.publication_reasons(clip, NOW))
        self.assertFalse(d.eligible(clip, 85))
        self.assertFalse(p.worth_testing({'channel_login': 'xrohat', 'title': 'MERT Clip'}))

    def test_case_insensitive_hashtags_and_word_boundaries(self):
        self.assertTrue(q.creator_excluded({'caption': '#MERTABIMULA'}))
        self.assertTrue(q.creator_excluded({'title': 'Mert: Reaktion'}))
        self.assertFalse(q.creator_excluded({'streamer': 'papaplatte', 'title': 'Sommertrip'}))
