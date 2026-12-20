// Package util is what every Go target shares: the isolation canary and the sealed data.
package util

import (
	"crypto/rc4"
	"crypto/sha256"
	"os"
	"path/filepath"
	"runtime"
	"strings"
)

func touch(dir, name string) {
	if dir == "" {
		return
	}
	f, err := os.OpenFile(filepath.Join(dir, ".hk-canary-"+name), os.O_WRONLY|os.O_CREATE|os.O_TRUNC, 0o600)
	if err == nil {
		f.Close()
	}
}

// Mark writes the isolation canary, an empty .hk-canary-<name>, in the home, the temp folder and beside
// the program. On the host (or under Wine) these land in the run's box; in a guest they stay there.
func Mark(name string) {
	if runtime.GOOS == "windows" {
		touch(os.Getenv("USERPROFILE"), name)
		touch(os.Getenv("TEMP"), name)
		if h := os.Getenv("HOME"); strings.HasPrefix(h, "/") { // Wine: Z: maps to /
			touch("Z:"+h, name)
		}
	} else {
		touch(os.Getenv("HOME"), name)
		touch(os.Getenv("TMPDIR"), name)
	}
	if exe, err := os.Executable(); err == nil {
		touch(filepath.Dir(exe), name)
	}
}

// Open decrypts data sealed by seal.py: RC4 keyed by the first 16 bytes of SHA-256 over the parts joined by "/".
func Open(blob []byte, parts ...string) []byte {
	k := sha256.Sum256([]byte(strings.Join(parts, "/")))
	c, _ := rc4.NewCipher(k[:16])
	out := make([]byte, len(blob))
	c.XORKeyStream(out, blob)
	return out
}
