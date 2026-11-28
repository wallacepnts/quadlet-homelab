**Open it through the tailnet address.** The sign-in is by **passkey** (fingerprint, face or PIN of the device), which a browser only accepts over https or on `localhost`: the address `https://opengym.<your-tailnet>.ts.net` works and the local `http://<IP>:8145` does not.

**The first profile is the administrator.** Create yours before you share the address: the first profile made on a fresh instance gets the Admin dashboard (users, invite codes, disabling accounts). To make signup invite-only afterwards, add `INVITE_ONLY=1` to the app's `.env`.

**Your data** is in the `data` folder of the app (users, passkeys, the workouts of each person and the photos of custom exercises) and is in the backup. The exercise pictures and animations come inside the image.

**Phone apps.** There are an iPhone and an Android app; they pair with this server from Settings → Account → "Pair the mobile app", in a browser tab where you are already signed in.

**Languages.** The app speaks many, Portuguese (Brazil) included, and follows the language of the browser.
