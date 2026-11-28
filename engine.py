"""Matching and optimization logic, following the method in the paper.

One difference: the paper weights terms using a fixed corpus of 70 documents.
This app has no corpus, so all skills get equal weight and TF-IDF is fitted on
the documents you provide. Scores therefore differ from the paper's numbers.
"""
import html
import io
import re
import zipfile

from sklearn.feature_extraction.text import TfidfVectorizer

from skills import PAT

VERB = re.compile(
    r'\b(develop|design|implement|buil[dt]|creat|maintain|work(ed|ing)|led|lead|wrote|writ(e|ing)|'
    r'test(ed|ing)|manag(ed|ing)|deploy|integrat|optimi[sz]|support(ed|ing)|migrat|automat|configur|'
    r'particip|responsib|analy[sz](ed|ing)|improv|perform|us(ed|ing)|refactor|introduc|prepar)', re.I)
BULLET = re.compile(r'^\s*([•●▪◦*\-–]|\d+[.)])\s+')


def read_file(name, data):
    """Return plain text from a .docx, .pdf or .txt file given as bytes."""
    ext = name.lower().rsplit('.', 1)[-1]
    if ext == 'docx':
        xml = zipfile.ZipFile(io.BytesIO(data)).read('word/document.xml').decode('utf-8')
        xml = xml.replace('</w:p>', '\n').replace('<w:br/>', '\n').replace('<w:tab/>', ' ')
        return html.unescape(re.sub(r'<[^>]+>', '', xml))
    if ext == 'pdf':
        from pypdf import PdfReader
        pages = PdfReader(io.BytesIO(data)).pages
        return join_wrapped('\n'.join(p.extract_text() or '' for p in pages))
    if ext == 'txt':
        return data.decode('utf-8-sig', errors='replace')
    raise ValueError('Please use a .docx, .pdf or .txt file.')


def join_wrapped(text):
    """PDF text breaks sentences across lines; rejoin lines that continue a sentence."""
    out = []
    for line in (l.strip() for l in text.split('\n')):
        if not line:
            continue
        if out and line[0].islower() and not out[-1].endswith(('.', ':', ';')) and not BULLET.match(line):
            out[-1] += ' ' + line
        else:
            out.append(line)
    return '\n'.join(out)


def tokens(text):
    return re.findall(r'[a-z][a-z0-9+#]*(?:\.[a-z0-9]+)*|\.net', text.lower())


def find_skills(text):
    return {name for name, pattern in PAT.items() if pattern.search(text)}


def is_evidence(line):
    n = len(line.split())
    if n < 5 or sum(line.count(c) for c in ',;|') / n > 0.35:  # list-like
        return False
    for pattern in PAT.values():  # skill names such as 'unit testing' are not verbs
        line = pattern.sub(' ', line)
    return bool(VERB.search(line))


def evidence_lines(text):
    return [l.strip() for l in text.split('\n') if l.strip() and is_evidence(l.strip())]


def _grams(text, n=8):
    words = tokens(text)
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def copy_guard(resume, job):
    """Split resume lines into (kept text, lines copied from the job description)."""
    job_grams = _grams(job)
    kept, removed = [], []
    for line in resume.split('\n'):
        g = _grams(line)
        if g and len(g & job_grams) / len(g) >= 0.5:
            removed.append(line.strip())
        else:
            kept.append(line)
    return '\n'.join(kept), removed


def similarity(vectorizer, a, b):
    m = vectorizer.transform([a, b])
    return float((m[0] @ m[1].T).toarray()[0, 0])


def match(resume, jobs, alpha=0.5, lam=0.4):
    """Score one resume against {title: description}. Best match first."""
    vectorizer = TfidfVectorizer(tokenizer=tokens, token_pattern=None, sublinear_tf=True,
                                 stop_words='english').fit([resume, *jobs.values()])
    results = []
    for title, job in jobs.items():
        clean, removed = copy_guard(resume, job)
        lines = evidence_lines(clean)
        required = find_skills(job)
        proven = required & find_skills('\n'.join(lines))
        listed = (required & find_skills(clean)) - proven
        missing = required - proven - listed
        coverage = (len(proven) + lam * len(listed)) / len(required) if required else 0.0
        text_sim = similarity(vectorizer, '\n'.join(lines), job)
        # With no recognised skills there is nothing to cover, so use text similarity alone.
        score = alpha * coverage + (1 - alpha) * text_sim if required else text_sim
        proof = {k: next(l for l in lines if PAT[k].search(l)) for k in proven}
        results.append(dict(title=title, score=score, coverage=coverage, text_similarity=text_sim,
                            required=sorted(required), proven=sorted(proven), listed=sorted(listed),
                            missing=sorted(missing), proof=proof, copied_lines=removed))
    return sorted(results, key=lambda r: -r['score'])


def optimize(resume, job):
    """EGRO: add a summary of job skills the resume already has. Never adds new skills."""
    have, wanted = find_skills(resume), find_skills(job)
    proven = find_skills('\n'.join(evidence_lines(resume)))
    supported = sorted(have & wanted, key=lambda k: (k not in proven, k))
    summary = 'Relevant skills: ' + ', '.join(supported) if supported else ''
    text = summary + '\n' + resume if summary else resume
    return text, summary, sorted(wanted - have)


def to_docx(summary, resume_text, original=None):
    """Optimized .docx. If the original .docx bytes are given, its formatting is kept."""
    from docx import Document
    if original:
        doc = Document(io.BytesIO(original))
        if summary:
            if doc.paragraphs:
                doc.paragraphs[0].insert_paragraph_before(summary)
            else:
                doc.add_paragraph(summary)
    else:
        doc = Document()
        for line in ([summary] if summary else []) + resume_text.split('\n'):
            doc.add_paragraph(re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', line))
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
