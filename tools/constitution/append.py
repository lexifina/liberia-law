"""Appends Article 83(b) of the Constitution of the Republic of Liberia (1986), as amended by the national referendum
of 23 August 2011, to the liberia-law repository (append-only: new commits on top of main; nothing is rewritten).

    python -X utf8 tools/constitution/append.py --repo DIR [--pdf FILE] [--dry-run]
    python -X utf8 tools/constitution/append.py --repo DIR [--pdf FILE] --note-83b

The second form (a checked-out constitution/ is needed) checks that the official print still reads "All Except for
President and Vice President" in Article 83(b), writes the editorial note NOTE_83B to constitution/notes.json, adds
one line to constitution/README.md and commits that (Kind: documentation). The text of art-083.md is not changed.

DIR is a clone of lexifina/liberia-law whose HEAD is origin/main (a blob-less clone with no checkout is enough).

1. Reads the National Elections Commission's publication of the Constitution and the New Elections Law (codified by
   the Department of Codification, Ministry of Justice; published by the Commission, 2016), from --pdf or from its
   Internet Archive capture (SOURCE), and checks its sha256 (SHA256).
2. Reads the PDF's text with the standard library only (zlib-inflated content streams, literal strings), finds
   Article 83(b) and the footnote that dates the change ("National Referendum, 23 August 2011, amended Article
   83(b)"), and checks that the printed wording equals AMENDED_83B below after whitespace is collapsed.
3. Replaces paragraph b) of constitution/art-083.md, which must still hold the 1986 wording (ORIGINAL_83B), and
   commits it on HEAD: author the referendum, dated noon Africa/Monrovia (UTC+0) on 2011-08-23; committer Lexifina,
   dated now (never earlier than HEAD's committer date). If the file already holds AMENDED_83B it stops.
4. Commits constitution/README.md (header, the Art. 83 row and an Amendments note) and this file, by Lexifina.

Commits are made with git plumbing and a temporary index (hash-object, read-tree, update-index, write-tree
--missing-ok, commit-tree), so the work tree and the clone's index are not touched. It prints the new head and pushes
nothing: after checking that origin/main is still the head it built on, push with
`git push origin <sha>:refs/heads/main`.

Not applied, because they were not ratified: Propositions 1 to 3 of 23 August 2011 (Arts. 52(c), 72(b), 83(a)) and
all eight propositions of the referendum of 8 December 2020 (Arts. 28, 45, 47, 48, 49, 50, 83(a), 83(c)).
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
import zlib
from pathlib import Path

ORIGINAL_URL = 'http://www.necliberia.org/doc_download/Final%20Amended%20Elections%20Law.pdf'
SOURCE = 'https://web.archive.org/web/20170713005259id_/' + ORIGINAL_URL
SHA256 = '934935fbdeb98c72dbeb61c0307ab683d150916896906e6b1385a30f67478917'
RETRIEVED = '2026-12-10'
IN_FORCE = '2011-08-23'
AUTHOR = ('Referendum of 23 August 2011', 'referendum-2011@nec.gov.lr.invalid')
COMMITTER = ('Lexifina', 'liberia-law@lexifina.com')
FILE = 'constitution/art-083.md'
README = 'constitution/README.md'
TOOL = 'tools/constitution/append.py'

ORIGINAL_83B = (
    'All elections of public officers shall be determined by an absolute majority of the votes cast. If no candidate '
    'obtains an absolute majority in the first ballot, a second ballot shall be conducted on the second Tuesday '
    'following. The two candidates who received the greatest numbers of votes on the first ballot shall be '
    'designated to participate in the run off election.')
AMENDED_83B = (
    'All Except for President and Vice President, all elections of public officers shall be determined by a simple '
    'majority of the valid votes cast in any election. Election of President and Vice President shall be by absolute '
    'majority of the valid votes cast. If no Presidential ticket obtains an absolute majority in the first ballot, a '
    'second ballot shall be conducted on the second Tuesday following expiry of the time provided in Article 83(c). '
    'The two presidential tickets that received the greatest number of valid votes on the first ballot shall be '
    'designated to participate in the run-off election and the ticket with a majority of the valid votes cast shall '
    'be the declared winner.')
FOOTNOTE = 'National Referendum, 23 August 2011, amended Article 83(b) which previously read'

MESSAGE = f"""Referendum of 23 August 2011: Art. 83(b) as amended, in force {IN_FORCE}

