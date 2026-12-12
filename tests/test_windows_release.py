"""Exercise the release artifacts and the publish step without a live repository."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import app_launcher
import app_updater
from scripts import verify_release
from test_app_updater import pe_payload

ROOT = Path(__file__).resolve().parents[1]
VERSION = app_launcher.APP_VERSION
TAG = 'v' + VERSION


class ReleaseBuildTests(unittest.TestCase):
    def test_tag_must_match_both_version_literals(self):
        for tag in ('', VERSION, TAG):
            self.assertEqual(verify_release.check_version(tag), VERSION)
        for tag in ('main', 'v1.0.0.0', TAG + '-rc1', TAG + '\n'):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                verify_release.check_version(tag)
        with patch.object(app_launcher, 'APP_VERSION', '1.2.3.4'), self.assertRaises(ValueError):
            verify_release.check_version(TAG)

    def test_release_checks_exe_and_zip_agree_and_writes_linux_checksums(self):
        with tempfile.TemporaryDirectory() as folder:
            dist = Path(folder)
            exe = dist / f'PaddleOCR_PDF_to_MD_{VERSION}.exe'
            exe.write_bytes(pe_payload())
            archive = app_updater.build_package(exe, VERSION, dist)
            checksum = dist / (exe.name + '.sha256.txt')
            checksum.write_bytes(f'{verify_release.sha256(exe)}  {exe.name}\r\n'.encode('ascii'))
            with patch.object(app_updater, 'windows_file_version', return_value='1.0.0.0'), self.assertRaises(ValueError):
                verify_release.verify_files(dist, VERSION)
            with patch.object(app_updater, 'windows_file_version', return_value=VERSION):
                self.assertEqual(verify_release.verify_files(dist, VERSION), exe)
                for item in (exe, archive):
                    digest = hashlib.sha256(item.read_bytes()).hexdigest()
                    self.assertEqual((dist / (item.name + '.sha256.txt')).read_bytes(),
                                     f'{digest}  {item.name}\n'.encode('ascii'))
                exe.write_bytes(pe_payload(1024))
                with self.assertRaisesRegex(ValueError, 'checksum'):
                    verify_release.verify_files(dist, VERSION)
                checksum.write_text(f'{verify_release.sha256(exe)}  {exe.name}\n', encoding='ascii')
                with self.assertRaisesRegex(ValueError, 'ZIP'):
                    verify_release.verify_files(dist, VERSION)


@unittest.skipUnless(sys.platform == 'linux' and shutil.which('jq'), 'Requires Bash and jq on Linux')
class ReleasePublishTests(unittest.TestCase):
    def setUp(self):
        try:
            import yaml
        except ImportError:
            self.skipTest('PyYAML is only needed to exercise the Actions workflow')
        workflow = yaml.safe_load((ROOT / '.github/workflows/windows-release.yml').read_text(encoding='utf-8'))
        publish = workflow['jobs']['publish']
        self.assertEqual(publish['needs'], 'build')
        self.assertEqual(publish['if'], "github.event_name == 'push' || github.event_name == 'release'")
        self.assertIn("github.event_name == 'pull_request'", workflow['jobs']['build']['if'])
        self.assertEqual(workflow['permissions'], {'contents': 'read'})
        self.assertEqual(publish['permissions'], {'contents': 'write'})
        self.script = publish['steps'][-1]['run']
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dist = Path(folder.name)
        self.exe = f'PaddleOCR_PDF_to_MD_{VERSION}.exe'
        self.zip = f'PaddleOCR_Update_{VERSION}.zip'
        for name in (self.exe, self.zip):
            path = self.dist / name
            path.write_bytes(name.encode())
            (self.dist / (name + '.sha256.txt')).write_text(f'{verify_release.sha256(path)}  {name}\n')

    def publish(self, releases, event='push', moved=False, success=True):
        # The stub models an annotated tag. Never contact GitHub or inherit credentials.
        stub = r'''
gh() {
  case "$1 $2" in
    "api --paginate") echo "$RELEASES" ;;
    "api "*/git/ref/tags/*) echo '{"type":"tag","sha":"123"}' ;;
    "api "*/git/tags/123) echo '{"type":"commit","sha":"abc"}' ;;
    "release "*) echo "CALL $*" ;;
    *) return 9 ;;
  esac
}
'''
        result = subprocess.run(['bash', '-c', stub + self.script], cwd=self.dist, text=True,
                                env={'PATH': '/usr/bin:/bin', 'TAG': TAG, 'GITHUB_EVENT_NAME': event,
                                     'GH_REPO': 'example/test', 'BUILT_COMMIT': 'moved' if moved else 'abc',
                                     'RELEASES': json.dumps(releases)}, capture_output=True, timeout=10)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return [line[5:] for line in result.stdout.splitlines() if line.startswith('CALL ')]

    def test_tag_build_stages_all_four_assets_before_publishing(self):
        create, publish = self.publish([])
        self.assertTrue(create.startswith(f'release create {TAG} --verify-tag --draft --generate-notes'))
        for asset in (self.exe, self.zip):
            self.assertIn(asset, create.split())
            self.assertIn(asset + '.sha256.txt', create.split())
        self.assertEqual(publish, f'release edit {TAG} --draft=false')

    def test_source_only_release_keeps_notes_and_ready_releases_are_untouched(self):
        release = {'tag_name': TAG, 'body': 'Manual notes', 'assets': []}
        upload, = self.publish([release], 'release')
        self.assertTrue(upload.startswith(f'release upload {TAG} '))
        self.assertIn(self.zip, upload.split())
        self.assertNotIn('--clobber', upload)
        for state in ({'draft': True}, {'prerelease': True},
                      {'assets': [{'name': self.zip, 'state': 'uploaded'}]}):
            self.assertEqual(self.publish([{**release, **state}]), [])

    def test_moved_tag_deleted_release_conflicts_and_corruption_block_publication(self):
        self.assertEqual(self.publish([], moved=True, success=False), [])
        self.assertEqual(self.publish([], 'release', success=False), [])
        conflict = {'tag_name': TAG, 'assets': [{'name': self.exe, 'digest': 'sha256:incorrect'}]}
        self.assertEqual(self.publish([conflict], success=False), [])
        (self.dist / self.zip).write_bytes(b'changed')
        self.assertEqual(self.publish([], success=False), [])
