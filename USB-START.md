# Try ThomOS v27 from a USB stick

**[Try ThomOS in your browser](https://hooperalex.github.io/thomos-updates/)** · **[Set up live voice on a PC](https://hooperalex.github.io/thomos-updates/#setup)**

Just curious? The browser preview is free and works on a phone. For a real conversation, use the guide below. An adult will need a [billed API account](https://platform.openai.com/settings/organization/billing/overview) and a [secret key](https://platform.openai.com/api-keys). Keep the key private. Enter it only on the PC when ThomOS asks.

Start with a spare USB stick. You can try Jack or Jill before changing the computer’s internal drive.

## 1. Get the image

[Download ThomOS v27 for Intel or AMD PCs](https://github.com/hooperalex/thomos-updates/releases/download/v27/ThomOS-v27-x86_64-UEFI.img) · [SHA-256 checksum](https://github.com/hooperalex/thomos-updates/releases/download/v27/ThomOS-v27-x86_64-UEFI.img.sha256)

Use a 64-bit x86 PC with **64-bit UEFI**, Secure Boot off, a microphone, speakers, internet and a spare USB stick of at least 4 GB. You can write the stick on a Mac, Windows or Linux computer. This image cannot boot an Apple Silicon Mac. If the PC uses BitLocker, have its recovery key available before changing firmware settings.

## 2. Write the USB

1. Open [balenaEtcher](https://etcher.io/) and choose **Flash from file**. Select the downloaded .img.
2. Choose **Select target** and double-check the stick’s name and capacity. **Flashing erases everything on the selected drive.**
3. Click **Flash**. Wait for validation to finish. Dismiss any request to format the result, then eject the stick.

## 3. Boot and try it

1. Plug the stick into the powered-off PC. Power on and open the one-time boot menu. On a ThinkPad try tapping **F12** or **Fn + F12** at the logo.
2. Choose the **UEFI** entry for the USB. Press **Enter** for **Run from USB** or wait ten seconds. Leave the stick connected while running.
3. Connect to Wi-Fi or Ethernet. Enter your own [OpenAI API key](https://platform.openai.com/api-keys) on the device. Live voice uses billed API access. No key or credits come with the download.
4. Choose Jack or Jill and follow the setup prompts. Say **“Hey Jill”** or **“Hey Jack”**, pause for the chime, then try **“Show me a packing checklist for a weekend camping trip.”** Say **“Hang up”** to return home.

Treat the USB session as temporary. Save anything you want to keep elsewhere before shutdown. Voice calls send audio to OpenAI. ThomOS can retain recordings and searchable history locally. Use a trusted device and keep configured media private.

## 4. Install only if you want to keep it

Back up the PC first. Restart from the USB and press **I** during the ten-second startup menu. Check the destination carefully before confirming.

- **W** uses a dedicated internal drive of at least 12 GiB. **It erases the entire selected drive.**
- **I** uses an existing empty ext4 partition with at least 8 GiB free and a matching EFI system partition. Prepare the empty partition first. The installer writes boot files to the EFI partition.

After a successful install, press **P** to shut down. Remove the stick, power on and complete setup on the internal drive.

## If you get stuck

- **Back at the boot menu?** Check for 64-bit UEFI, Secure Boot off and a validated image write. Copying the file onto a formatted stick will not boot.
- **No Wi-Fi?** Plug in Ethernet and choose **Find drivers over Ethernet**. Hardware support varies.
- **No chime?** Tap the wake phrase on the home screen. Check the microphone mute key. For recovery try **F8** or **Fn + F8**, then **A** and Enter to restart audio or **H** and Enter for a hardware report.

[Source, offline demo and display walkthrough](https://github.com/hooperalex/thomos-updates) · [Release files](https://github.com/hooperalex/thomos-updates/releases/tag/v27)

<details>
<summary>Optional download verification for advanced users</summary>

The file to flash ends in **.img**. GitHub’s source archives contain code. The signed release.json and release.sig files are for the installed app updater.

Optional integrity check — save both downloads in the same folder and run the command for your system there.

| System | Command |
| --- | --- |
| macOS | `shasum -a 256 -c ThomOS-v27-x86_64-UEFI.img.sha256` |
| Linux | `sha256sum -c ThomOS-v27-x86_64-UEFI.img.sha256` |
| Windows PowerShell | `Get-FileHash .\ThomOS-v27-x86_64-UEFI.img -Algorithm SHA256` |

On Windows compare the hash with the first value in the checksum file, ignoring letter case. If verification fails, download the image again.

</details>
