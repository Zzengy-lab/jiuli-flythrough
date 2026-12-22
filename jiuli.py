"""Build, inspect and film the Jiuli scene from a clean checkout."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
MOVIE = ROOT / 'movie'
BLEND = ROOT / 'Jiuli_South.blend'
TOOLS = ('proxy.py', 'run2k.py', 'titles.py', 'timeline.py', 'title_times.json',
         'MaShanZheng-Regular.ttf', 'OFL.txt', 'encode.py', 'qc2k.py')


def run(*args, cwd=ROOT, blender=False):
    env = dict(os.environ, PYTHONUTF8='1', WIDTH='2560', LIVE='draft')
    env.pop('PYTHONOPTIMIZE', None)
    if blender:
        env.pop('PYTHONPATH', None)
    print('>', *args, flush=True)
    subprocess.run(args, cwd=cwd, env=env, check=True)


def py(script, *args, cwd=ROOT):
    run(sys.executable, '-X', 'utf8', script, *args, cwd=cwd)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('task', choices=['model', 'build', 'check', 'preview', 'film', 'qc'])
    p.add_argument('--blender', default=os.getenv('BLENDER', 'blender'))
    p.add_argument('--repeat', action='store_true', help='verify deterministic mesh rebuild')
    p.add_argument('--replace', action='store_true', help='allow rebuilding an existing blend')
    p.add_argument('--frames', type=int, nargs='+', default=[40, 296, 1743, 2090, 2239, 2612, 3077, 3490])
    args = p.parse_args()
    if args.task == 'build' and BLEND.exists() and not args.replace:
        p.error('Save any edits elsewhere first. Pass --replace to rebuild Jiuli_South.blend.')
    if args.task in ('build', 'check') and not shutil.which(args.blender):
        p.error('Provide --blender with the path to Blender 5.3.')
    if args.task in ('model', 'build'):
        py('survey.py')
        if args.repeat:
            py('repeat_test.py')
        py('road_proof.py')
    if args.task in ('build', 'check'):
        cli = [args.blender, '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1']
        if args.task == 'build':
            run(*cli, '-P', 'build.py', blender=True)
        run(*cli, BLEND, '-P', 'audit_round2.py', '-P', 'flight_check.py', '-P', 'export.py', blender=True)
    if args.task in ('preview', 'film', 'qc'):
        if not (MOVIE / 'version.json').exists():
            p.error('Run build first.')
        if args.task != 'preview' and not all(shutil.which(x) for x in ['ffmpeg', 'ffprobe']):
            p.error('Install FFmpeg with ffprobe and libx264 on PATH.')
        for file in TOOLS:
            shutil.copy2(ROOT / file, MOVIE / file)
        if args.task != 'qc':
            py('titles.py', cwd=MOVIE)
        if args.task == 'preview':
            if not all(1 <= n <= 3571 for n in args.frames):
                p.error('Frame range is 1 to 3571.')
            py('proxy.py', *map(str, args.frames), cwd=MOVIE)
        else:
            if args.task == 'film':
                py('run2k.py', cwd=MOVIE)
                py('encode.py', cwd=MOVIE)
            py('qc2k.py', cwd=MOVIE)


if __name__ == '__main__':
    main()
