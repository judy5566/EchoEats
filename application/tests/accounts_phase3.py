"""Phase 3 account tests: registration, email verification, login/logout, roles,
database persistence and password reset. Uses a temporary database and inbox.

Run from the application folder:  python3 tests/accounts_phase3.py
Results are printed and saved to tests/accounts_results.json.
"""
import json, os, re, socket, sqlite3, subprocess, sys, tempfile, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
PW = 'Strong1234'


def start(db, inbox):
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]
    env = {**os.environ, 'ECHOEATS_DB_PATH': str(db), 'ECHOEATS_INBOX_PATH': str(inbox)}
    proc = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'backend.main:app', '--host', '127.0.0.1', '--port', str(port)],
                            cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f'http://127.0.0.1:{port}'
    for _ in range(100):
        try:
            if requests.get(base + '/api/health', timeout=.2).ok: return proc, base
        except requests.RequestException: pass
        time.sleep(.1)
    proc.terminate(); raise RuntimeError('Server did not start')


def run():
    tmp = tempfile.TemporaryDirectory(prefix='ee-accounts-')
    db, inbox = Path(tmp.name) / 'test.sqlite3', Path(tmp.name) / 'inbox.txt'
    proc, base = start(db, inbox)
    results = []

    def record(tid, feature, steps, expected, resp, ok):
        try: detail = resp.json()
        except Exception: detail = resp.text
        msg = detail.get('detail') or detail.get('message') if isinstance(detail, dict) else detail
        actual = f'{resp.status_code}: {msg}' if msg else f'{resp.status_code}'
        results.append(dict(id=tid, feature=feature, steps=steps, expected=expected, actual=actual, result='Pass' if ok else 'Fail'))
        print(tid, 'Pass' if ok else 'FAIL', actual, flush=True)

    def codes(email, kind):
        if not inbox.exists(): return []
        text = inbox.read_text()
        blocks = [b for b in text.split('===== EchoEats demo email =====') if f'To: {email}' in b]
        word = 'verification code' if kind == 'verify' else 'password reset code'
        return [m for b in blocks for m in re.findall(word + r' is (\d{6})', b)]

    def signup(s, **over):
        body = dict(name='Jude Test', email='jude.consumer@example.com', password=PW, role='consumer', phone='')
        body.update(over)
        return s.post(base + '/api/auth/signup', json=body)

    def age_codes(email, purpose):
        con = sqlite3.connect(db)
        past = (datetime.now(timezone.utc) - timedelta(minutes=1)).isoformat()
        con.execute('UPDATE auth_codes SET expires_at=?, created_at=? WHERE purpose=? AND user_id=(SELECT id FROM users WHERE email=?)',
                    (past, past, purpose, email))
        con.commit(); con.close()

    def unlock_resend(email, purpose):  # makes the 60-second resend wait pass instantly
        con = sqlite3.connect(db)
        old = (datetime.now(timezone.utc) - timedelta(minutes=2)).isoformat()
        con.execute('UPDATE auth_codes SET created_at=? WHERE purpose=? AND user_id=(SELECT id FROM users WHERE email=?)', (old, purpose, email))
        con.commit(); con.close()

    try:
        c = requests.Session()
        # ---------- Registration ----------
        r = signup(c); record('ACC-01', 'Registration', 'Register consumer with valid name, email, password', 'Account created; told to verify email; not logged in',
                               r, r.status_code == 200 and r.json()['verification_required'] and c.get(base + '/api/session').json() is None)
        v = requests.Session()
        r = signup(v, name='Jude Vendor', email='jude.vendor@example.com', role='vendor', vendor_name='Jude Bakery', address='Zinj, Manama')
        record('ACC-02', 'Registration', 'Register vendor with business name and pickup address', 'Vendor account created; verification required', r, r.status_code == 200 and r.json()['verification_required'])
        r = signup(requests, name='', email='a1@example.com'); record('ACC-03', 'Registration', 'Leave name empty', 'Rejected: Enter your full name.', r, r.status_code == 400 and 'full name' in r.text)
        r = signup(requests, email=''); record('ACC-04', 'Registration', 'Leave email empty', 'Rejected: Enter a valid email address.', r, r.status_code == 400 and 'valid email' in r.text)
        r = signup(requests, email='jude@aubh'); record('ACC-05', 'Registration', "Email without domain ending, 'jude@aubh'", 'Rejected: Enter a valid email address.', r, r.status_code == 400 and 'valid email' in r.text)
        r = signup(requests, email='JUDE.CONSUMER@example.com'); record('ACC-06', 'Registration', 'Register again with same email (capital letters)', 'Rejected as duplicate', r, r.status_code == 409)
        r = signup(requests, email='a2@example.com', password='abc12'); record('ACC-07', 'Registration', "Password too short, 'abc12'", 'Rejected: password rules shown', r, r.status_code == 400 and '8+' in r.text)
        r = signup(requests, email='a3@example.com', password='abcdefgh'); record('ACC-08', 'Registration', "Password with no number, 'abcdefgh'", 'Rejected: password rules shown', r, r.status_code == 400 and '8+' in r.text)
        r = signup(requests, email='a4@example.com', role='vendor'); record('ACC-09', 'Registration', 'Vendor without business name or address', 'Rejected: vendor fields required', r, r.status_code == 400 and 'business name' in r.text)
        r = signup(requests, email='a5@example.com', role=''); record('ACC-10', 'Registration', 'No account type chosen', 'Rejected: Choose Consumer or Vendor.', r, r.status_code == 400 and 'Consumer or Vendor' in r.text)

        # ---------- Email verification ----------
        E = 'jude.consumer@example.com'
        r = c.post(base + '/api/auth/login', json={'email': E, 'password': PW})
        record('ACC-11', 'Email verification', 'Log in before verifying email', 'Blocked (403); asked to verify first; no session', r, r.status_code == 403 and c.get(base + '/api/session').json() is None)
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': ''}); record('ACC-12', 'Email verification', 'Submit with empty code', 'Rejected: enter the 6-digit code', r, r.status_code == 400 and '6-digit' in r.text)
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': '12ab'}); record('ACC-13', 'Email verification', "Code with letters, '12ab'", 'Rejected: code must be 6 digits', r, r.status_code == 400 and 'exactly 6 digits' in r.text)
        real = codes(E, 'verify')[-1]; wrong = '000000' if real != '000000' else '111111'
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': wrong}); record('ACC-14', 'Email verification', 'Enter wrong 6-digit code', 'Rejected: incorrect code', r, r.status_code == 400 and 'Incorrect code' in r.text)
        age_codes(E, 'verify')
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': real}); record('ACC-15', 'Email verification', 'Enter correct code after it expired (15 min)', 'Rejected: code expired', r, r.status_code == 400 and 'expired' in r.text)
        r = c.post(base + '/api/auth/resend-verification', json={'email': E}); first_new = codes(E, 'verify')[-1]
        r2 = c.post(base + '/api/auth/resend-verification', json={'email': E})
        record('ACC-16', 'Email verification', 'Press "Send a new code" twice quickly', 'First: new code emailed. Second: asked to wait 60 s', r2, r.status_code == 200 and r2.status_code == 429)
        unlock_resend(E, 'verify'); c.post(base + '/api/auth/resend-verification', json={'email': E}); newest = codes(E, 'verify')[-1]
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': first_new})
        record('ACC-17', 'Email verification', 'Use an older code after a newer one was sent', 'Rejected: only newest code works', r, r.status_code == 400 or first_new == newest)
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': newest})
        record('ACC-18', 'Email verification', 'Enter newest correct code', 'Email verified; logged in as consumer', r, r.status_code == 200 and c.get(base + '/api/session').json()['role'] == 'consumer')
        r = c.post(base + '/api/auth/verify-email', json={'email': E, 'code': newest}); record('ACC-19', 'Email verification', 'Verify the same account again', 'Rejected: already verified (409)', r, r.status_code == 409)
        V = 'jude.vendor@example.com'; vcode = codes(V, 'verify')[-1]; bad = '000000' if vcode != '000000' else '111111'
        for _ in range(4): v.post(base + '/api/auth/verify-email', json={'email': V, 'code': bad})
        r = v.post(base + '/api/auth/verify-email', json={'email': V, 'code': bad})
        r_after = v.post(base + '/api/auth/verify-email', json={'email': V, 'code': vcode})
        record('ACC-20', 'Email verification', 'Enter wrong code 5 times, then the right one', '5th try: too many attempts; code stops working', r, r.status_code == 429 and r_after.status_code == 400)
        unlock_resend(V, 'verify'); v.post(base + '/api/auth/resend-verification', json={'email': V})
        r = v.post(base + '/api/auth/verify-email', json={'email': V, 'code': codes(V, 'verify')[-1]})
        record('ACC-21', 'Email verification', 'Request new code and verify vendor', 'Verified; logged in as vendor', r, r.status_code == 200 and v.get(base + '/api/session').json()['role'] == 'vendor')
        r = requests.post(base + '/api/auth/verify-email', json={'email': 'nobody@example.com', 'code': '123456'}); record('ACC-22', 'Email verification', 'Verify an email that is not registered', 'Rejected: invalid code', r, r.status_code == 400)

        # ---------- Login and logout ----------
        s = requests.Session()
        r = s.post(base + '/api/auth/login', json={'email': 'consumer@echoeats.test', 'password': 'Demo12345!'}); record('ACC-23', 'Login', 'Log in with correct consumer details', 'Logged in; consumer session', r, r.ok and s.get(base + '/api/session').json()['role'] == 'consumer')
        r = requests.post(base + '/api/auth/login', json={'email': 'vendor@echoeats.test', 'password': 'Demo12345!'}); record('ACC-24', 'Login', 'Log in with correct vendor details', 'Logged in; vendor session', r, r.ok and r.json()['session']['role'] == 'vendor')
        r = requests.post(base + '/api/auth/login', json={'email': 'consumer@echoeats.test', 'password': 'Wrong1234'}); record('ACC-25', 'Login', 'Correct email, wrong password', 'Rejected: Incorrect email or password.', r, r.status_code == 401 and 'Incorrect email or password' in r.text)
        r = requests.post(base + '/api/auth/login', json={'email': 'ghost@example.com', 'password': PW}); record('ACC-26', 'Login', 'Unregistered email', 'Rejected with the same message (does not reveal accounts)', r, r.status_code == 401 and 'Incorrect email or password' in r.text)
        r = s.post(base + '/api/auth/logout', json={})
        after = s.post(base + '/api/reservations', json={'listing_id': 'food-1', 'quantity': 1})
        record('ACC-27', 'Logout', 'Log out, then try to reserve food', 'Logged out; reserve rejected: Please log in first.', after, r.ok and s.get(base + '/api/session').json() is None and after.status_code == 401)
        for _ in range(4): requests.post(base + '/api/auth/login', json={'email': 'cafe@echoeats.test', 'password': 'Wrong1234'})
        r = requests.post(base + '/api/auth/login', json={'email': 'cafe@echoeats.test', 'password': 'Wrong1234'})
        r2 = requests.post(base + '/api/auth/login', json={'email': 'cafe@echoeats.test', 'password': 'Demo12345!'})
        record('ACC-28', 'Login', 'Wrong password 5 times, then correct password', 'Account locked 15 minutes; correct password also blocked', r2, r.status_code == 429 and r2.status_code == 429)

        # ---------- Roles ----------
        cons = requests.Session(); cons.post(base + '/api/auth/login', json={'email': 'consumer@echoeats.test', 'password': 'Demo12345!'})
        vend = requests.Session(); vend.post(base + '/api/auth/login', json={'email': 'vendor@echoeats.test', 'password': 'Demo12345!'})
        r = cons.post(base + '/api/listings', json={'name': 'Hack'}); record('ACC-29', 'User roles', 'Consumer tries to add a food listing', 'Rejected: Vendor account required.', r, r.status_code == 403 and 'Vendor account required' in r.text)
        r = cons.delete(base + '/api/listings/food-1'); record('ACC-30', 'User roles', "Consumer tries to deactivate a vendor's listing", 'Rejected: Vendor account required.', r, r.status_code == 403)
        r = vend.post(base + '/api/reservations', json={'listing_id': 'food-1', 'quantity': 1}); record('ACC-31', 'User roles', 'Vendor tries to reserve food', 'Rejected: Consumer account required.', r, r.status_code == 403 and 'Consumer account required' in r.text)
        r = requests.post(base + '/api/listings', json={'name': 'x'}); record('ACC-32', 'User roles', 'Visitor (not logged in) tries to add a listing', 'Rejected: Please log in first.', r, r.status_code == 401)

        # ---------- Password reset ----------
        before = inbox.read_text().count('Reset your EchoEats password')
        r = requests.post(base + '/api/auth/forgot-password', json={'email': 'ghost@example.com'})
        record('ACC-33', 'Password reset', 'Request reset for unregistered email', 'Same general message; no email is sent', r, r.ok and inbox.read_text().count('Reset your EchoEats password') == before)
        r = requests.post(base + '/api/auth/forgot-password', json={'email': 'jude@'}); record('ACC-34', 'Password reset', "Request reset with invalid email 'jude@'", 'Rejected: Enter a valid email address.', r, r.status_code == 400)
        r = requests.post(base + '/api/auth/forgot-password', json={'email': E}); rc = codes(E, 'reset')[-1] if codes(E, 'reset') else None
        record('ACC-35', 'Password reset', 'Request reset for registered email', 'Reset code emailed (demo inbox)', r, r.ok and rc is not None)
        badr = '000000' if rc != '000000' else '111111'
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': badr, 'new_password': 'NewPass2026'}); record('ACC-36', 'Password reset', 'Wrong reset code', 'Rejected: incorrect code', r, r.status_code == 400 and 'Incorrect code' in r.text)
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': rc, 'new_password': 'short1'}); record('ACC-37', 'Password reset', "Weak new password 'short1'", 'Rejected: password rules shown', r, r.status_code == 400 and '8+' in r.text)
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': '', 'new_password': 'NewPass2026'}); record('ACC-38', 'Password reset', 'Empty reset code', 'Rejected: enter the 6-digit code', r, r.status_code == 400 and '6-digit' in r.text)
        age_codes(E, 'reset')
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': rc, 'new_password': 'NewPass2026'}); record('ACC-39', 'Password reset', 'Correct code after it expired', 'Rejected: code expired', r, r.status_code == 400 and 'expired' in r.text)
        requests.post(base + '/api/auth/forgot-password', json={'email': E}); rc2 = codes(E, 'reset')[-1]
        logged = requests.Session(); logged.post(base + '/api/auth/login', json={'email': E, 'password': PW})
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': rc2, 'new_password': 'NewPass2026'})
        old = requests.post(base + '/api/auth/login', json={'email': E, 'password': PW})
        new = requests.post(base + '/api/auth/login', json={'email': E, 'password': 'NewPass2026'})
        record('ACC-40', 'Password reset', 'Valid code + new password, then log in with old and new', 'Reset works; old password rejected; new password logs in', r, r.ok and old.status_code == 401 and new.ok)
        record('ACC-41', 'Password reset', 'Check a browser that was logged in before the reset', 'Logged out (session removed)', logged.get(base + '/api/session'), logged.get(base + '/api/session').json() is None)
        r = requests.post(base + '/api/auth/reset-password', json={'email': E, 'code': rc2, 'new_password': 'Another2026'}); record('ACC-42', 'Password reset', 'Use the same reset code a second time', 'Rejected: code already used', r, r.status_code == 400)

        # ---------- Persistence ----------
        proc.terminate(); proc.wait(10)
        proc, base = start(db, inbox)
        p = requests.Session(); r = p.post(base + '/api/auth/login', json={'email': E, 'password': 'NewPass2026'})
        sess = p.get(base + '/api/session').json() or {}
        record('ACC-43', 'Database persistence', 'Stop and restart the server, then log in again', 'Account, name, role and new password are still saved', r, r.ok and sess.get('name') == 'Jude Test' and sess.get('role') == 'consumer')
        r = requests.post(base + '/api/auth/login', json={'email': V, 'password': PW}); record('ACC-44', 'Database persistence', 'Log in vendor after restart', 'Vendor account still saved and verified', r, r.ok and r.json()['session']['vendor_name'] == 'Jude Bakery')
    finally:
        proc.terminate()
        out = Path(__file__).with_name('accounts_results.json'); out.write_text(json.dumps(results, indent=1))
        tmp.cleanup()
    fails = [x['id'] for x in results if x['result'] != 'Pass']
    print(f"\n{len(results) - len(fails)}/{len(results)} account tests passed" + (f"; failed: {fails}" if fails else ''))
    return not fails


if __name__ == '__main__':
    sys.exit(0 if run() else 1)
