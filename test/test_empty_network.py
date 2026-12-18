"""Reproduce the blog experiment with two fictional local projects."""
import tempfile
import unittest
from pathlib import Path
from test_projects import brief, s


class EmptyNetworkTests(unittest.TestCase):
    def test_working_tool_and_planned_tool(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = s.database(Path(tmp))
            self.addCleanup(db.close)
            # The game has a trailer ready to cut but needs a way to reach players.
            project = brief(id='tv-game', offer=['automation'], need=['video', 'distribution'],
                            evidence='A TV cooking game runs with a remote.',
                            goal='Recruit testers for one evening.',
                            gap='Need a short trailer and somewhere to show it.',
                            give='Can bring a playable build.', terms=['game'],
                            test='Invite a group to play a single round.')
            cutter = brief(id='clip-tool', offer=['video'], need=['design'],
                           evidence='A tool can cut short previews from a recording.',
                           goal='Make an example reel.', gap='Need a cover design.',
                           give='Cut a short teaser.', terms=['clip'],
                           test='Cut a sample and ask a viewer to explain the game.')
            def offline(briefs):
                def reject(*args):
                    self.fail('Unexpected network access')
                result = s.discover(db, briefs, network=False, read=reject)
                self.assertEqual(result['network'], 'off')
                self.assertEqual(result['proposals'], [])
                return result['possible_reuse']
            before = db.total_changes
            self.assertEqual(offline([project]), [])
            self.assertEqual(offline([project, cutter]), [
                {'from': 'clip-tool', 'to': 'tv-game', 'possible_capabilities': ['video']}])
            self.assertEqual(offline([project, dict(cutter, stage='planned')]), [])
            self.assertEqual(before, db.total_changes)
