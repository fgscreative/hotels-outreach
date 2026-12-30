"""Copy of the legal page. The legal details are the ones on felipesayao.studio/legal-information, word for word."""
def a(u, t): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
MAIL = '<a href="mailto:hello@felipesayao.studio">hello@felipesayao.studio</a>'
LEGAL = dict(
 title='Legal information and privacy · Signature Space', desc='Legal details of Felipe Sayao Studio and the privacy notice for the Signature Space pages.',
 k='Signature Space', h1='Legal <em class="s">information</em>', stamp='For all pages under concepts.felipesayao.studio/signature-space. As of 30 December 2026.',
 body=f'''<h2>Impressum</h2>
<address>Felipe Sayao<br>Ludwig-Jahn-Str. 10<br>47533 Kleve<br>Germany</address>
<p>Tel.: <a href="tel:+491635155907">+49 1635155907</a><br>E-Mail: {MAIL}</p>
<p>VAT Identification Number: DE334327175</p>
<h2 id="privacy">Privacy notice</h2>
<p>These pages set no cookies and store nothing in your browser for statistics. Data goes to other companies only in the cases described here.</p>
<h3>Who is responsible</h3>
<p>Felipe Sayao, address and contact as above. For any question about your data, write to {MAIL}.</p>
<h3>Hosting</h3>
<p>The pages are hosted on GitHub Pages, a service of GitHub, Inc., USA. When you open a page, GitHub logs and stores your IP address for security purposes. The legal basis is my legitimate interest in a safe and working website (Art. 6 (1) (f) GDPR). Details: {a('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement', 'GitHub privacy statement')}. Fonts and pictures come from the same server, not from other providers.</p>
<h3>Statistics without cookies</h3>
<p>I use PostHog on servers in the EU to see which sections are read and which buttons are clicked. PostHog sets no cookies here. To count visits, its server turns your IP address and browser details into a code with a random value that changes every day and is then deleted. IP addresses are not kept in the statistics. There are no session recordings, and what you type into the form is never part of the statistics. The legal basis is my legitimate interest in improving the pages (Art. 6 (1) (f) GDPR). You can object at any time by email. Details: {a('https://posthog.com/privacy', 'PostHog privacy policy')}.</p>
<h3>Preview form</h3>
<p>When you send the form, I get your hotel, website, name, role, email address and message, to build your preview and to answer you. The legal bases are your consent and steps taken at your request before a contract (Art. 6 (1) (a) and (b) GDPR). You can withdraw your consent at any time by email.</p>
<p>The form is delivered by Web3Forms, a service of Web3Creative, which operates from India. It stores submissions for up to three years by default and forwards them to me by email. Details: {a('https://web3forms.com/dpa', 'Web3Forms data processing terms')}. If you prefer, skip the form and write to me directly by email.</p>
<h3>Booking a call</h3>
<p>The calendar you see first does not come from Google. The real Google Calendar loads only when you click a day or time, and Google receives your IP address and the details you enter. The legal basis is your consent through the click (Art. 6 (1) (a) GDPR). Details: {a('https://policies.google.com/privacy', 'Google privacy policy')}.</p>
<h3>Links to other websites</h3>
<p>Links to Google reviews, LinkedIn, sources and other websites send data only when you click them. After that, the privacy notice of that website applies.</p>
<h3>How long I keep your data</h3>
<p>I delete your request when it is no longer needed for the preview or a project, unless the law requires me to keep it longer.</p>
<h3>Your rights</h3>
<p>You have the right to access, correct, delete and receive your data, to restrict its use and to object to it. You can also complain to a data protection authority. For me that is the Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen, Kavalleriestraße 2-4, 40213 Düsseldorf, {a('https://www.ldi.nrw.de/', 'ldi.nrw.de')}.</p>''')
