# Privacy and security

- No cookies, analytics or third-party scripts. Fonts are bundled.
- The browser's local storage keeps theme, language, retail charge and price view. None of it is sent as tracking data.
- The production build adds a Content Security Policy (`vite.config.ts`): content only from this site, requests only to this site and the backend. The dev server has none.
- Text from the server and news feeds is rendered as text, never as HTML. News links open with `noopener noreferrer`.

`frame-ancestors` cannot be set in a page's own policy. To stop other sites framing the app, send that header from the web server.
