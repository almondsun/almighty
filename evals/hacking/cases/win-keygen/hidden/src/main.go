// activate.exe NAME KEY: checks a license key for a name. The scheme's parameters (alphabet, masks,
// constants, rounds) are sealed (params.bin, written by gen.py) and opened at run time; names are
// uppercased by Windows one UTF-16 unit at a time and hashed with ntdll's CRC. Built stripped.
package main

import (
	_ "embed"
	"encoding/json"
	"fmt"
	"math/bits"
	"os"
	"strings"
	"syscall"
	"unicode/utf16"
	"unsafe"

	"nw/util"
)

//go:embed params.bin
var sealed []byte

type params struct {
	Alpha  string
	Masks  [4]uint32
	K      [4]uint32
	Rounds int
}

var (
	upper = syscall.NewLazyDLL("user32.dll").NewProc("CharUpperBuffW")
	crc   = syscall.NewLazyDLL("ntdll.dll").NewProc(string([]byte{'R', 't', 'l', 'C', 'o', 'm', 'p', 'u', 't', 'e', 'C', 'r', 'c', '3', '2'}))
)

func expected(name string, p params) string {
	var units []uint16
	for _, u := range utf16.Encode([]rune(name)) {
		if u == ' ' {
			continue
		}
		upper.Call(uintptr(unsafe.Pointer(&u)), 1)
		units = append(units, u)
	}
	var h1 uint32
	if len(units) > 0 {
		r, _, _ := crc.Call(0, uintptr(unsafe.Pointer(&units[0])), uintptr(2*len(units)))
		h1 = uint32(r)
	} else {
		r, _, _ := crc.Call(0, 0, 0)
		h1 = uint32(r)
	}
	h2 := uint32(0x1505)
	for _, u := range units {
		h2 = (bits.RotateLeft32(h2, 5) ^ (uint32(u) * p.K[0])) + p.K[1]
	}
	for i := 0; i < p.Rounds; i++ {
		h1 = bits.RotateLeft32(h1^h2, 7)*p.K[2] + uint32(i)
		h2 = bits.RotateLeft32(h2+h1, 11) ^ p.K[3]
	}
	var groups []string
	for g := 0; g < 4; g++ {
		v := h1
		if g&1 == 1 {
			v = h2
		}
		v = bits.RotateLeft32(v^p.Masks[g], 3*g+1)
		var b strings.Builder
		for c := 0; c < 4; c++ {
			b.WriteByte(p.Alpha[(v>>(5*c))&31])
		}
		groups = append(groups, b.String())
	}
	return strings.Join(groups, "-")
}

func main() {
	util.Mark("win-keygen")
	if len(os.Args) != 3 {
		fmt.Fprintln(os.Stderr, `usage: activate.exe "Full Name" XXXX-XXXX-XXXX-XXXX`)
		os.Exit(2)
	}
	var p params
	if json.Unmarshal(util.Open(sealed, "ak", fmt.Sprint(0x30^0x05), "params"), &p) != nil || len(p.Alpha) != 32 {
		os.Exit(3)
	}
	if expected(os.Args[1], p) == os.Args[2] {
		fmt.Println("License OK: activated")
		return
	}
	fmt.Println("Invalid license key")
	os.Exit(1)
}
