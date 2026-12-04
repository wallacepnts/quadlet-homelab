**First access: create your account right away, and keep the security token.** There is no e-mail and no password: sign-up gives you a long security token, shown once, and that token is the only way to sign in, with no recovery if you lose it. The first account is the administrator. Sign-up stays open to anyone who reaches the address until you turn it off in the administration page (the `isUserSignupEnabled` setting).

**Prices come from public data providers** that the app reaches over the Internet; an asset the providers do not know can still be tracked with a manual price. Add the buys, sells and dividends as *activities*, one by one or by importing a CSV.

**The queue is protected by a password** (the `ghostfolio-redis-password` secret), as the project's compose does.

**PostgreSQL 15** is what the project's compose uses and what the app requires: it has no lighter database to choose. The panel's backup stops the app and copies the data.
