import hashlib
import importlib.util
import subprocess
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('heading', ROOT / 'scripts/migrate-target-role-headings.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


# The clinical reports workspace was corrected to stop reporting false readiness
# and to use shared presentation. Keep the original migration input pin and
# exact replay; admit only this separately reviewed, byte-for-byte successor.
REVIEWED_PATH = 'packages/primecare_ui/lib/src/features/generated_screens/clinical_director_reports.dart'
HISTORICAL_REVISION = 'a36a125253cf729c50ce7a68ad5c9de0dfaa279b'
HISTORICAL_OUTPUT_SHA256 = '9cda82adcc4084b1422c430fd4b80bfa024c1e1b0a1af4f33fb1f6d3f2bc8352'
REVIEWED_OUTPUT_SHA256 = '79f89d6a959185e8e6b865b6624a2a1c4814bdcee12a2c9ec86759b572c0c9c8'


def digest(source):
    return hashlib.sha256(source.encode()).hexdigest()


def admitted_reviewed_successor(path, current, historical, row):
    return (
        path == REVIEWED_PATH == row['path']
        and digest(historical) == HISTORICAL_OUTPUT_SHA256
        and digest(current) == REVIEWED_OUTPUT_SHA256
        and historical.count(row['new']) == current.count(row['new']) == 1
        and historical.count(row['old']) == current.count(row['old']) == 0
    )


def historical_output():
    return subprocess.check_output(
        ['git', 'show', f'{HISTORICAL_REVISION}:{REVIEWED_PATH}'],
        cwd=ROOT, text=True,
    )


class TargetRoleHeadingsTest(unittest.TestCase):
    def test_all_actual_sources_round_trip_and_idempotence(self):
        self.assertEqual(len(m.MANIFEST), 131)
        imports = '\n'.join(p.read_text() for p in (ROOT/'packages/primecare_ui/test').glob('*compile_test.dart'))
        for row in m.MANIFEST:
            current = (ROOT/row['path']).read_text()
            if row['path'] == REVIEWED_PATH:
                historical = historical_output()
                self.assertTrue(admitted_reviewed_successor(
                    row['path'], current, historical, row))
                self.assertEqual(m.migrate(current), (current, 0))
                # Replay the exact original migration rather than replacing
                # its source pin with a later edited workspace.
                migration_output = historical
            else:
                migration_output = current
            original = migration_output.replace(row['new'], row['old'])
            self.assertEqual(digest(original), row['sha256'], row['path'])
            updated, count = m.migrate(original)
            self.assertEqual(count, 1, row['path'])
            self.assertEqual(updated, migration_output)
            self.assertEqual(updated.replace(row['new'], row['old']), original)
            self.assertEqual(m.migrate(updated), (updated, 0))
            self.assertIn('src/features/generated_screens/'+Path(row['path']).name, imports)


    def test_reviewed_successor_rejects_unreviewed_source_and_heading(self):
        row = next(r for r in m.MANIFEST if r['path'] == REVIEWED_PATH)
        current = (ROOT/REVIEWED_PATH).read_text()
        historical = historical_output()
        self.assertTrue(admitted_reviewed_successor(
            REVIEWED_PATH, current, historical, row))
        for changed in (
            current + '\n',
            current.replace('Target Role: Clinical Director', 'Target Person: Clinical Director'),
            current.replace('NOT VERIFIED', '100% READY'),
            current.replace('Unavailable', 'Execute Action'),
        ):
            self.assertNotEqual(changed, current)
            self.assertFalse(admitted_reviewed_successor(
                REVIEWED_PATH, changed, historical, row))
            self.assertEqual(m.migrate(changed), (changed, 0))
        self.assertFalse(admitted_reviewed_successor(
            'other.dart', current, historical, row))
        self.assertFalse(admitted_reviewed_successor(
            REVIEWED_PATH, current, historical + '\n', row))

    def test_native_fixture_matches_each_former_palette(self):
        fixture = (ROOT/'packages/primecare_ui/test/fixtures/target_role_headings_fixture.dart').read_text()
        for row in m.MANIFEST:
            self.assertIn(row['new'].splitlines()[2].strip(), fixture)
        self.assertEqual(fixture.count('return Text('), 5)

    def test_modified_source_is_rejected(self):
        row = m.MANIFEST[0]
        current = (ROOT/row['path']).read_text()
        source = current.replace(row['new'], row['old'])
        for changed in [source+'\n', source.replace('context.theme','otherTheme'),
                        source.replace("import 'package:flutter/material.dart';", ''),
                        source.replace('Target Role:', 'Target Person:'),
                        source.replace('fontSize: 14', 'fontSize: 15'),
                        source.replace('theme.colors.surface', 'theme.colors.primary')]:
            self.assertEqual(m.migrate(changed), (changed, 0))

    def test_all_patterns_use_the_same_heading_role(self):
        for row in m.MANIFEST:
            self.assertIn('theme.colors.onSurface', row['new'])
            self.assertNotIn('const TextStyle', row['new'])
            self.assertEqual(row['old'].splitlines()[1], row['new'].splitlines()[1])
            self.assertEqual(row['new'].replace('style: TextStyle', 'style: const TextStyle').replace(
                'theme.colors.onSurface', row['old'].split('color: ')[1].split(', fontSize')[0]), row['old'])


if __name__ == '__main__':
    unittest.main()
