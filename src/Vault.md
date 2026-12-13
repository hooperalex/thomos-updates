# ThomOS credentials

Open an HTTPS sign-in page in the foreground. Say “Save my login” and **wait for the local vault prompt**. The cloud call ends. Check the site read aloud before continuing. Say “cancel” to stop. Spell a strong vault phrase of at least 12 characters twice, then your username and password as prompted. Use NATO spelling, digits, “capital”, “at”, “dot”, “undo” and “finish”. Speak privately. Anyone nearby can hear you.

- “Use my saved login” asks for the phrase offline and fills the visible login form. It does not press submit. A site may react immediately to filled fields.
- “List my logins” reads out the saved sites locally after unlocking.
- “Delete my saved login” requires the phrase and spelling “Yankee Echo Sierra” on the matching site. Delete before replacing a login.

One login per exact HTTPS origin, including port. Use a single visible password field in the main browser, with an optional username or email on the same form. Multi-step forms, embedded frames and separate floating panels may require local spelling. The page receives the filled values. Only use trusted sites. A face match never unlocks the vault.

The Python environment needs cryptography. Salted scrypt derives an AES-256-GCM key each time. The file lives at ~/.config/thomos/logins.enc in the guest and is temporary on a nonpersistent live boot. Losing the phrase means losing access. Use a separate vault phrase. Existing cloud transcripts cannot be made private by saving a login later. The vault protects data at rest. It cannot protect against a compromised guest, browser, or a process with browser debugging access.