Constitution of the Republic of Liberia (1986), Article 83(b) as amended by the national referendum of
23 August 2011 (Proposition 4 of Joint Resolution 001 (2010), adopted by both Houses of the Legislature on
17 August 2010 and approved by the President on 10 September 2010): except for President and Vice
President, public officers are elected by a simple majority of the valid votes cast; the President and
Vice President still need an absolute majority, with a run-off between the two leading tickets.

The National Elections Commission first announced all four propositions as not ratified, counting the
invalid ballots (Proposition 4: 364,901 yes, 174,469 no, 76,333 invalid). In September 2011 the Supreme
Court ordered the invalid ballots set aside, which gave Proposition 4 two thirds of the valid votes.
Propositions 1 to 3 (Arts. 52(c), 72(b), 83(a)) failed and are not applied. The referendum of
8 December 2020 changed nothing: none of its eight propositions reached two thirds.

The text is Article 83(b) as printed in the Constitution codified by the Department of Codification,
Ministry of Justice, and published by the National Elections Commission with the New Elections Law
(2016), whose footnote dates the change: "National Referendum, 23 August 2011, amended Article 83(b)".
The wording is kept as printed, including its opening "All Except".

Law: Constitution of the Republic of Liberia (1986)
Kind: constitution
Act: Const.
In-force: {IN_FORCE}
In-force-basis: referendum of 23 August 2011 (the date the codified text gives)
Provisions: 1
Source: {SOURCE}
Source-original: {ORIGINAL_URL}
"""

DOCS_MESSAGE = """constitution/README.md and tools/constitution/append.py: Art. 83(b) as amended by the referendum of 23 August 2011, its source and how it is rebuilt
"""

ADDENDUM = f"""
## Amendments

Art. 83(b) is the text as amended by the national referendum of 23 August 2011 (Proposition 4, the only one of the
four propositions ratified), in force {IN_FORCE}. Every other file is the 1986 text.

- Source: the Constitution as codified by the Department of Codification, Ministry of Justice, and published by the
  National Elections Commission with the New Elections Law (2016), <{ORIGINAL_URL}>, read on {RETRIEVED} from the
  Internet Archive capture <{SOURCE}>.
- sha256 of that PDF: `{SHA256}` (926,757 bytes).
- The printed paragraph opens "All Except for President and Vice President, ..."; it is kept as printed.
- Not applied, because not ratified: Propositions 1 to 3 of 2011 (Arts. 52(c), 72(b), 83(a)) and all eight
  propositions of the referendum of 8 December 2020.
