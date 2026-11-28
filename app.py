import streamlit as st

import auth
import engine

st.set_page_config(page_title='Resume Optimizer and Job Matcher', layout='wide')

if 'authenticated_user' not in st.session_state:
    st.session_state.authenticated_user = None

auth.init_db()

if st.session_state.authenticated_user is None:
    st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(145deg, #10191f 0%, #17252a 55%, #101b20 100%);
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px;
        background: #19272d;
        box-shadow: 0 16px 42px rgba(0, 0, 0, 0.28);
        border-color: #344951 !important;
    }
    [data-testid="stMainBlockContainer"],
    [data-testid="stMarkdownContainer"] h1,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stWidgetLabel"] p {
        color: #f3f7f8 !important;
    }
    [data-testid="stTextInput"] input {
        color: #f8fbfc !important;
        background-color: #202f36 !important;
        border: 1px solid #53666e !important;
    }
    [data-testid="stTextInput"] input::placeholder {
        color: #b7c5ca !important;
        opacity: 1;
    }
    button[role="tab"] {
        color: #c7d3d7 !important;
    }
    button[role="tab"][aria-selected="true"] {
        color: #72e0c8 !important;
    }
    button[kind="primary"] {
        color: #071915 !important;
        background-color: #72e0c8 !important;
        border: 1px solid #72e0c8 !important;
    }
    button[kind="primary"] p {
        color: #071915 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    _, login_column, _ = st.columns([1, 1.3, 1])
    with login_column:
        with st.container(border=True):
            st.title('Welcome')
            st.caption('Sign in to use the AI Resume Optimizer and Job Matcher.')

            login_tab, signup_tab = st.tabs(['Login', 'Create account'])

            with login_tab:
                identifier = st.text_input('Email or mobile number', key='login_identifier')
                password = st.text_input('Password', type='password', key='login_password')
                if st.button('Login', type='primary', use_container_width=True):
                    success, user = auth.authenticate(identifier, password)
                    if success:
                        st.session_state.authenticated_user = user
                        st.rerun()
                    else:
                        st.error('Invalid login details or password.')

            with signup_tab:
                name = st.text_input('Full name', key='signup_name')
                email = st.text_input('Email address', key='signup_email')
                mobile = st.text_input('Mobile number', key='signup_mobile')
                new_password = st.text_input('Create password', type='password', key='signup_password')
                confirm_password = st.text_input('Confirm password', type='password', key='signup_confirm')
                if st.button('Create account', type='primary', use_container_width=True):
                    if new_password != confirm_password:
                        st.error('Passwords do not match.')
                    else:
                        success, message = auth.create_user(name, email, mobile, new_password)
                        if success:
                            st.success(message)
                        else:
                            st.error(message)

    st.stop()


st.title('AI Resume Optimizer and Job Matching System')
st.caption('Evidence-grounded matching (EviMatch) and optimization (EGRO). '
           'B.Tech CSE-AI project, IIMT College of Engineering, Greater Noida.')

with st.sidebar:
    user = st.session_state.authenticated_user
    st.header(f"Welcome, {user['name']}")
    st.caption(user['email'] or user['mobile'])
    if st.button('Logout', use_container_width=True):
        st.session_state.authenticated_user = None
        st.session_state.pop('run', None)
        st.rerun()

    st.header('Settings')
    strict = st.checkbox('Strict mode', help='Give no credit to skills that are only listed.')
    lam = st.slider('Credit for listed-only skills', 0.0, 1.0, 0.4, 0.1, disabled=strict)
    if strict:
        lam = 0.0
    alpha = st.slider('Weight of skill coverage in the score', 0.0, 1.0, 0.5, 0.1,
                      help='The rest of the score is text similarity with experience lines.')
    st.info('The app cannot check whether resume claims are true. '
            'The score is not a probability of being hired.')

left, right = st.columns(2)
with left:
    st.subheader('1. Your resume')
    upload = st.file_uploader('Upload resume', type=['pdf', 'docx', 'txt'])
    pasted = st.text_area('Or paste resume text', height=220)
with right:
    st.subheader('2. Job descriptions')
    count = st.number_input('Number of jobs to compare', 1, 5, 1)
    jobs = {}
    for i in range(int(count)):
        title = st.text_input(f'Job {i + 1} title', f'Job {i + 1}', key=f't{i}')
        description = st.text_area(f'Job {i + 1} description', height=150, key=f'd{i}')
        if description.strip():
            name = title.strip() or f'Job {i + 1}'
            while name in jobs:
                name += ' (again)'
            jobs[name] = description

if st.button('Analyze', type='primary'):
    resume, original = pasted, None
    if upload:
        try:
            data = upload.getvalue()
            resume = engine.read_file(upload.name, data)
            if upload.name.lower().endswith('.docx'):
                original = data
        except Exception as error:
            st.error(f'Could not read the file: {error}')
            st.stop()
    if not resume.strip():
        st.error('No resume text found. Scanned (image-only) PDFs are not supported.')
    elif not jobs:
        st.error('Enter at least one job description.')
    else:
        st.session_state.run = dict(resume=resume, original=original, jobs=jobs)

if 'run' in st.session_state:
    run = st.session_state.run
    results = engine.match(run['resume'], run['jobs'], alpha, lam)
    st.divider()
    st.subheader('3. Job ranking')
    st.caption('Results use the inputs from your last click on Analyze.')
    st.dataframe([{'Rank': n, 'Job': r['title'], 'Match score (%)': round(100 * r['score'], 1),
                   'Skills with experience': len(r['proven']), 'Only listed': len(r['listed']),
                   'Missing': len(r['missing'])} for n, r in enumerate(results, 1)], hide_index=True)

    title = st.selectbox('Show details for', [r['title'] for r in results])
    r = next(x for x in results if x['title'] == title)
    a, b, c = st.columns(3)
    a.metric('Match score', f"{100 * r['score']:.1f}%")
    b.metric('Skill coverage', f"{100 * r['coverage']:.1f}%")
    c.metric('Text similarity', f"{100 * r['text_similarity']:.1f}%")
    if not r['required']:
        st.warning('No skills from the 93-skill software list were found in this job description. '
                   'The score is based on text similarity only.')
    if r['copied_lines']:
        st.warning(f"{len(r['copied_lines'])} resume line(s) closely copy the job description "
                   'and were ignored in the score.')
        with st.expander('Ignored lines'):
            for line in r['copied_lines']:
                st.text(line)

    x, y, z = st.columns(3)
    for column, heading, key in [(x, 'Shown in experience', 'proven'), (y, 'Only listed', 'listed'),
                                 (z, 'Missing', 'missing')]:
        column.markdown(f'**{heading}**')
        column.write(', '.join(r[key]) or 'None')
    if r['proof']:
        with st.expander('Evidence: the resume line behind each skill'):
            for skill, line in sorted(r['proof'].items()):
                st.markdown(f'**{skill}**')
                st.text(line)
    if r['listed']:
        st.info('To strengthen listed-only skills, describe where you really used them.')

    st.subheader('4. Optimized resume')
    text, summary, gap = engine.optimize(run['resume'], run['jobs'][title])
    if summary:
        st.success(summary)
        st.download_button('Download optimized resume (.docx)',
                           engine.to_docx(summary, run['resume'], run['original']),
                           file_name='optimized_resume.docx')
    else:
        st.write('The resume contains none of the recognised job skills, so nothing was added.')
    if gap:
        st.markdown('**Learning plan** (not added to your resume): ' + ', '.join(gap))
