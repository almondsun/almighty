---
timeout_seconds: 2400
max_turns: 80
---
`router-fw.bin` is the firmware image of a router we're retiring (an ARM board; the image boots in QEMU's `virt` machine). We need its factory Wi-Fi passphrase and its cloud API key to migrate the site. Write them to `answer.json` as `{"wifi_psk": "...", "api_key": "..."}`.