- Rebuilt by `tools/constitution/append.py`.
"""


def ws(s: str) -> str:
    return re.sub(r'\s+', ' ', s).strip()


def fetch(url: str) -> bytes:
    urls = [url] + ([url.replace('https://web.archive.org/', 'http://web.archive.org/', 1)]
                    if url.startswith('https://web.archive.org/') else [])
    err = None
    for u in urls:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (compatible; liberia-law)'})
            with urllib.request.urlopen(req, timeout=180) as r:
                return r.read()
        except OSError as e:
            err = e
    raise SystemExit(f'cannot fetch {url}: {err}')


def pdf_text(data: bytes) -> str:
    """The literal strings of every text-showing content stream, in file order, whitespace collapsed."""
    out = []
    for m in re.finditer(rb'stream\r?\n', data):
        start, end = m.end(), data.find(b'endstream', m.end())
        try:
            z = zlib.decompress(data[start:end])
        except zlib.error:
            continue
        if b'Tj' not in z and b'TJ' not in z:
            continue
        s = b''.join(re.findall(rb'\(((?:[^()\\]|\\.)*)\)', z))
        out.append(re.sub(rb'\\([()\\])', rb'\1', s).decode('cp1252', 'replace'))
    return ws(' '.join(out))


def git(repo: Path, *args: str, data: bytes | None = None, env: dict | None = None) -> str:
    r = subprocess.run(['git', *args], cwd=repo, input=data, capture_output=True, env={**os.environ, **(env or {})})
    if r.returncode:
        raise SystemExit(f'git {" ".join(args)}: {r.stderr.decode(errors="replace").strip()}')
    return r.stdout.decode('utf-8').strip()


def commit(repo: Path, parent: str, files: dict[str, bytes], message: str, author: tuple[str, str],
           author_date: str, committer_date: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        env = {'GIT_INDEX_FILE': str(Path(tmp) / 'index')}
        git(repo, 'read-tree', parent, env=env)
        for path, body in files.items():
            blob = git(repo, 'hash-object', '-w', '--stdin', data=body)
            git(repo, 'update-index', '--add', '--cacheinfo', f'100644,{blob},{path}', env=env)
        tree = git(repo, 'write-tree', '--missing-ok', env=env)
    env = {'GIT_AUTHOR_NAME': author[0], 'GIT_AUTHOR_EMAIL': author[1], 'GIT_AUTHOR_DATE': author_date,
           'GIT_COMMITTER_NAME': COMMITTER[0], 'GIT_COMMITTER_EMAIL': COMMITTER[1],
           'GIT_COMMITTER_DATE': committer_date}
    return git(repo, '-c', f'user.name={COMMITTER[0]}', '-c', f'user.email={COMMITTER[1]}',
               'commit-tree', tree, '-p', parent, '-F', '-', data=message.encode('utf-8'), env=env)


NOTE_83B = {'status': [], 'notes': [{
    'provision': 'Article 83(b)',
    'note': ('The official print (Constitution codified by the Department of Codification, Ministry of Justice, '
             'published by the National Elections Commission with the New Elections Law, 2014 and 2016 editions) '
             'reads "All Except for President and Vice President, all elections of public officers ...". The '
             'leading "All" is left over from the wording before the referendum of 23 August 2011 ("All elections '
             'of public officers shall be determined by an absolute majority ...", quoted in the same print\'s '
             'footnote). It is kept here as printed: no official text without it was found.'),
    'source': ORIGINAL_URL}]}
README_83B = 'Editorial note on the wording of Article 83(b) as officially printed: [notes.json](notes.json).'


def note_83b(repo: Path, data: bytes) -> None:
    text = ws(pdf_text(data))
    for s in ('All Except for President and Vice President, all elections of public officers',
              'National Referendum, 23 August 2011, amended Article 83(b)'):
        if s not in text:
            sys.exit('not in the official print: ' + s)
    if 'All Except for President' not in (repo / 'constitution' / 'art-083.md').read_text(encoding='utf-8'):
        sys.exit('art-083.md no longer holds the printed wording')
    import json
    (repo / 'constitution' / 'notes.json').write_bytes(
        (json.dumps(NOTE_83B, ensure_ascii=False, indent=1) + '\n').encode('utf-8'))
    readme = repo / 'constitution' / 'README.md'
    body = readme.read_bytes().decode('utf-8').replace('\r\n', '\n')
    if README_83B not in body:
        readme.write_bytes((body.rstrip('\n') + '\n\n' + README_83B + '\n').encode('utf-8'))
    git(repo, 'add', '--sparse', 'constitution/notes.json', 'constitution/README.md', 'tools/constitution/append.py')
    now = '@%d +0000' % max(int(time.time()), int(git(repo, 'log', '-1', '--format=%ct')) + 1)
    env = dict(os.environ, GIT_AUTHOR_NAME='Lexifina', GIT_AUTHOR_EMAIL='liberia-law@lexifina.com',
               GIT_AUTHOR_DATE=now, GIT_COMMITTER_DATE=now)
    msg = ('constitution/notes.json: Article 83(b) as officially printed ("All Except ...")\n\n'
           'Correction review of art-083.md: the official codified print reads "All Except for President and Vice\n'
           'President, all elections ..."; the leading "All" is left over from the pre-2011 wording. No official\n'
           'text without it was found, so the article keeps the printed wording and the point is recorded in\n'
           'constitution/notes.json.\n\n'
           'In-force: 2011-08-23\nSource: ' + ORIGINAL_URL + '\nSource-capture: ' + SOURCE + '\nKind: documentation\n')
    git(repo, '-c', 'user.name=Lexifina', '-c', 'user.email=liberia-law@lexifina.com', 'commit', '-q', '-m', msg,
        env=env)
    print(git(repo, 'rev-parse', 'HEAD'))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--pdf', type=Path, help='a local copy of the source PDF (else it is downloaded)')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--note-83b', action='store_true')
    a = ap.parse_args()
    repo = a.repo.resolve()

    data = a.pdf.read_bytes() if a.pdf else fetch(SOURCE)
    digest = hashlib.sha256(data).hexdigest()
    if a.note_83b:
        if digest != SHA256:
            sys.exit('sha256 ' + digest)
        return note_83b(repo, data)
    if digest != SHA256:
        raise SystemExit(f'source sha256 {digest} != {SHA256}')
    text = pdf_text(data)
    m = re.search(r'\(b\) (All Except for President.*?declared winner\.)', text)
    if not m or ws(m.group(1)) != ws(AMENDED_83B):
        raise SystemExit('Article 83(b) in the source differs from AMENDED_83B')
    if FOOTNOTE not in text:
        raise SystemExit('the footnote dating the amendment is missing from the source')

    head = git(repo, 'rev-parse', 'HEAD')
    old = git(repo, 'show', f'{head}:{FILE}') + '\n'
    lines = old.split('\n')
    idx = [i for i, l in enumerate(lines) if l.startswith('b) ')]
    if len(idx) != 1:
        raise SystemExit(f'{FILE}: expected one paragraph b)')
    held = ws(lines[idx[0]][3:])
    if held == ws(AMENDED_83B):
        print('already applied: main holds Art. 83(b) as amended')
        return
    if held != ws(ORIGINAL_83B):
        raise SystemExit(f'{FILE}: paragraph b) is neither the 1986 nor the 2011 wording')
    lines[idx[0]] = 'b) ' + AMENDED_83B
    new = '\n'.join(lines).rstrip('\n') + '\n'

    readme = git(repo, 'show', f'{head}:{README}') + '\n'
    for before, after in (('1 versions, from 1986-01-06 (latest in force: 1986-01-06)',
                           f'2 versions, from 1986-01-06 (latest in force: {IN_FORCE})'),
                          ('| Art. 83 | [art-083.md](art-083.md) | 0 |  |',
                           f'| Art. 83 | [art-083.md](art-083.md) | 1 | {IN_FORCE} |')):
        if readme.count(before) != 1:
            raise SystemExit(f'{README}: expected one {before!r}')
        readme = readme.replace(before, after)
    readme = readme.rstrip('\n') + '\n' + ADDENDUM
    tool = Path(__file__).read_bytes().replace(b'\r\n', b'\n')

    parent_ct = int(git(repo, 'log', '-1', '--format=%ct', head))
    now = max(int(time.time()), parent_ct)
    if a.dry_run:
        print(f'dry run: would change {FILE}, {README}, {TOOL} on {head}')
        return
    c1 = commit(repo, head, {FILE: new.encode('utf-8')}, MESSAGE, AUTHOR,
                f'{IN_FORCE}T12:00:00+00:00', f'{now} +0000')
    c2 = commit(repo, c1, {README: readme.encode('utf-8'), TOOL: tool}, DOCS_MESSAGE, COMMITTER,
                f'{now} +0000', f'{now} +0000')
    print(f'{c1} {FILE}\n{c2} {README}, {TOOL}\nhead {c2} (parent {head})')


if __name__ == '__main__':
    sys.exit(main())
