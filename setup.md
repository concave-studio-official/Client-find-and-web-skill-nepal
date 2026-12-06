# Setup (about 2 minutes, free)

The skill reads Google Maps through Apify's Google Maps Scraper. You need a free Apify account.
The free plan comes with monthly credit (about $5), which covers roughly 1,000 businesses a month
at about half a cent each. No card needed to start.

## Option A: the Apify connector (easiest in the Claude app)

1. Sign up at apify.com (free).
2. In Claude, open Settings → Connectors, add **Apify**, and sign in.
3. Ask: "find me bakeries in Austin with no website". Claude runs the search through the connector.

## Option B: a token (Claude Code in a terminal)

1. Sign up at apify.com (free).
2. Go to console.apify.com → Settings → API & Integrations, and copy your personal API token.
3. In your terminal (not in the chat):

   ```bash
   echo 'export APIFY_TOKEN="paste-your-token-here"' >> ~/.zshrc && source ~/.zshrc
   ```

   (On Linux or bash use `~/.bashrc`.)
4. Start Claude Code again and ask for leads.

Never paste the token into a chat message.

## What it costs per search

| places scanned | Apify credit used |
|---|---|
| 40 | about $0.20 |
| 80 | about $0.40 |
| 200 | about $1.00 |

Hours and reviews for the top 3 picks add a few cents.

## Share a preview

The preview is one file, `sites/<slug>/index.html`. To send the owner a link:

- **Netlify Drop:** go to app.netlify.com/drop, drag the `sites/<slug>` folder in, copy the link.
  A free account keeps the link alive.
- **Or** any free static host you already use (GitHub Pages, Cloudflare Pages, Vercel).

When they say yes: add their own photos, their logo if they have one, buy their domain, and point it at
the site.
