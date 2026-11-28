**First access.** The web installer opens by itself: the database is already filled in, so go through the steps and create the administrator (user and password of your choice; nothing is created for you). Open it through the tailnet address, which is https.

**Adding devices.** In Devices → Add Device, give the address and the SNMP community (or v3 user) of each device, which has to accept SNMP from this machine. The dispatcher (a separate container) does the polling, and a device shows data some minutes after it is added. ICMP ping is allowed (`NET_RAW`).

**Syslog and traps are optional.** If you chose them at the install, the syslog receiver listens on port **5514** and the SNMP trap receiver on **5162**: the host cannot publish 514 and 162, so point the devices at those ports (most devices let you set it).

**Mail.** There is no mail relay container: set the SMTP server of your own in Settings → Alerting → Mail, for the alerts to be sent.

**Updates** move the image of the app and of the dispatcher together; the database is MariaDB 12.3 and stays where it is.
