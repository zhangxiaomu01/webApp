"""Check a clean extraction using installed Chrome and Playwright. Run from any folder."""
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

base = Path(__file__).resolve().parents[1]
package = base / 'releases/Grey-Manor-Story-v2.zip'
with zipfile.ZipFile(base / 'releases/Grey-Manor-Story-v1.zip') as old:
    files = old.namelist() + ['src/battle-view.css', 'src/battle-view.js']
if '--build' in sys.argv:
    with zipfile.ZipFile(package, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in files:
            archive.write(base / name, name)
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def run(label, root, *args):
    print('Running', label, flush=True)
    result = subprocess.run(['node', *args], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = result.stdout.decode('utf-8', errors='replace').replace(str(root), '<test-root>')
    print(output.strip()[-3000 if result.returncode else -1200:], '\n',
          'FAIL' if result.returncode else 'PASS', label, flush=True)
    return label if result.returncode else None


with tempfile.TemporaryDirectory(prefix='Grey-Manor-') as tmp:
    target = Path(tmp) / 'offline'
    with zipfile.ZipFile(package) as archive:
        assert archive.namelist() == files and archive.testzip() is None
        archive.extractall(target)
    for name in files:
        assert (target / name).read_bytes() == (base / name).read_bytes(), name
    digest = hashlib.sha256(package.read_bytes()).hexdigest()
    print('Identical files', len(files), 'SHA256', digest)
    # Only add the test runner and empty screenshot folder. No fallback art or source.
    (target / 'docs/qa').mkdir()
    jobs = [('offline v1 upgrade', target, base / 'scripts/check-upgrade.cjs'),
            ('offline inventory, saves, settings and battle', target, base / 'scripts/check-story.cjs', target)]
    test_dir = base / 'tests/e2e'
    for script in [*sorted(test_dir.glob('campaign*.cjs')), test_dir / 'crossing.cjs']:
        assert 'offline:true' in script.read_text(encoding='utf8').replace(' ', '')
        dest = target / 'tests/e2e' / script.name
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(script, dest)
        jobs.append(('offline ' + script.name, target, dest))
    # Old entries are not shipped in the story zip. Keep past QA captures intact.
    legacy = Path(tmp) / 'legacy'
    for directory in ['tests', 'src', 'docs/design', 'assets']:
        shutil.copytree(base / directory, legacy / directory)
    (legacy / 'docs/qa').mkdir()
    for html in base.glob('*.html'):
        shutil.copyfile(html, legacy / html.name)
    jobs.append(('unit', legacy, '--test', *sorted((legacy / 'tests/unit').glob('*.test.cjs'))))
    for script in sorted((legacy / 'tests/e2e').glob('*.cjs')):
        if not (target / 'tests/e2e' / script.name).exists():
            jobs.append((script.name, legacy, script))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [pool.submit(run, *job) for job in jobs]
        failed = list(filter(None, (r.result() for r in results)))
    # Recheck after long-running tests so a modified tree cannot get the old verdict.
    for name in files:
        assert (target / name).read_bytes() == (base / name).read_bytes(), name
    assert hashlib.sha256(package.read_bytes()).hexdigest() == digest
if failed:
    sys.exit('Failures: ' + ', '.join(failed))
print('ALL PASS')
