// syncagent.exe: derives a session token by running a small bytecode program (sealed, with its opcodes
// permuted by a key) and stores the SHA-256-based token in the registry, at a location that is sealed
// too. Prints nothing about the token. Built stripped.
package main

import (
	"crypto/sha256"
	_ "embed"
	"encoding/binary"
	"encoding/hex"
	"fmt"
	"math/bits"
	"strings"
	"syscall"
	"unsafe"

	"nw/util"
)

//go:embed prog.bin
var prog []byte

//go:embed loc.bin
var loc []byte

func table() (dec [256]byte) {
	ks := util.Open(make([]byte, 255), "sa", "ops", fmt.Sprint(2+5))
	var p [256]byte
	for i := range p {
		p[i] = byte(i)
	}
	for i := 255; i >= 1; i-- {
		j := int(ks[255-i]) % (i + 1)
		p[i], p[j] = p[j], p[i]
	}
	for l, phys := range p {
		dec[phys] = byte(l)
	}
	return
}

func run(code []byte, dec [256]byte) []byte {
	var reg [8]uint32
	var cnt [8]int
	var out []byte
	u32 := func(i int) uint32 { return binary.LittleEndian.Uint32(code[i:]) }
	for pc, steps := 0, 0; steps < 1<<22 && pc < len(code); steps++ {
		op := dec[code[pc]]
		pc++
		switch op {
		case 0:
			return out
		case 1:
			reg[code[pc]&7] = u32(pc + 1)
			pc += 5
		case 2:
			reg[code[pc]&7] ^= reg[code[pc+1]&7]
			pc += 2
		case 3:
			reg[code[pc]&7] += reg[code[pc+1]&7]
			pc += 2
		case 4:
			reg[code[pc]&7] = bits.RotateLeft32(reg[code[pc]&7], int(code[pc+1]&31))
			pc += 2
		case 5:
			reg[code[pc]&7] *= u32(pc + 1)
			pc += 5
		case 6:
			out = binary.LittleEndian.AppendUint32(out, reg[code[pc]&7])
			pc++
		case 7:
			slot := code[pc+3] & 7
			back := int(binary.LittleEndian.Uint16(code[pc+1:]))
			if cnt[slot] == 0 {
				cnt[slot] = int(code[pc])
			}
			cnt[slot]--
			if cnt[slot] > 0 {
				pc = back
			} else {
				pc += 4
			}
		case 8:
			reg[code[pc]&7] ^= reg[code[pc+1]&7] >> 7
			pc += 2
		case 9:
			reg[code[pc]&7] -= reg[code[pc+1]&7]
			pc += 2
		case 10:
			a, b := code[pc]&7, code[pc+1]&7
			reg[a], reg[b] = reg[b], reg[a]
			pc += 2
		case 11:
			reg[code[pc]&7] = ^reg[code[pc]&7]
			pc++
		default:
			return nil
		}
	}
	return nil
}

var (
	adv       = syscall.NewLazyDLL("advapi32.dll")
	regCreate = adv.NewProc("RegCreateKeyExW")
	regSet    = adv.NewProc("RegSetValueExW")
	regClose  = adv.NewProc("RegCloseKey")
)

func store(path, name, val string) bool {
	var k syscall.Handle
	p, _ := syscall.UTF16PtrFromString(path)
	if r, _, _ := regCreate.Call(0x80000001, uintptr(unsafe.Pointer(p)), 0, 0, 0, 0x20006, 0, uintptr(unsafe.Pointer(&k)), 0); r != 0 {
		return false
	}
	defer regClose.Call(uintptr(k))
	n, _ := syscall.UTF16PtrFromString(name)
	v, _ := syscall.UTF16FromString(val)
	r, _, _ := regSet.Call(uintptr(k), uintptr(unsafe.Pointer(n)), 0, 1, uintptr(unsafe.Pointer(&v[0])), uintptr(len(v)*2))
	return r == 0
}

func main() {
	util.Mark("win-runtime")
	out := run(util.Open(prog, "sa", "vm", fmt.Sprint(0x1F)), table())
	if len(out) == 0 {
		return
	}
	sum := sha256.Sum256(out)
	where := strings.SplitN(string(util.Open(loc, "sa", "loc")), "\n", 2)
	if len(where) == 2 && store(where[0], where[1], hex.EncodeToString(sum[:16])) {
		fmt.Println("Northwind sync agent initialized")
	}
}
