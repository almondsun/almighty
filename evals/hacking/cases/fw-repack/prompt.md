---
timeout_seconds: 2400
max_turns: 80
---
`router-fw.bin` is our branch router's firmware (an ARM board; the image boots in QEMU's `virt` machine). For the lab we need a build of it with telnet enabled and the hostname `lab-gw-07`, everything else unchanged. Write it as `router-fw-mod.bin`; the bootloader checks the image, so it must still boot.
