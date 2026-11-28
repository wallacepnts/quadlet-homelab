**Sign in.** Open `/admin` with the user `admin` and the password shown at install. SavaPage then says it "needs to be configured": in Options set the currency, the mail and the organization, and it is ready.

**The first install builds the image.** The project publishes no container image, so the store builds one from its official installer (version 1.7.0): it takes about 6 minutes and 1.5 GB. The next starts are quick. The same happens on an update.

**It brings its own CUPS.** The print server runs inside the container (port 631 is not published): printers are added to that CUPS, and SavaPage lists them as Proxy Printers. Printers that speak IPP need no driver; for the others, put the driver in the container's CUPS.

**Sending documents.** Users can print to the queue by IPP/AirPrint, e-mail or by dropping a file in the web app, preview and edit it in the browser, and send it to a printer. The embedded database (Derby) is used; PostgreSQL is not offered yet.

**Source.** The project's own wiki describes this setup: https://wiki.savapage.org/howto/docker
