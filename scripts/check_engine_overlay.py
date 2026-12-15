#!/usr/bin/env python3
"""Check the product HTML with the pinned engine's original embedding oracle."""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile
from build_oneowner import overlay, verified_engine, sha
from refresh_product_overlay import refresh


def check(engine):
    engine = verified_engine(engine)
    spec = importlib.util.spec_from_file_location('pinned_ai_assets', engine/'tools/build_ai_assets.py')
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    original = (engine/'index.html').read_text()
    report = {'upstream_commit': __import__('build_oneowner').LOCK['commit'],
              'oracle_sha256': sha((engine/'tools/build_ai_assets.py').read_bytes()), 'checks': {}}
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root/'browser').mkdir()
        for name in ('ai-helper.js', 'ai-model-loader.js', 'ai-provider.js', 'ai-helper-ui.js'):
            (root/'browser'/name).write_bytes((engine/'browser'/name).read_bytes())
        page = root/'index.html'
        page.write_text(original)
        native.embed(root=root, check=True)
        report['checks']['original_embedding_current'] = True
        adapted = overlay(original)
        page.write_text(adapted)
        native.embed(root=root, check=True)
        report['checks']['product_embedding_current'] = True
        native.embed(root=root)
        assert page.read_text() == adapted, 'Native re-embedding changed product bytes'
        report['checks']['native_reembedding_idempotent'] = True
        assert refresh(adapted) == adapted, 'Product refresh changed native/product bytes'
        report['checks']['product_refresh_preserves_native_tail'] = True
        helper = root/'browser/ai-helper.js'
        helper.write_text(helper.read_text()+'\n// stale-helper mutation probe\n')
        try:
            native.embed(root=root, check=True)
        except ValueError as error:
            assert 'stale' in str(error).lower(), str(error)
            report['checks']['changed_helper_rejected'] = True
        else:
            raise AssertionError('Native embedding oracle accepted a changed helper')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        result = check(args.engine)
    except Exception as error:
        result = {'passed': False, 'error': str(error)}
    else:
        result['passed'] = True
    raw = json.dumps(result, indent=2)+'\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(raw)
    print(raw, end='')
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
