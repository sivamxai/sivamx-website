# SivamX website

Home page for SivamX AI solutions, plus the interview question library. Static files, hosted on GitHub Pages, with the domain at GoDaddy.

- `website/` is what gets published.
- `content/questions/*.json` holds the questions and answers. Edit these, then run `python3 tools/build.py`.
- Every push to `main` publishes the site.

## First-time setup

1. In the GitHub repository, open Settings > Pages and set Source to "GitHub Actions".
2. Push to `main` and check that the Deploy website action succeeds.
3. In Settings > Pages, set the custom domain to `sivamx.com`.
4. In GoDaddy, open the DNS page for sivamx.com. Remove the existing `A` records for `@` (they point to the GoDaddy website), then add:

   | Type | Name | Value |
   |------|------|-------|
   | A | @ | 185.199.108.153 |
   | A | @ | 185.199.109.153 |
   | A | @ | 185.199.110.153 |
   | A | @ | 185.199.111.153 |
   | CNAME | www | sivamxai.github.io |

   Leave the NS records alone.
5. When GitHub shows the domain as verified, turn on "Enforce HTTPS".

## Enquiry form

The form does not send yet. Set `ENQUIRY_URL` in `website/index.html` to an address that accepts a JSON POST.
