# Adding your own pictures
All pictures are listed in **`frontend/src/images.js`** and stored in **`frontend/public/images/`**. The site already looks finished with the included artwork; replace pieces whenever you like.

## Where pictures appear
| Slot | Where | Suggested size | Default |
|---|---|---|---|
| `adapt` | Landing: "Works the way you do" | 1280 x 800, landscape | illustration |
| `learn`, `work`, `grow` | Landing: the three outcome cards | 1280 x 800 | illustrations |
| screenshots (`SCREENS`) | Landing: "See it in action" | phone screenshots, about 490 x 1055 | real screens |
| `employers` | Landing: employer band | 1280 x 800 | illustration |
| `community` | Landing: wide photo band under the first section | 1600 x 700 | **off**: add a photo, then set `enabled: true` |
| `welcome` | Above the sign-in and sign-up forms | 1200 x 750 | **off** |
| `logo.svg`, `favicon.svg` | Navigation, browser tab | square | brand mark |
| `og-image.png` | The preview shown when the site is shared (1200 x 630) | 1200 x 630 | made for you |
| `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` | Home-screen icon when installed on a phone | square | made from the logo |

## How to swap a picture
1. Copy your file into `frontend/public/images/`. Use `.webp` or `.jpg` for photos (keep each under about 200 KB), `.svg` or `.png` for artwork.
2. In `images.js`, change the slot's `src` to your file name, write the `alt` text, and set `enabled: true` if it was off.
3. Run `npm run build`. If a file is missing the picture simply does not appear (no broken icons), and the test `npm test` tells you about enabled slots whose file is missing.

## Rules for good, respectful pictures
- **Consent.** Only use photos of people who gave written permission, and agree in writing how the photo will be used. Photos of disabled people and children need extra care.
- **Show people doing things, not being pitied.** Avoid stock images that show disability as sadness or heroism. Show learners, workers and business owners in ordinary, dignified situations.
- **Alt text.** A photo needs a short description of what matters in it (for example "A woman in a wheelchair serving a customer at her phone-accessories stall"). Purely decorative artwork keeps `alt: ''`.
- **Screenshots.** Regenerate them after design changes. They must show the real app, with no real person's data.
- **Licences.** Use your own photos or images whose licence allows use and says whether credit is needed. Keep a record of where each came from.
- **Social preview.** After changing the logo or tagline, recreate `og-image.png` (1200 x 630) and set `VITE_SITE_URL` to your real address so the share preview works.
