"""Recreate constitution/notes.json: the amendment notes for the Constitution of the Republic of Ghana (Amendment)
Act, 1996 (Act 527).

    python -X utf8 tools/constitution/append.py <ghana-constitution.txt>

<ghana-constitution.txt> is the text layer of SOURCE (the Office of the Special Prosecutor's copy of "The
Constitution of the Republic of Ghana, 1992 (as Amended to 1996)", an integrated edition by Oceana that brackets
each passage Act 527 changed and links it to an endnote), written with any PDF text extractor. The script reads the
eleven endnotes ("N As amended by Section ..., The Constitution of the Republic of Ghana (Amendment) Act, 1996."),
checks that each marker "N[" stands in the article given in PLACES, and writes notes.json with one note per
endnote, quoting it, plus the edition's own note on how amendments are marked. It prints "N/N". Standard library
only; README.md is not touched (this folder has none). Commit with Kind: documentation.
"""
import json
import re
import sys
from pathlib import Path

SOURCE = 'https://osp.gov.gh/media/Resources/Ghana_Constitution.pdf'
SHA256 = 'cd5a532022fa7b24b39db20096fcc6caad66b22c3e2a90e81fed46b2cd19f9b1'
PLACES = {1: 'Article 8', 2: 'Article 9(5)', 3: 'Article 112(5)', 4: 'Article 114', 5: 'Article 166(1) ("eighteen")',
          6: 'Article 166(1)(a)(ix)-(xi)', 7: 'Article 166(3)', 8: 'Article 199(4)', 9: 'Article 201(a)',
          10: 'Article 206(a)', 11: 'Article 211(a)'}
ARTICLE = {1: 8, 2: 9, 3: 112, 4: 114, 5: 166, 6: 166, 7: 166, 8: 199, 9: 201, 10: 206, 11: 211}


def flat(s):
    return re.sub(r'\s+', ' ', s).strip()


def main():
    t = Path(sys.argv[1]).read_text(encoding='utf-8').replace('\r\n', '\n')
    cut = t.index('* This document has been amended')
    body, tail = t[:cut], t[cut:]
    head = flat(tail[:tail.index('\n1 As amended')])
    notes = {int(m.group(1)): flat(m.group(2)) for m in
             re.finditer(r'(?m)^(\d{1,2}) +(As amended by .*?\n?.*?1996\.)', tail)}
    ok = 0
    for n, art in ARTICLE.items():
        m = re.search(r'(?<!\d)%d ?\[' % n, body)
        # the marker stands in the article: the last article heading before it, or the heading it opens
        heads = [int(h) for h in re.findall(r'(?m)^\s*(\d{1,3})\.\s+[A-Z\u201c"][A-Z\u201c" ,\'\-.]{3,}',
                                            body[:m.end() + 12])] if m else []
        ok += bool(m) and n in notes and bool(heads) and heads[-1] in (art, art - 1)
    print('%d/%d endnotes placed' % (ok, len(ARTICLE)))
    if ok != len(ARTICLE):
        sys.exit(1)
    data = {'status': [], 'notes': [{'provision': PLACES[n], 'note': notes[n] + ' (endnote %d of the integrated '
                                     'edition)' % n, 'source': SOURCE} for n in sorted(PLACES)]}
    data['notes'].append({'provision': 'Constitution (edition note)', 'note': head, 'source': SOURCE})
    out = Path(__file__).resolve().parents[2] / 'constitution' / 'notes.json'
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
