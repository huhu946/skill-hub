#!/usr/bin/env python3
"""Submit a local ComfyUI API workflow and save the rendered media."""
import argparse
import json
from pathlib import Path
import time
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError


def request_json(base, route, payload=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    request = Request(base + route, data=data, headers={'Content-Type': 'application/json'})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def collect_media(history, base, destination):
    saved = []
    for node_id, output in history.get('outputs', {}).items():
        for key in ('videos', 'gifs', 'images', 'audio'):
            for item in output.get(key, []):
                if not isinstance(item, dict) or 'filename' not in item:
                    continue
                name = Path(item['filename']).name
                if Path(name).suffix.lower() not in {'.mp4', '.webm', '.mov', '.mkv', '.gif', '.png', '.jpg', '.jpeg', '.wav', '.mp3', '.flac', '.ogg'}:
                    continue
                query = urlencode({k: item.get(k, '') for k in ('filename', 'subfolder', 'type')})
                target = destination / f'{node_id}_{name}'
                partial = target.with_suffix(target.suffix + '.part')
                with urlopen(base + '/view?' + query, timeout=120) as response, partial.open('wb') as stream:
                    while chunk := response.read(1024 * 1024):
                        stream.write(chunk)
                partial.replace(target)
                saved.append(str(target))
    return saved


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--workflow', type=Path, help='API-format ComfyUI workflow, with local input assets already placed')
    source.add_argument('--resume', help='Existing prompt ID; do not submit again')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--server', default='http://127.0.0.1:8188')
    parser.add_argument('--timeout', type=int, default=7200, help='Wait seconds before returning the ID for later resume')
    args = parser.parse_args()
    base = args.server.rstrip('/')
    parsed = urlsplit(base)
    if parsed.scheme != 'http' or parsed.hostname not in {'127.0.0.1', 'localhost', '::1'} or parsed.path or parsed.query or parsed.fragment or parsed.username:
        parser.error('Use an HTTP loopback address for a local ComfyUI instance')
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        if args.workflow:
            workflow = json.loads(args.workflow.read_text(encoding='utf-8-sig'))
            if not isinstance(workflow, dict) or not workflow or not all(isinstance(node, dict) and 'class_type' in node for node in workflow.values()):
                parser.error('Export workflow in ComfyUI API format, without UI nodes/links')
            result = request_json(base, '/prompt', {'prompt': workflow})
            prompt_id = result['prompt_id']
        else:
            prompt_id = args.resume
        print(f'prompt_id={prompt_id}', flush=True)
        (args.out / 'prompt-id.txt').write_text(prompt_id + '\n', encoding='utf-8')
        deadline = time.monotonic() + args.timeout
        while time.monotonic() < deadline:
            jobs = request_json(base, '/history/' + prompt_id)
            if prompt_id not in jobs:
                time.sleep(5)
                continue
            job = jobs[prompt_id]
            (args.out / 'history.json').write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding='utf-8')
            if job.get('status', {}).get('status_str') != 'success':
                raise RuntimeError(f'ComfyUI job ended without success; see {args.out / "history.json"}')
            files = collect_media(job, base, args.out)
            if not files:
                raise RuntimeError('Successful job has no supported saved media; check Save Video node')
            print(json.dumps(files, ensure_ascii=False, indent=2))
            return
        raise TimeoutError(f'Job may still be running. Resume with --resume {prompt_id}')
    except HTTPError as error:
        raise SystemExit(f'ComfyUI HTTP {error.code}: {error.read().decode("utf-8", errors="replace")}')
    except (OSError, RuntimeError, KeyError, ValueError) as error:
        raise SystemExit(str(error))


if __name__ == '__main__':
    main()
