"""Copy of the legal page. The legal details are the ones on felipesayao.studio/legal-information, word for word (German: the same facts)."""
def a(u, t): return f'<a href="{u}" target="_blank" rel="noopener">{t}</a>'
MAIL = '<a href="mailto:hello@felipesayao.studio">hello@felipesayao.studio</a>'
EN = dict(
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

DE = dict(
 title='Impressum und Datenschutz · Signature Space', desc='Impressum von Felipe Sayao Studio und Datenschutzhinweis für die Seiten von Signature Space.',
 k='Signature Space', h1='Impressum und <em class="s">Datenschutz</em>', stamp='Für alle Seiten unter concepts.felipesayao.studio/signature-space. Stand: 30. Dezember 2026.',
 body=f'''<h2>Impressum</h2>
<address>Felipe Sayao<br>Ludwig-Jahn-Str. 10<br>47533 Kleve<br>Deutschland</address>
<p>Tel.: <a href="tel:+491635155907">+49 1635155907</a><br>E-Mail: {MAIL}</p>
<p>Umsatzsteuer-Identifikationsnummer: DE334327175</p>
<h2 id="privacy">Datenschutzhinweis</h2>
<p>Diese Seiten setzen keine Cookies und speichern für die Statistik nichts in Ihrem Browser. Daten gehen nur in den hier beschriebenen Fällen an andere Unternehmen.</p>
<h3>Wer verantwortlich ist</h3>
<p>Felipe Sayao, Anschrift und Kontakt wie oben. Bei Fragen zu Ihren Daten schreiben Sie an {MAIL}.</p>
<h3>Hosting</h3>
<p>Die Seiten liegen bei GitHub Pages, einem Dienst der GitHub, Inc., USA. Wenn Sie eine Seite öffnen, protokolliert und speichert GitHub Ihre IP-Adresse aus Sicherheitsgründen. Rechtsgrundlage ist mein berechtigtes Interesse an einer sicheren und funktionierenden Website (Art. 6 Abs. 1 lit. f DSGVO). Mehr dazu: {a('https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement', 'Datenschutzerklärung von GitHub')}. Schriften und Bilder kommen vom selben Server, nicht von anderen Anbietern.</p>
<h3>Statistik ohne Cookies</h3>
<p>Mit PostHog auf Servern in der EU sehe ich, welche Abschnitte gelesen und welche Knöpfe geklickt werden. PostHog setzt hier keine Cookies. Um Besuche zu zählen, macht der Server aus Ihrer IP-Adresse und Angaben zum Browser einen Code. Dazu nutzt er einen Zufallswert, der sich jeden Tag ändert und danach gelöscht wird. IP-Adressen bleiben nicht in der Statistik. Es gibt keine Aufzeichnung von Sitzungen, und was Sie in das Formular schreiben, ist nie Teil der Statistik. Rechtsgrundlage ist mein berechtigtes Interesse daran, die Seiten zu verbessern (Art. 6 Abs. 1 lit. f DSGVO). Sie können jederzeit per E-Mail widersprechen. Mehr dazu: {a('https://posthog.com/privacy', 'Datenschutzerklärung von PostHog')}.</p>
<h3>Formular für die Vorschau</h3>
<p>Wenn Sie das Formular senden, bekomme ich Hotel, Website, Name, Rolle, E-Mail-Adresse und Nachricht, um Ihre Vorschau zu bauen und Ihnen zu antworten. Rechtsgrundlagen sind Ihre Einwilligung und vorvertragliche Schritte auf Ihre Anfrage (Art. 6 Abs. 1 lit. a und b DSGVO). Ihre Einwilligung können Sie jederzeit per E-Mail widerrufen.</p>
<p>Das Formular wird von Web3Forms zugestellt, einem Dienst von Web3Creative, der von Indien aus betrieben wird. Web3Forms speichert Einträge standardmäßig bis zu drei Jahre und leitet sie per E-Mail an mich weiter. Mehr dazu: {a('https://web3forms.com/dpa', 'Bedingungen zur Datenverarbeitung von Web3Forms')}. Wenn Sie möchten, lassen Sie das Formular weg und schreiben mir direkt eine E-Mail.</p>
<h3>Termin buchen</h3>
<p>Der Kalender, den Sie zuerst sehen, kommt nicht von Google. Der echte Google-Kalender lädt erst, wenn Sie einen Tag oder eine Uhrzeit anklicken. Dann bekommt Google Ihre IP-Adresse und die Angaben, die Sie eintragen. Rechtsgrundlage ist Ihre Einwilligung durch den Klick (Art. 6 Abs. 1 lit. a DSGVO). Mehr dazu: {a('https://policies.google.com/privacy?hl=de', 'Datenschutzerklärung von Google')}.</p>
<h3>Links zu anderen Websites</h3>
<p>Links zu Google-Bewertungen, LinkedIn, Quellen und anderen Websites übertragen erst Daten, wenn Sie sie anklicken. Danach gilt der Datenschutzhinweis der jeweiligen Website.</p>
<h3>Wie lange ich Ihre Daten behalte</h3>
<p>Ich lösche Ihre Anfrage, wenn sie für die Vorschau oder ein Projekt nicht mehr gebraucht wird, außer das Gesetz verlangt eine längere Aufbewahrung.</p>
<h3>Ihre Rechte</h3>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Übertragung und Einschränkung der Verarbeitung Ihrer Daten sowie das Recht auf Widerspruch. Sie können sich auch bei einer Datenschutzbehörde beschweren. Für mich zuständig ist die Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen, Kavalleriestraße 2-4, 40213 Düsseldorf, {a('https://www.ldi.nrw.de/', 'ldi.nrw.de')}.</p>''')
LEGAL = {'en': EN, 'de': DE}
