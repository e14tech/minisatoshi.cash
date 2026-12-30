## If you would like to submit a PR for the ecosystem page, please follow the following formats!

Cards are stored as one JSON file per project in `data/cards/`. The page loads the compiled `data/ecosystem.json` file. Do not add card HTML to `ecosystem.html`.

#### For social icons in the card footers, we use bootstrap icons. Please find the icon you'd like from this list if you don't see below: https://icons.getbootstrap.com. Additionally, we use "twitter-x" to display the X logo rather than the old "twitter" logo.
##### For Tutorials, please use bi-patch-question

### How to add a card
1. Create `data/cards/<slug>.json`. Use a short lowercase slug that matches the `id` field, for example `data/cards/lendr.json`.
2. Add the logo under `images/Ecosystem/`. Keep the logo **under 10 KB**.
3. Commit only the card file and the logo. Do not edit or commit `data/ecosystem.json`.

Pull requests validate the card files and confirm that the build succeeds. A stale or unchanged `data/ecosystem.json` does not fail a PR. After the change lands on `main`, the GitHub Action rebuilds `data/ecosystem.json` and commits it back to `main` when the compiled file changed.

Card files need no ordering or grouping fields. The build sorts every card alphabetically by name (case-insensitive, natural sort so numbers order sensibly) across the whole page. Category filter buttons handle grouping.

### Repository settings for the compile Action
- In **Settings → Actions → General → Workflow permissions**, enable **Read and write permissions**.
- If `main` is protected, allow the GitHub Actions bot to push the compiled `data/ecosystem.json` commit.
- The site deploy copies the repo as-is through `.cpanel.yml` and does not run a build step. Deploy only after that bot commit is on `main`, so `public_html` receives the updated `data/ecosystem.json`.

### Card content rules
- Never name people in descriptions. Credit belongs only in the header badge, and aliases are preferred.
- Footer links may point only to the project's own accounts.
- `tags` must match the filter button values on the ecosystem page, for example `Wallet`, `DeFi`, `CashToken`.
- Set `"active": false` to keep a card in the data without showing it on the page.

### Image guidelines
- When adding images, the order of file type preference is: .svg>.webp>.jpg|.png (.jpg should only be used over .webp if giving smaller file size and no transparency; .png should rarely be used as .webp is more efficient and has transparency)
- If there is any pure white or black background to an image, please swap it for an in-between gray. Two images can be used by setting `logo.srcLight` and `logo.srcDark`. If a single image works for both themes, use `logo.src`.
- Target file size should be **under 10 KB**. This is crucial for fast page load times.
- If the image is a square and can be cropped, add `ecosystemCircle` to `logo.className` to crop the image to a circle, or `ecosystemRound` to give the image rounded corners. Rounded corners/circle crop is preferred, however, not necessary.
- Use `card-img-standard` in `logo.className` for most cards. If adding a very limited card (such as an Exchange (CEX), or any other card which won't have a description), use `card-img-small`. When using this smaller image format:
  - Set `titleClass` to `text-break mb-0`
  - Set `rowClass` to include `align-items-center`
  - Omit `description`

Always include `logo.width` and `logo.height`. The page sets `loading="lazy"` on card images.

### Full Card with Media & Attribution
```json
{
  "id": "bitcoin-cash-podcast",
  "active": true,
  "name": "Bitcoin Cash Podcast",
  "header": "Media",
  "tags": ["Media", "Informational", "Social"],
  "credit": "Jeremy",
  "description": "Weekly podcast with a variety of guests discussing a wide range of topics tangential to BCH's rise to global reserve currency.",
  "logo": {
    "src": "images/Ecosystem/BCHPodcast.webp",
    "alt": "Bitcoin Cash Podcast logo",
    "width": 400,
    "height": 400,
    "className": "card-img-standard me-sm-3 mb-3 mb-sm-0"
  },
  "primary": {
    "href": "https://bitcoincashpodcast.com",
    "label": "Visit",
    "ariaLabel": "Primary link"
  },
  "links": [
    {
      "href": "https://t.me/thebitcoincashpodcast_discussion",
      "icon": "bi bi-telegram",
      "ariaLabel": "link to Telegram"
    },
    {
      "href": "https://youtube.com/@BitcoinCashPodcast",
      "icon": "bi bi-youtube",
      "ariaLabel": "link to youtube"
    },
    {
      "href": "https://x.com/TheBCHPodcast",
      "icon": "bi bi-twitter-x",
      "ariaLabel": "link to X (Twitter)"
    }
  ]
}
```

### Full Card without Media nor Attribution
```json
{
  "id": "bitcoincash-org",
  "active": true,
  "name": "BitcoinCash.Org",
  "header": "Informational",
  "tags": ["Informational"],
  "description": "An up-to-date, open source website about Bitcoin Cash with helpful links to platforms, nodes, media, branding guidelines, and more.",
  "logo": {
    "src": "images/Ecosystem/bitcoincash.svg",
    "alt": "Bitcoin Cash logo",
    "width": 788,
    "height": 788,
    "className": "card-img-standard me-sm-3 mb-3 mb-sm-0"
  },
  "primary": {
    "href": "https://bitcoincash.org",
    "label": "Visit",
    "ariaLabel": "Primary link"
  }
}
```

### Small Card (without description)
```json
{
  "id": "coinbase",
  "active": true,
  "name": "Coinbase",
  "header": "Exchange (CEX)",
  "tags": ["Exchange", "CEX"],
  "titleClass": "text-break mb-0",
  "rowClass": "d-flex flex-sm-row flex-column justify-content-between align-items-center p-md-1",
  "logo": {
    "src": "images/Ecosystem/coinbase.svg",
    "alt": "Coinbase logo",
    "width": 127,
    "height": 127,
    "className": "card-img-small me-sm-3 mb-3 mb-sm-0"
  },
  "primary": {
    "href": "https://coinbase.com",
    "label": "Visit",
    "ariaLabel": "Primary link"
  }
}
```
