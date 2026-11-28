from pathlib import Path

import engine

S = Path(__file__).parent / 'samples'
RESUME = (S / 'sample_resume.txt').read_text()
BACK = (S / 'sample_job_backend.txt').read_text()
FRONT = (S / 'sample_job_frontend.txt').read_text()
JOBS = {'Backend': BACK, 'Frontend': FRONT}


def test_ranking_and_skill_groups():
    best, other = engine.match(RESUME, JOBS)
    assert best['title'] == 'Backend'
    assert {'Python', 'Django', 'MySQL', 'Git'} <= set(best['proven'])
    assert 'Docker' in best['listed']
    assert {'AWS', 'Linux'} <= set(best['missing'])


def test_optimizer_adds_no_new_skill():
    for job in JOBS.values():
        text, _, gap = engine.optimize(RESUME, job)
        assert engine.find_skills(text) == engine.find_skills(RESUME)
        assert RESUME in text
        assert not set(gap) & engine.find_skills(text)


def test_copied_job_text_gains_nothing():
    before = engine.match(RESUME, {'b': BACK})[0]
    after = engine.match(RESUME + '\n' + BACK, {'b': BACK})[0]
    assert after['copied_lines']
    assert after['coverage'] == before['coverage']


def test_strict_mode_ignores_skill_stuffing():
    stuffed = RESUME + '\nSkills: AWS, Linux, Unit Testing'
    a = engine.match(RESUME, {'b': BACK}, lam=0.0)[0]
    b = engine.match(stuffed, {'b': BACK}, lam=0.0)[0]
    assert a['coverage'] == b['coverage']


def test_known_limit_fabricated_sentence_raises_score():
    fake = RESUME + '\nDeveloped and maintained production features using AWS for a client project.'
    assert engine.match(fake, {'b': BACK})[0]['score'] > engine.match(RESUME, {'b': BACK})[0]['score']


def test_job_without_known_skills():
    r = engine.match(RESUME, {'chef': 'We need a chef who cooks pasta.'})[0]
    assert r['required'] == [] and 0 <= r['score'] <= 1


def test_docx_round_trip():
    _, summary, _ = engine.optimize(RESUME, BACK)
    first = engine.to_docx(summary, RESUME)
    assert summary in engine.read_file('a.docx', first)
    again = engine.to_docx('Extra line', '', original=first)
    assert engine.read_file('a.docx', again).strip().startswith('Extra line')
