**First access**: open the tailnet address and register: the first account is the administrator, asks for a password of 16 characters or more and for the **setup token**, which is the password shown on this page. Two-factor sign-in is required for administrators. Then this machine shows up under *New servers detected*: click **Add**.

**What it can see**: the collector reads the whole file system of this computer, read only, with your user's permissions, secrets included. The containers come through a proxy that only answers a short list of read requests of the Podman socket.

The optional helpers of the project (shutdown history, which process holds a port) need more access and are not included.
