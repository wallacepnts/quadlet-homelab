**First access:** open the app and sign up; the first account becomes the owner. Verification and invitation e-mails need SMTP: add the `MAIL_FROM` and `SMTP_*` lines to the app's `.env` from the project's documentation, and sign-up works without them only while the e-mail check is off.

**Back up** the database; the encryption key is a secret and must be kept with it (the answers are encrypted with it).
