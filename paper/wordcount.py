"""Count words per APA level-1 section in the built DOCX (prose vs captions/notes)."""
import docx, os, sys
d = docx.Document(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "CSCI450_Final_Research_Paper.docx"))
txt = [(p.style.name, p.text) for p in d.paragraphs]
i = [k for k, (s, t) in enumerate(txt) if t == 'Introduction'][0]
j = [k for k, (s, t) in enumerate(txt) if t == 'References'][0]
secs, cap, cur = {}, 0, None
for s, t in txt[i:j]:
    if s == 'Heading 1':
        cur = t; secs[cur] = 0
    elif t.startswith(('Figure ', 'Table ', 'Note. ')) and len(t.split()) < 3 or t.startswith('Note. '):
        cap += len(t.split())
    elif cur:
        secs[cur] += len(t.split())
prose = sum(secs.values())
a = [k for k, (s, t) in enumerate(txt) if t == 'Abstract'][0]
print(secs); print('prose', prose, '| captions/notes', cap, '| prose+captions', prose + cap, '| abstract', len(txt[a + 1][1].split()))
print('references:', len([1 for s, t in txt[j + 1:] if t.strip()]))
