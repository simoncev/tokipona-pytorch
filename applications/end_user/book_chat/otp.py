"""Email login for a single HTTPS Book Chat process."""
from collections import deque
from email.message import EmailMessage
import hmac
from http.cookies import SimpleCookie, CookieError
from pathlib import Path
import re
import secrets
import smtplib
import ssl
from threading import Lock
from time import monotonic

ASSETS = Path(__file__).parent
COOKIE = '__Host-tokipona'
CODE_TTL = 30 * 60
SESSION_TTL = 8 * 3600
REMEMBER_TTL = 30 * 24 * 3600


def address(value):
    if not isinstance(value, str) or not value.isascii():
        return ''
    value = value.strip()
    label = r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?'
    if (len(value) <= 254 and len(value.partition('@')[0]) <= 64
            and re.fullmatch(rf"[\w%+'-]+(?:\.[\w%+'-]+)*@(?:{label}\.)+[A-Za-z]{{2,63}}", value)):
        return value
    return ''


def configure_otp(settings):
    fields = {'enabled', 'smtp_host', 'smtp_port', 'smtp_user', 'smtp_password', 'sender'}
    if (not isinstance(settings, dict) or settings.keys() - fields
            or type(settings.get('enabled')) is not bool):
        raise ValueError('Check [otp] in server.toml. Replace API settings with SMTP settings.')
    if not settings['enabled']:
        return None
    sender = address(settings.get('sender'))
    host = settings.get('smtp_host')
    port = settings.get('smtp_port', 587)
    user = settings.get('smtp_user')
    password = settings.get('smtp_password')
    if not sender:
        raise ValueError('Set sender to an email address verified with your SMTP provider.')
    if not isinstance(host, str) or not re.fullmatch(r'[a-zA-Z0-9.-]+', host):
        raise ValueError('Set smtp_host to the SMTP hostname without a scheme or port.')
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError('Set smtp_port to a number between 1 and 65535.')
    if not all(isinstance(v, str) and v.strip() and v.isascii() and v.isprintable()
               for v in (user, password)):
        raise ValueError('Set smtp_user and smtp_password in your private server.toml.')

    def deliver(recipient, code):
        message = EmailMessage()
        message['From'] = sender
        message['To'] = recipient
        message['Subject'] = 'Your Book Chat sign-in code'
        message.set_content(f'Your one-time code is {code}. It expires in 30 minutes.\n'
                            'Do not share this code. If you did not request it, ignore this email.')
        context = ssl.create_default_context()
        smtp = (smtplib.SMTP_SSL(host, port, timeout=15, context=context) if port == 465
                else smtplib.SMTP(host, port, timeout=15))
        try:
            if port != 465:
                smtp.starttls(context=context)
            smtp.login(user, password)
            smtp.send_message(message)
            # A disconnect during QUIT must not invalidate an already accepted code.
            try:
                smtp.quit()
            except OSError:
                pass
        finally:
            smtp.close()

    return EmailLogin(deliver)


