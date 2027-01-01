# Privacy and security

## 1. What the browser keeps

| Key (in local storage) | Holds |
| --- | --- |
| `goldTrends.theme` | light or dark |
| `goldTrends.language` | language |
| retail charge and price view (prefixed with the project name) | your settings |

No cookies, analytics or third-party scripts. Fonts are bundled. Nothing here is sent as tracking data.

## 2. What leaves the browser

Only your run inputs and model choice, to the backend. The backend logs those inputs without your IP address.

## 3. Protections

| Protection | Where |
| --- | --- |
| Server and news text shown as text, never as HTML | React |
| News links open with `noopener noreferrer` | Trend cards |
| Requests send no cookies or referrer | `httpClient.ts` |
| Response shapes checked before use | `apiGuards.ts` |
