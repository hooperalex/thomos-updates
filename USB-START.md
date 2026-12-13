# Try ThomOS on a USB stick

[Open the step-by-step guide on your phone](https://hooperalex.github.io/thomos-updates/#setup) · [Try the free browser preview](https://hooperalex.github.io/thomos-updates/)

**You can leave the PC’s usual operating system in place.** Write the stick once, start the PC from it and choose **Run from USB**. You can use the same stick on another compatible PC. Each normal USB session starts fresh. A portable system that keeps all your conversations and sign-ins on the stick is not part of the default USB session.

**Already installed on an internal drive?** Save open work, ask Jack or Jill to check for updates and leave the computer connected and idle. Confirm **v28** next to ThomOS after the app restarts. No USB rewrite is needed for that signed app update.

## 1. Before you start

- **One spare USB stick, 4 GB or larger.** Save anything important elsewhere. Writing ThomOS erases the stick.
- **A compatible PC.** Use a 64-bit Intel or AMD computer with 64-bit UEFI startup, Secure Boot off, speakers, microphone and internet. A Mac can prepare the stick. The image cannot run on an Apple Silicon Mac or ARM PC.
- **An adult with [OpenAI API billing](https://platform.openai.com/settings/organization/billing/overview) and a [secret API key](https://platform.openai.com/api-keys)** for live voice. A ChatGPT subscription alone does not pay for API calls. You can test the boot and reach setup without buying credits.
- **A way to read these steps after restart.** Keep the guide open on a phone. Save the key privately in a password manager you can access after restart. Your clipboard will not carry over. Never post the key in an issue or put it on a shared USB.

If you need to change firmware settings on a Windows PC, [find your BitLocker recovery key](https://support.microsoft.com/en-us/windows/find-your-bitlocker-recovery-key-in-windows-6b71ad27-0b89-ea08-f143-056f5ab347d6) first. Secure Boot is a protection. If you are unsure about changing it, use a spare compatible PC or the browser preview. Get help before changing settings on a managed computer.

## 2. Make the USB on Windows, Mac or Linux

1. **[Download the ThomOS v28 disk image (1.63 GB)](https://github.com/hooperalex/thomos-updates/releases/download/v28/ThomOS-v28-x86_64-UEFI.img)**. Keep the file in Downloads. Its name ends in `.img`. You do not need the source ZIP, release.json or release.sig.
2. Download [balenaEtcher](https://etcher.io/) for the computer you are using to write the stick. Install and open it.
3. Unplug other external drives. Insert your spare stick. In Etcher select **Flash from file** and choose **ThomOS-v28-x86_64-UEFI.img**.
4. Choose **Select target**. Check the name **and** capacity twice. **Flash erases the selected drive.** If unsure, cancel. Click **Flash** and wait for validation to finish.
5. If the computer offers to format, initialise or repair the result, dismiss that request. Eject the stick. Seeing only a small usable partition on a large stick is expected.

**Checkpoint** — Etcher finished validation. Dragging the file onto a normal USB stick in Finder or Explorer skips the boot setup.

## 3. Start the PC from the stick

1. Shut down the PC, insert the stick directly and turn it on.
2. At the manufacturer logo, tap the one-time boot menu key repeatedly. On a ThinkPad try **F12** or **Fn + F12**. On other models look for **Boot Menu** at startup or check the manufacturer’s instructions.
3. Select the USB entry marked **UEFI**. At the ThomOS menu press **Enter** or just wait ten seconds. **Leave the USB connected.** Skip **I** and **K** for a trial.

![ThomOS startup menu showing Enter to run from USB](https://raw.githubusercontent.com/hooperalex/thomos-updates/main/guide/start.png)

**Checkpoint** — A brief Linux login message may appear while the interface loads. No login is required. If your usual desktop appears, restart and choose the USB entry again.

## 4. Connect and say hello

Select your Wi-Fi network or use Ethernet. With a working wired connection you may go straight to **Connect OpenAI**. The example below comes from a virtual PC with no wireless adapter. If yours also shows no networks, try Ethernet or USB tethering and **Find drivers over Ethernet**.

![Network setup when a wireless adapter is unavailable](https://raw.githubusercontent.com/hooperalex/thomos-updates/main/guide/wifi.png)

Enter your own key on the PC’s **Connect OpenAI** screen and choose **Check key**. The public image has no account or credits. A successful key check confirms access to the models endpoint. It does not guarantee available credit for a voice call.

![Empty Connect OpenAI screen on a fresh public USB boot](https://raw.githubusercontent.com/hooperalex/thomos-updates/main/guide/connect.png)

Choose **Jack** or **Jill**, enter your first name and town, then take a photo or choose **Skip**. Supervise children using the system. Voice sends audio to OpenAI. Calls can be recorded locally, and review features may send call content to OpenAI. Use a trusted device.

**Checkpoint** — Say **“Hey Jill”** or **“Hey Jack”**. Wait for the chime, then say **“Show me a packing list for the beach.”** Say **“Hang up”** to return home.

## 5. Finish and go back to your usual computer

Save any work you want to keep elsewhere first. Say **“Shut down”** and follow the prompts. If voice is unavailable press **F8** or **Fn + F8**, then **7** and **Enter**. Wait until the PC is fully off. Remove the USB and turn the PC on normally. Expect to enter your key again next time you boot from USB.

## If something goes wrong

| What you see | What to try |
| --- | --- |
| USB missing, or the boot menu returns | Confirm the image was flashed and validated. Try another direct USB port, the UEFI entry and a compatible PC. Check Secure Boot compatibility before changing settings. |
| No Wi-Fi or sound | Open **Recovery & install** or use **F8** or **Fn + F8**. Press **H** then Enter for hardware status. **N** restarts Wi-Fi, **A** restarts audio and voice, **6** returns to ThomOS. |
| No chime | Tap the wake phrase on Home. Check microphone mute and speaker volume. Try **F6/F7** or hold **Fn** with the speaker keys. |
| Key rejected or a call fails | Check internet, API billing and project access. Keep your key private. [Report the issue](https://github.com/hooperalex/thomos-updates/issues/new?template=bug.md) with the PC model and error message, without any key or personal data. |

## Optional permanent installation

Only continue if you specifically want to change the internal drive. Back up the PC and disconnect other storage. Restart from USB, then press **I** during the ten-second menu.

- **W** uses a dedicated internal drive of at least 12 GiB. **It erases the entire selected internal drive.**
- **I** uses an existing empty ext4 partition with at least 8 GiB free and a matching EFI system partition. This writes boot files to the EFI partition. If you don’t already have such a partition, go back to live mode.

Read the destination and confirmation carefully. After a successful install press **P** to shut down, remove the stick and start the PC. Complete setup again. You can continue using the USB trial indefinitely without installing.

[Version-specific test results](https://github.com/hooperalex/thomos-updates/blob/main/guide/VERIFY.md) · [Release files](https://github.com/hooperalex/thomos-updates/releases/tag/v28)

<details>
<summary>Optional download verification for advanced users</summary>

The file to flash ends in **.img**. GitHub’s source archives contain code. The signed release.json and release.sig files are for the installed app updater.

[Download the checksum file](https://github.com/hooperalex/thomos-updates/releases/download/v28/ThomOS-v28-x86_64-UEFI.img.sha256), save both downloads in the same folder and run the command for your system there.

| System | Command |
| --- | --- |
| macOS | `shasum -a 256 -c ThomOS-v28-x86_64-UEFI.img.sha256` |
| Linux | `sha256sum -c ThomOS-v28-x86_64-UEFI.img.sha256` |
| Windows PowerShell | `Get-FileHash .\ThomOS-v28-x86_64-UEFI.img -Algorithm SHA256` |

On Windows compare the hash with the first value in the checksum file, ignoring letter case. If verification fails, download the image again.

</details>
