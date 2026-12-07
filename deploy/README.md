# Server setup for the build-and-edit pattern

Short version for whoever sets up the server (Claude, ChatGPT or Jeff with a helper).
Full hosting guide: see the project's hosting document.

1. In the site's Debian container, install the tools once:

       sudo apt install git python3-jinja2 python3-yaml

2. Clone the repository to `/srv/thehammeredsmithy` (read-only deploy key is enough).

3. Point Caddy at the built folder. The site sits behind a Cloudflare Tunnel, which handles HTTPS,
   so Caddy listens on plain port 80 only (naming the domain here would make Caddy try to get
   certificates it can't get behind the tunnel):

       :80 {
           root * /srv/thehammeredsmithy/public
           file_server
       }

4. Rebuild every 5 minutes. Rebuilding also hides gatherings once their date has passed.

       crontab -e
       */5 * * * * /srv/thehammeredsmithy/deploy/update-site.sh >> /var/log/site-update.log 2>&1

That is all the server needs. The editor at /admin talks to GitHub directly from Jeff's browser,
so the server holds no passwords or tokens for it.