class EmailLogin:
    def __init__(self, deliver, clock=monotonic):
        self.deliver = deliver
        self.clock = clock
        self.lock = Lock()
        self.secret = secrets.token_bytes(32)
        self.codes = {}
        self.sessions = {}
        self.requests = deque()

    def digest(self, email, code):
        return hmac.digest(self.secret, f'{email}:{code}'.encode(), 'sha256')

    def issue(self, email, ip):
        with self.lock:
            now = self.clock()
            while self.requests and self.requests[0][0] <= now - 600:
                self.requests.popleft()
            if (len(self.requests) >= 100 or sum(src == ip for _, src, _ in self.requests) >= 10
                    or any(dest == email.lower() and t > now - 60 for t, _, dest in self.requests)):
                return 429
            self.requests.append((now, ip, email.lower()))
            self.codes = {k: v for k, v in self.codes.items() if v[0] > now}
            code = f'{secrets.randbelow(100_000_000):08d}'
            digest = self.digest(email, code)
            self.codes[email] = (now + CODE_TTL, digest, 5)
        try:
            self.deliver(email, code)
        except (OSError, ValueError) as exc:
            with self.lock:
                if email in self.codes and self.codes[email][1] == digest:
                    del self.codes[email]
            # Provider response text can include addresses or credentials.
            status = f' ({exc.smtp_code})' if isinstance(exc, smtplib.SMTPResponseException) else ''
            print(f'OTP delivery failed: {type(exc).__name__}{status}. Check SMTP settings and sender.', flush=True)
            return 503
        return 200

    def verify(self, email, code, *, remember=False):
        if not isinstance(code, str) or not re.fullmatch('[0-9]{8}', code):
            return None
        with self.lock:
            now = self.clock()
            record = self.codes.pop(email, None)
            if not record or record[0] <= now:
                return None
            expiry, digest, attempts = record
            if not secrets.compare_digest(self.digest(email, code), digest):
                if attempts > 1:
                    self.codes[email] = (expiry, digest, attempts - 1)
                return None
            self.sessions = {k: v for k, v in self.sessions.items() if v > now}
            token = secrets.token_urlsafe(32)
            self.sessions[token] = now + (REMEMBER_TTL if remember else SESSION_TTL)
            return token

    def token(self, handler):
        try:
            cookie = SimpleCookie(handler.headers.get('Cookie', '')).get(COOKIE)
            return cookie.value if cookie else ''
        except CookieError:
            return ''

    def authorized(self, handler):
        with self.lock:
            return self.sessions.get(self.token(handler), 0) > self.clock()

    def handle_get(self, handler, route):
        if route == '/api/session':
            handler.send(200, dict(signed_in=self.authorized(handler)))
            return True
        if route == '/chat.css' or (route != '/login.js' and self.authorized(handler)):
            return False
        if re.fullmatch(r'/books/[^/]+\.pdf', route) and 'text/html' in handler.headers.get('Accept', ''):
            # Keep the requested PDF and #page in the address bar. Resolve login
            # assets and API calls relative to the app, including under /tokipona/.
            page = (ASSETS / 'login.html').read_bytes().replace(b'<head>', b'<head><base href="../">')
            handler.send(401, page, 'text/html; charset=utf-8')
        elif route in ('/chat', '/login.js'):
            name, kind = ('login.html', 'text/html') if route == '/chat' else ('login.js', 'text/javascript')
            handler.send(200, (ASSETS / name).read_bytes(), kind + '; charset=utf-8')
        else:
            handler.send(401, dict(error='Please sign in'))
        return True

    def handle_post(self, handler, body):
        if handler.path == '/api/logout':
            with self.lock:
                self.sessions.pop(self.token(handler), None)
            token, lifetime = '', 0
        else:
            if self.authorized(handler):
                return handler.send(200, dict(signed_in=True))
            email = address(body.get('email'))
            if not email:
                return handler.send(400, dict(error='Enter a valid email address.'))
            if handler.path == '/api/request-code':
                status = self.issue(email, handler.headers.get('X-Tokipona-IP', ''))
                if status == 429:
                    return handler.send(status, dict(error='Too many requests. Wait before trying again.'))
                if status == 503:
                    return handler.send(status, dict(error='Unable to send email. Try again later.'))
                return handler.send(200, dict(ok=True))
            remember = body.get('remember') is True
            token = self.verify(email, body.get('code'), remember=remember)
            if not token:
                return handler.send(401, dict(error='Invalid or expired code. Use the latest email or request a new code.'))
            lifetime = REMEMBER_TTL if remember else SESSION_TTL
        handler.session_cookie = f'{COOKIE}={token}; Path=/; Max-Age={lifetime}; Secure; HttpOnly; SameSite=Lax'
        handler.send(200, dict(ok=True))
